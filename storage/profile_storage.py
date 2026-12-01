from elasticsearch.helpers import bulk

from configs.settings import INDEX_NAME


def store_profile(es, document):

    ### Store a single profile document.


    response = es.index(
        index=INDEX_NAME,
        id=document["uuid"],
        document=document
    )

    print("✅ Profile stored successfully.")
    print(f"Document ID : {response['_id']}")

    return response


def store_profiles_bulk(es, documents):

    ### Store multiple profile documents using Elasticsearch Bulk API.


    if not documents:
        return

    actions = []

    for document in documents:

        actions.append({
            "_index": INDEX_NAME,
            "_id": document["uuid"],
            "_source": document
        })

    success, errors = bulk(es, actions)

    print(f"✅ Bulk inserted {success} profiles.")

    if errors:
        print(f"⚠ {len(errors)} documents failed during bulk insert.")

    return success
