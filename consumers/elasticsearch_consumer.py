import json

import requests
from confluent_kafka import Consumer, KafkaException


TABLES = ["grades", "courses", "units", "lessons"]


def sync_batch(messages):
    lines = []
    for message in messages:
        if message.error():
            raise KafkaException(message.error())
        if message.value() is None:  # Kafka tombstone
            continue

        event = json.loads(message.value())
        index = message.topic().split(".")[-1]
        delete = event["op"] == "d"
        record = event["before"] if delete else event["after"]
        action = "delete" if delete else "index"
        lines.append(json.dumps({action: {"_index": index, "_id": record["id"]}}))
        if not delete:
            lines.append(json.dumps(record))

    if not lines:
        return
    response = requests.post(
        "http://elasticsearch:9200/_bulk",
        data="\n".join(lines) + "\n",
        headers={"Content-Type": "application/x-ndjson"},
        timeout=30,
    )
    response.raise_for_status()
    for item in response.json()["items"]:
        result = next(iter(item.values()))
        if "error" in result:
            raise RuntimeError(result["error"])


def main():
    consumer = Consumer({
        "bootstrap.servers": "kafka:9092",
        "group.id": "grades-elasticsearch",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
        "topic.metadata.refresh.interval.ms": 10000,
    })
    # A pattern matches existing topics and picks up new ones as they appear.
    consumer.subscribe([r"^educational\.public\.(" + "|".join(TABLES) + ")$"])
    try:
        while True:
            messages = consumer.consume(500, timeout=1)
            if messages:
                sync_batch(messages)
                consumer.commit(asynchronous=False)
    finally:
        consumer.close()


if __name__ == "__main__":
    main()
