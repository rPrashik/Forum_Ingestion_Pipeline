import json
import os
import pika


class QueueManager:

    def __init__(
        self,
        host=None,
        port=None,
        queue_name="profile_discovery_queue",
        username=None,
        password=None
    ):
        self.host = host or os.getenv("RABBITMQ_HOST", "localhost")
        self.port = port or int(os.getenv("RABBITMQ_PORT", 5672))
        self.username = username or os.getenv("RABBITMQ_USER", "guest")
        self.password = password or os.getenv("RABBITMQ_PASS", "guest")
        self.queue_name = queue_name

        self.connection = None
        self.channel = None

    def connect(self):
        """
        Establish RabbitMQ connection.
        """

        if self.connection is not None:
            return

        credentials = pika.PlainCredentials(self.username, self.password)
        self.connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=self.host,
                port=self.port,
                credentials=credentials
            )
        )

        self.channel = self.connection.channel()

        self.channel.queue_declare(
            queue=self.queue_name,
            durable=True
        )

        self.channel.basic_qos(prefetch_count=1)

    def publish(self, message: dict):
        """
        Publish a JSON message.
        """

        self.connect()

        self.channel.basic_publish(
            exchange="",
            routing_key=self.queue_name,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )

    def consume(self, callback):
        """
        Start consuming messages.
        """

        self.connect()

        self.channel.basic_consume(
            queue=self.queue_name,
            on_message_callback=callback
        )

        print(f"Listening on '{self.queue_name}'...\n")

        self.channel.start_consuming()

    def acknowledge(self, delivery_tag):
        """
        Acknowledge processed message.
        """

        self.channel.basic_ack(
            delivery_tag=delivery_tag
        )

    def close(self):

        if self.connection and self.connection.is_open:
            self.connection.close()