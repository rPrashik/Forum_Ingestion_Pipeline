# RaidForum Profile Scraping and Ingestion Pipeline

A Python data engineering project that extracts RaidForum profile information from HTML, maps it to a consistent document schema, and indexes it in Elasticsearch. It supports an explicit list of profile URLs and a separate discovery workflow that distributes profile IDs to workers through RabbitMQ.

## Problem and objectives

Forum profile data is spread across profile pages and linked referral, username history, and reputation pages. The pipeline combines these sources into a searchable profile document. Its objectives are to separate extraction from schema mapping, reuse the same ingestion logic in batch and worker modes, and give each profile URL a repeatable document ID.

## Features and stack

- Authenticated HTTP sessions using Requests and HTML extraction using Beautiful Soup.
- List-based ingestion from a local file containing one profile URL per line.
- UID verification and checkpointing, plus discovery from referral and reputation links in indexed profiles.
- Durable RabbitMQ queue with JSON UID messages and a Pika consumer.
- Elasticsearch 8 document indexing, with Kibana available through Docker Compose.

## Architecture and data flow

```text
URL list ------------------------------------+
                                             v
UID verifier ---------> RabbitMQ -> Worker -> Fetch -> Parse -> Map -> Elasticsearch
      |                    ^                                               |
      v                    |                                               +-> Kibana
discovered_users <---- Relationship discovery <--- indexed profile links --+
```

The URL list enters the same fetch, parse, map, and index sequence directly through `main.py`, without RabbitMQ. Discovery uses `discovered_users` to check previously seen UIDs and writes its numeric scan position to a local checkpoint. The relationship crawler reads profiles from the configured graph source index and marks examined documents with `graph_processed`.

## Repository structure

```text
.
|-- auth/                 Forum session and login
|-- configs/              Environment and runtime settings
|-- crawler/
|   |-- discovery/        UID verification, relationship discovery, queue publishing
|   `-- worker/           RabbitMQ profile consumer
|-- mapper/               Elasticsearch document construction
|-- parser/               Profile and linked-page HTML extraction
|-- scraper/              Profile fetch and validation
|-- storage/              Elasticsearch client, mappings, and writes
|-- utils/                URL list loading
|-- main.py               List-based ingestion entry point
|-- requirements.txt     Python dependencies
|-- .env.example         Environment template
|-- Dockerfile           Python application image
`-- docker-compose.yml   Local services and application containers
```

## Installation and configuration

Use Python 3.11 or newer, pip, and an Elasticsearch 8 instance. The queued workflow additionally requires RabbitMQ. Docker with the Compose plugin can run Elasticsearch, RabbitMQ, and Kibana locally.

```bash
python -m venv .venv
# macOS or Linux
source .venv/bin/activate
# Windows PowerShell uses .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set these variables in the shell running Python. Compose reads a local `.env` copied from `.env.example` for forum credentials. Native Python reads its process environment.

| Variable | Purpose |
| --- | --- |
| `FORUM_USERNAME`, `FORUM_PASSWORD` | Credentials for an authorized forum account. Native Python also accepts the legacy `USERNAME` and `PASSWORD` variables. |
| `ELASTICSEARCH_HOST` | Elasticsearch endpoint. Native default is `http://localhost:9200`. |
| `RABBITMQ_HOST`, `RABBITMQ_PORT` | Queue endpoint. Native defaults are `localhost` and `5672`. |
| `RABBITMQ_USER`, `RABBITMQ_PASS` | Queue credentials. The bundled local broker uses the development `guest` account. |
| `GRAPH_SOURCE_INDEX` | Index of profiles to examine for related users. Set to `forum_profiles` for a fresh deployment. The default `forum_users` preserves compatibility with existing deployments. |

The source URL and profile selectors are specific to the RaidForum implementation in this repository. Confirm you have authorization for the configured host before supplying credentials or starting any scraping process.

## Run list-based ingestion

1. Start Elasticsearch, or run `docker compose up -d elasticsearch kibana` for the local stack.
2. From the repository root, create `data/profile_urls.txt` with one authorized profile URL per line. The directory is ignored by Git.
3. Set your account credentials and run `python main.py`. For container execution, enter the credentials in the local `.env` and run `docker compose run --rm app`.

The script prints the number of profiles processed and the number that failed. The container stack is configured for local development, with Elasticsearch security disabled and service ports bound to loopback.

## Run queued ingestion

Start Elasticsearch and RabbitMQ, then start one worker with `python -m crawler.worker.profile_worker`. The worker consumes `{"platform":"raidforums","uid":123}` messages from `profile_discovery_queue`.

For authorized numeric discovery, review the UID range in `crawler/discovery/controller.py`, set `GRAPH_SOURCE_INDEX` to the appropriate index, and run `python -m crawler.discovery.controller`. The controller combines UID verification and relationship discovery. The standalone `python -m crawler.discovery.es_graph_crawler` entry point polls indexed profiles for relationship links. Run discovery only against an explicitly approved scope.

## Extracted fields and output

The pipeline writes one JSON-shaped Elasticsearch document per profile URL. UUIDv5 derived from the URL is used as the Elasticsearch document ID, so reprocessing the same exact URL updates the same document.

| Field group | Examples |
| --- | --- |
| Identity | Platform, username, profile URL, numeric platform UID, rank |
| Timeline | Registration date, last visit, scrape timestamp, time online |
| Activity | Post and thread counts, reaction score, posting rates, activity links |
| Profile details | Avatar URL, awards, referrals, username history |
| Reputation and source metadata | Reputation score and log details, status, and relative last-visit text |

Linked fields depend on page availability and markup. The mapper initializes contact information, location, and tags as placeholders.

### Elasticsearch and Kibana

Normalized profiles go to `forum_profiles`, and discovery records go to `discovered_users`. Open Kibana at `http://localhost:5601` after the local services start. Once a profile has been indexed, create a data view for `forum_profiles` and use `scraped_at` as its time field to browse documents in Discover.

### Kibana screenshots

The screenshots show 12 synthetic profiles indexed using the project schema.

**Discover** shows the ingestion timeline and profile activity fields.

![Kibana Discover with a timeline and synthetic forum profile rows](docs/images/kibana-discover.png)

**Document details** shows the JSON stored for one synthetic profile.

![Kibana document details with JSON for a synthetic forum profile](docs/images/kibana-document.png)

## Authorized use and privacy

Use only accounts, pages, UID ranges, and request rates explicitly approved by the site operator. Start with a small URL list and one worker, accounting for the extra requests to linked pages across all processes. Stop on rate-limit responses or access blocks and respect access controls. Keep credentials, session data, HTML captures, and collected profile records out of version control. Limit access to indexed data and retain only the profile fields needed for the authorized purpose.

## Future improvements

- Add offline HTML fixtures and regression tests for the parser and schema.
- Centralize request timeouts, throttling, and backoff across entry points.
- Improve queue failure handling and make publishing recoverable after interrupted discovery.
- Add structured metrics for request failures, indexing failures, and queue lag.
