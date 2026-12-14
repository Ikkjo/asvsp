"""Collect once a minute. Publish successive groups of new IDs every 20 s."""

import json
import logging
import sqlite3
import time

import requests
from confluent_kafka import Producer

URL = "https://data.sensor.community/airrohr/v1/filter/country=RS,AT"
PERIOD = 20
logger = logging.getLogger(__name__)


def enqueue(db, readings):
    with db:
        db.executemany(
            "INSERT OR IGNORE INTO queue(id, payload) VALUES (?, ?)",
            (
                (r["id"], json.dumps(r, separators=(",", ":")))
                for r in readings
                if r["location"]["country"] in ("RS", "AT")
            ),
        )


def emit(db, slots, producer):
    count = db.execute(
        "SELECT count(*) FROM queue WHERE payload IS NOT NULL"
    ).fetchone()[0]
    if not count:
        return
    # Persist the outgoing set before sending so a restart can retry that exact file.
    with db:
        db.execute(
            """UPDATE queue SET pending=1 WHERE id IN
                    (SELECT id FROM queue WHERE payload IS NOT NULL ORDER BY id LIMIT ?)
                    AND NOT EXISTS (SELECT 1 FROM queue WHERE pending=1)""",
            ((count + slots - 1) // slots,),
        )
    rows = db.execute(
        "SELECT id, payload FROM queue WHERE pending=1 ORDER BY id"
    ).fetchall()
    key = f"{rows[0][0]}-{rows[-1][0]}"
    payload = "".join(line + "\n" for _, line in rows).encode()
    errors = []
    producer.produce(
        "sc.rs-at",
        key=key,
        value=payload,
        on_delivery=lambda err, msg: errors.append(err) if err else None,
    )
    if producer.flush(10) or errors:
        raise RuntimeError(f"Kafka did not acknowledge {key}: {errors}")
    with db:
        db.execute("UPDATE queue SET payload=NULL,pending=0 WHERE pending=1")
    logger.info("Published %s records to %s", len(rows), key)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    db = sqlite3.connect("/cache/queue.sqlite")
    db.execute(
        "CREATE TABLE IF NOT EXISTS queue(id INTEGER PRIMARY KEY,payload TEXT,pending INTEGER DEFAULT 0)"
    )
    db.execute(
        "CREATE INDEX IF NOT EXISTS waiting ON queue(id) WHERE payload IS NOT NULL"
    )
    db.execute("CREATE INDEX IF NOT EXISTS outgoing ON queue(pending) WHERE pending=1")
    producer = Producer({"bootstrap.servers": "kafka:9092", "enable.idempotence": True})
    tick = time.monotonic()
    cycle = 0
    while True:
        if cycle == 0:
            try:
                reply = requests.get(URL, timeout=8)
                reply.raise_for_status()
                readings = reply.json()
                if not isinstance(readings, list):
                    raise TypeError("Expected an array")
                enqueue(db, readings)
                logger.info("Poll OK, %d observations", len(readings))
            except (requests.RequestException, ValueError, TypeError, KeyError) as exc:
                logger.warning("Poll failed: %s", exc)
        emit(db, 3 - cycle, producer)
        tick += PERIOD
        cycle = (cycle + 1) % 3
        time.sleep(max(0, tick - time.monotonic()))


if __name__ == "__main__":
    main()
