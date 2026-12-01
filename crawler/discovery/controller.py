from auth.login import login

from crawler.discovery.uid_enumerator import UIDEnumerator
from crawler.discovery.es_graph_crawler import ESGraphCrawler
from crawler.discovery.producer import DiscoveryProducer


PLATFORM = "raidforums"
BASE_URL = "https://raidforums.as"

START_UID = 1
END_UID = 100000


def main():

    print("=" * 60)
    print("RaidForums Discovery Started")
    print("=" * 60)

    session = login()
    producer = DiscoveryProducer()


    while True:

        print("\n=== UID Enumeration Started ===")

        enumerator = UIDEnumerator(
            session=session,
            platform=PLATFORM,
            base_url=BASE_URL,
            start_uid=START_UID,
            end_uid=END_UID
        )

        enumerator.enumerate()
        print("=" * 60)
        print("Starting Graph Crawling")
        print("=" * 60)


        graph_crawler = ESGraphCrawler(
            producer=producer,
            session=session
        )


        while True:

            documents = graph_crawler.get_unprocessed_users(
                size=10
            )


            if not documents:

                print(
                    "No pending graph users"
                )

                break


            for document in documents:

                graph_crawler.crawl_user_document(
                    document
                )


        print("\nCycle Completed")


if __name__ == "__main__":
    main()