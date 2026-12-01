from storage.elastic_client import get_elastic_client
from storage.discovery_storage import DiscoveryStorage
from crawler.discovery.profile_resolver import ProfileResolver
import os


FORUM_INDEX = os.getenv("GRAPH_SOURCE_INDEX", "forum_users")


class ESGraphCrawler:

    def __init__(self, producer, session):

        self.es = get_elastic_client()
        self.discovery_storage = DiscoveryStorage()
        self.producer = producer
        self.resolver = ProfileResolver(
            session,
            own_uid=713791
        )



    def get_unprocessed_users(self, size=10):
        if not self.es.indices.exists(index=FORUM_INDEX):
            return []


        query = {
            "size": size,
            "query": {
                "bool": {
                    "must_not": {
                        "exists": {
                            "field": "graph_processed"
                        }
                    }
                }
            }
        }


        response = self.es.search(
            index=FORUM_INDEX,
            body=query
        )


        return response["hits"]["hits"]




    def crawl_user_document(self, document):

        doc_id = document["_id"]
        data = document["_source"]


        uid = data["platform_user_id"]["id"]

        print(
            f"Processing graph UID: {uid}"
        )


        related_urls = set()



        # 1. Referral users
        referrals = data.get(
            "members_referred",
            []
        )


        for user in referrals:

            if "profile_url" in user:
                related_urls.add(
                    user["profile_url"]
                )



        # 2. Reputation users

        reputation_logs = (
            data
            .get("metadata", {})
            .get("reputation_details", {})
            .get("reputation_logs", [])
        )


        for rep in reputation_logs:

            if "profile_url" in rep:

                related_urls.add(
                    rep["profile_url"]
                )



        print(
            f"Found {len(related_urls)} related URLs"
        )



        # Mark current document processed

        self.mark_processed(
            doc_id
        )



        # Process discovered users

        for url in related_urls:

            self.process_new_url(
                url
            )




    def process_new_url(self, url):

        uid = self.extract_uid(url)


        if not uid:

            uid = self.resolver.resolve_uid(
                url
            )


        if not uid:
            return



        # Already discovered?

        if self.discovery_storage.uid_exists(uid):

            print(
                f"Already discovered UID {uid}"
            )

            return



        print(
            f"New discovered UID {uid}"
        )



        self.discovery_storage.save_uid(
            platform="raidforums",
            uid=uid
        )



        self.producer.publish_uid(
            platform="raidforums",
            uid=uid
        )




    def extract_uid(self, url):

        """
        UID will be resolved later.
        Currently handles URLs already containing uid.
        """

        if "uid=" in url:

            return int(
                url.split("uid=")[1]
            )


        return None




    def mark_processed(self, doc_id):

        self.es.update(
            index=FORUM_INDEX,
            id=doc_id,
            body={
                "doc": {
                    "graph_processed": True
                }
            }
        )


if __name__ == "__main__":

    from auth.login import login
    from crawler.discovery.producer import DiscoveryProducer
    import time


    session = login()

    producer = DiscoveryProducer()


    crawler = ESGraphCrawler(
        producer=producer,
        session=session
    )


    print(
        "ES Graph Crawler Started..."
    )


    while True:

        documents = crawler.get_unprocessed_users(
            size=10
        )


        if not documents:

            print(
                "No pending graph users. Waiting..."
            )

            time.sleep(60)

            continue


        for document in documents:

            crawler.crawl_user_document(
                document
            )
