from storage.elastic_client import get_elastic_client


INDEX_NAME = "discovered_users"


class DiscoveryStorage:

    def __init__(self):
        self.es = get_elastic_client()

        self.create_index()


    def create_index(self):

        if not self.es.indices.exists(index=INDEX_NAME):

            self.es.indices.create(
                index=INDEX_NAME
            )

            print(
                f"Created index: {INDEX_NAME}"
            )


    def uid_exists(self, uid):

        response = self.es.exists(
            index=INDEX_NAME,
            id=str(uid)
        )

        return response


    def save_uid(self, platform, uid):

        self.es.index(
            index=INDEX_NAME,
            id=str(uid),
            document={
                "platform": platform,
                "uid": uid
            }
        )

        print(
            f"Stored UID {uid}"
        )