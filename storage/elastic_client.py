from elasticsearch import Elasticsearch

from configs.settings import ELASTICSEARCH_HOST


def get_elastic_client():
    """
    Create and return an Elasticsearch client.
    """

    es = Elasticsearch(ELASTICSEARCH_HOST)                          # Create an Elasticsearch client using the specified host where the Elasticsearch database server is running.

    try:
        es.info()      # Verify connection
        print("✅ Connected to Elasticsearch")
    except Exception as e:
        raise ConnectionError(
            f"Unable to connect to Elasticsearch: {e}"
        )

    return es