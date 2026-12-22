from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers="kafka:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)


def publish_notification(notification_id: int):
    event = {
        "notification_id": notification_id
    }

    producer.send(
        "notifications",
        value=event
    )

    producer.flush()

    print(f"Published event: {event}")