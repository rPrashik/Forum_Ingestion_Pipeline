from auth.login import login

from scraper.profile_scraper import fetch_profile

from parser.profile_parser import parse_profile
from mapper.schema_mapper import map_to_schema

from storage.elastic_client import get_elastic_client
from storage.index_manager import create_index
from storage.profile_storage import store_profile

from utils.url_loader import load_profile_urls


def main():
    profile_urls = load_profile_urls("data/profile_urls.txt")
    if not profile_urls:
        raise ValueError("Provide at least one URL in data/profile_urls.txt.")

    # Login
    session = login()

    # Elasticsearch
    es = get_elastic_client()
    create_index(es)

    print(f"\nTotal URLs Found: {len(profile_urls)}\n")

    success = 0
    failed = 0

    # Process each profile
    for profile_url in profile_urls:

        try:
            print(f"Processing: {profile_url}")

            soup = fetch_profile(session, profile_url)

            if soup is None:
                print(f"❌ Failed to fetch: {profile_url}")
                failed += 1
                continue

            parsed = parse_profile(session, soup, profile_url)

            document = map_to_schema(parsed)

            store_profile(es, document)

            success += 1

        except Exception as e:
            failed += 1
            print(f"❌ Error processing {profile_url}")
            print(f"Reason: {e}")

    print(f"Successfully Processed : {success}")
    print(f"Failed                : {failed}")


if __name__ == "__main__":
    main()
