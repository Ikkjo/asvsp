#!/usr/bin/env python3
"""Save public Sensor.Community observations for Serbia and Austria as JSONL."""

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import fcntl
import json
import logging
from pathlib import Path
import time
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


URL = "https://data.sensor.community/airrohr/v1/filter/country=RS,AT"
USER_AGENT = "ASVSP-KT1/1.0 (+https://github.com/Ikkjo/asvsp)"
COUNTRIES = {"RS", "AT"}
MAX_BYTES = 1_000_000_000
POLL_SECONDS = 60


def deadline_utc(value):
    if value:
        deadline = datetime.fromisoformat(value)
        if deadline.utcoffset() is None:
            raise ValueError("--until must include a UTC offset, for example +01:00")
    else:
        now = datetime.now(ZoneInfo("Europe/Belgrade"))
        deadline = now.replace(hour=9, minute=0, second=0, microsecond=0)
        if deadline <= now:
            deadline += timedelta(days=1)
    return deadline.astimezone(timezone.utc)


def fetch(timeout):
    request = Request(URL, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        observations = json.load(response)
    if not isinstance(observations, list):
        raise ValueError("expected a JSON array from Sensor.Community")
    return observations


def load_saved(output):
    """Rebuild the ID index and discard an interrupted final write."""
    seen = set()
    offset = 0
    for line in output:
        if not line.endswith(b"\n"):
            output.truncate(offset)
            logging.warning("Discarded an incomplete JSONL line at byte %d", offset)
            break
        seen.add(json.loads(line)["id"])
        offset += len(line)
    output.seek(0, 2)
    return seen, output.tell()


def append_new(output, observations, seen, size, max_bytes):
    added = Counter()
    stopped = False
    for observation in observations:
        country = observation["location"]["country"]
        observation_id = observation["id"]
        if country not in COUNTRIES or observation_id in seen:
            continue
        line = json.dumps(observation, ensure_ascii=False, separators=(",", ":"))
        payload = (line + "\n").encode("utf-8")
        if size + len(payload) > max_bytes:
            stopped = True
            break
        output.write(payload)
        size += len(payload)
        seen.add(observation_id)
        added[country] += 1
    output.flush()
    return size, stopped, added


def collect(path, deadline, max_bytes, once):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as output:
        try:
            fcntl.flock(output, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"Another collector is using {path}")
        output.seek(0)
        seen, size = load_saved(output)
        logging.info("Output %s; stop at %s or %d bytes", path, deadline, max_bytes)
        while datetime.now(timezone.utc) < deadline and size < max_bytes:
            started = time.monotonic()
            remaining = (deadline - datetime.now(timezone.utc)).total_seconds()
            try:
                observations = fetch(max(0.1, min(30, remaining)))
            except (OSError, ValueError) as error:
                logging.warning("Poll failed: %s", error)
                if once:
                    return 1
            else:
                if datetime.now(timezone.utc) >= deadline:
                    break
                size, stopped, added = append_new(
                    output, observations, seen, size, max_bytes
                )
                logging.info(
                    "Received %d; saved RS=%d AT=%d; total %d observations, %d bytes",
                    len(observations), added["RS"], added["AT"], len(seen), size,
                )
                if stopped:
                    logging.info("Next complete observation would exceed the byte limit")
                    break
            if once:
                break
            remaining = (deadline - datetime.now(timezone.utc)).total_seconds()
            time.sleep(max(0, min(remaining, POLL_SECONDS - (time.monotonic() - started))))
        logging.info("Finished with %d observations, %d bytes", len(seen), size)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="JSONL file to create or resume")
    parser.add_argument("--until", help="ISO 8601 deadline with UTC offset; default next 09:00 in Belgrade")
    parser.add_argument("--max-bytes", type=int, default=MAX_BYTES)
    parser.add_argument("--once", action="store_true", help="poll once and exit")
    args = parser.parse_args()
    if args.max_bytes <= 0:
        parser.error("--max-bytes must be positive")
    try:
        deadline = deadline_utc(args.until)
    except ValueError as error:
        parser.error(str(error))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    return collect(args.output, deadline, args.max_bytes, args.once)


if __name__ == "__main__":
    raise SystemExit(main())
