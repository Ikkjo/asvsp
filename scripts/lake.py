"""Publish complete files on HDFS. Spark ignores files prefixed with a dot."""

import requests

READY = "curated/_POWER_B01_READY"
ROOT = "hdfs://namenode:9000/air"
WEB = "http://namenode:9870/webhdfs/v1/air/"


def request(method, path, op, **params):
    response = requests.request(
        method,
        WEB + path,
        timeout=20,
        allow_redirects=False,
        params={"user.name": "spark", "op": op, **params},
    )
    if response.status_code != 404:
        response.raise_for_status()
    return response


def exists(path):
    return request("GET", path, "GETFILESTATUS").status_code == 200


def publish(path, data):
    folder, name = path.rsplit("/", 1)
    temp = f"{folder}/.{name}"
    result = request("PUT", temp, "CREATE", overwrite="true")
    result.raise_for_status()
    requests.put(result.headers["Location"], data=data, timeout=60).raise_for_status()
    result = request("PUT", temp, "RENAME", destination="/air/" + path)
    result.raise_for_status()
    if not result.json()["boolean"]:
        raise RuntimeError(f"Could not publish {path}")
