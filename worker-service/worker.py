from kafka import KafkaConsumer, KafkaProducer
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
import json
import time
import random
import os

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(DATABASE_URL)

consumer = KafkaConsumer(
    "notifications",
    bootstrap_servers="kafka:9092",
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    auto_offset_reset="earliest",
    group_id="notification-workers"
)

producer = KafkaProducer(
    bootstrap_servers="kafka:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

print("Worker started. Waiting for events...", flush=True)

for message in consumer:

    event = message.value
    notification_id = event["notification_id"]

    print(f"Received event: {event}", flush=True)

    retries = 3
    success = False

    while retries > 0 and not success:

        try:

            with engine.connect() as connection:

                connection.execute(
                    text("""
                        UPDATE notifications
                        SET status='PROCESSING'
                        WHERE id=:id
                    """),
                    {"id": notification_id}
                )

                connection.commit()

                print(f"Notification {notification_id} PROCESSING", flush=True)

                time.sleep(3)

                simulated_failure = random.choice([True, False])

                if simulated_failure:
                    raise Exception("Simulated notification failure")

                connection.execute(
                    text("""
                        UPDATE notifications
                        SET status='SENT'
                        WHERE id=:id
                    """),
                    {"id": notification_id}
                )

                connection.commit()

                print(f"Notification {notification_id} SENT", flush=True)

                success = True

        except Exception as e:

            retries -= 1

            print(f"Error: {e}", flush=True)
            print(f"Retries left: {retries}", flush=True)

            time.sleep(5)

    if not success:

        print(f"Notification {notification_id} moved to DLQ", flush=True)

        producer.send(
            "notification-dlq",
            {
                "notification_id": notification_id,
                "reason": "Retries exhausted"
            }
        )

        producer.flush()

        with engine.connect() as connection:

            connection.execute(
                text("""
                    UPDATE notifications
                    SET status='FAILED'
                    WHERE id=:id
                """),
                {"id": notification_id}
            )

            connection.commit()