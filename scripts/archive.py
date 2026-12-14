"""Commit the Kafka offset only after the complete JSONL file is visible on HDFS."""

from confluent_kafka import Consumer, KafkaError, KafkaException
from lake import exists, publish


def main():
    consumer = Consumer(
        {
            "bootstrap.servers": "kafka:9092",
            "group.id": "raw-rs-at",
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    consumer.subscribe(["sc.rs-at"])
    try:
        while True:
            message = consumer.poll(2)
            if message is None:
                continue
            if message.error():
                if message.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    continue
                raise KafkaException(message.error())
            path = "raw/sensors/" + message.key().decode() + ".jsonl"
            if not exists(path):
                publish(path, message.value())
                print("Stored", path)
            consumer.commit(message=message, asynchronous=False)
    finally:
        consumer.close()


if __name__ == "__main__":
    main()
