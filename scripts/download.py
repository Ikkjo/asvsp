"""Cache the KT1 EEA manifest and six NASA POWER time series."""

import csv
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from math import isfinite
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

CONFIG = Path(__file__).resolve().parents[1] / "config"
CACHE = Path(os.environ.get("CACHE", "/cache"))


def config(name):
    with (CONFIG / f"{name}.csv").open(encoding="utf-8") as source:
        return list(csv.DictReader(source))


def fetch(url, path):
    if path.is_file():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            with urlopen(url, timeout=60) as response:
                data = response.read()
            if path.suffix == ".parquet":
                if data[:4] != b"PAR1" or data[-4:] != b"PAR1":
                    raise ValueError(f"Invalid Parquet file {url}")
            else:
                list(power_rows(json.loads(data)))
            tmp = path.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(path)
            return path
        except (OSError, ValueError, KeyError):
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def eea(row):
    return fetch(row["url"], CACHE / "eea" / row["country"] / row["url"].split("/")[-1])


PARAMETERS = ("T2M", "RH2M", "WS10M", "PRECTOTCORR", "WD10M", "PS")
START = datetime(2023, 12, 31)
END = datetime(2025, 12, 31)


def power_rows(data):
    header = data["header"]
    if header["time_standard"] != "UTC":
        raise ValueError("NASA POWER must use UTC")
    series = data["properties"]["parameter"]
    for offset in range(((END - START).days + 1) * 24):
        stamp = START + timedelta(hours=offset)
        key = stamp.strftime("%Y%m%d%H")
        values = [series[field].get(key) for field in PARAMETERS]
        if any(
            v is None or v == header["fill_value"] or not isfinite(v) for v in values
        ):
            raise ValueError(f"Missing NASA POWER data at {key} UTC")
        yield (stamp, *map(float, values))


def weather(city):
    params = {
        "parameters": ",".join(PARAMETERS),
        "community": "AG",
        "longitude": city["longitude"],
        "latitude": city["latitude"],
        "start": START.strftime("%Y%m%d"),
        "end": END.strftime("%Y%m%d"),
        "format": "JSON",
        "time-standard": "UTC",
    }
    url = "https://power.larc.nasa.gov/api/temporal/hourly/point?" + urlencode(
        params, safe=","
    )
    return fetch(url, CACHE / "power-v2" / (city["city"] + ".json"))


def download():
    with ThreadPoolExecutor(max_workers=6) as pool:
        files = list(pool.map(eea, config("eea")))
    size = sum(p.stat().st_size for p in files)
    print(f"EEA: {len(files)} files, {size} bytes", flush=True)
    if size <= 300_000_000:
        raise ValueError("Incomplete EEA archive")
    return files + [weather(city) for city in config("cities")]


if __name__ == "__main__":
    download()
