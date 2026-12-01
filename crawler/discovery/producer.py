import json
import os
import pika

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.getenv("RABBITMQ_PASS", "guest")
QUEUE_NAME = "profile_discovery_queue"


class DiscoveryProducer:
    def __init__(self):
        credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=RABBITMQ_HOST,
                port=RABBITMQ_PORT,
                credentials=credentials
            )
        )

        self.channel = self.connection.channel()

        self.channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True
        )

    def publish_uid(self, platform: str, uid: int):

        message = {
            "platform": platform,
            "uid": uid
        }

        self.channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )

        print(f"[✓] Published UID {uid} ({platform})")

    def close(self):
        self.connection.close()


if __name__ == "__main__":

    producer = DiscoveryProducer()

    producer.publish_uid(
        platform="raidforums",
        uid=713791
    )

    producer.close()