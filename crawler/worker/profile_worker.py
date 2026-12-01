import json
import pika

from crawler.discovery.producer import (
    QUEUE_NAME,
    RABBITMQ_HOST,
    RABBITMQ_PORT,
    RABBITMQ_USER,
    RABBITMQ_PASS,
)

from auth.login import login

from scraper.profile_scraper import fetch_profile
from parser.profile_parser import parse_profile
from mapper.schema_mapper import map_to_schema

from storage.elastic_client import get_elastic_client
from storage.index_manager import create_index
from storage.profile_storage import store_profile



BASE_URL = "https://raidforums.as"



def uid_to_profile_url(uid):

    return (
        f"{BASE_URL}"
        f"/member?action=profile&uid={uid}"
    )



def process_profile(uid, session, es):

    profile_url = uid_to_profile_url(uid)


    print(
        f"Processing UID: {uid}"
    )

    print(
        f"URL: {profile_url}"
    )


    soup = fetch_profile(
        session,
        profile_url
    )


    if soup is None:

        print(
            f"Failed UID: {uid}"
        )

        return



    parsed = parse_profile(
        session,
        soup,
        profile_url
    )


    document = map_to_schema(
        parsed
    )


    store_profile(
        es,
        document
    )


    print(
        f"Stored UID: {uid}"
    )





def callback(
    channel,
    method,
    properties,
    body
):

    try:

        message = json.loads(
            body
        )


        uid = message["uid"]
        if uid == 365679:
            print(f"Skipping UID {uid}")
            channel.basic_ack(
                delivery_tag=method.delivery_tag
            )
            return


        process_profile(
            uid,
            session,
            es
        )


        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )


    except Exception as e:

        print(
            f"Worker error: {e}"
        )


        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )





if __name__ == "__main__":


    session = login()


    es = get_elastic_client()

    create_index(
        es
    )


    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            port=RABBITMQ_PORT,
            credentials=pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS),
            heartbeat=600,
            blocked_connection_timeout=300
        )
    )


    channel = connection.channel()


    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True
    )


    channel.basic_qos(
        prefetch_count=1
    )


    print(
        "Profile Worker Started..."
    )


    channel.basic_consume(
        queue=QUEUE_NAME,
        on_message_callback=callback
    )


    channel.start_consuming()