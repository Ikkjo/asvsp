"""Load missing EEA and NASA POWER files into the raw HDFS zone."""

from concurrent.futures import ThreadPoolExecutor

from download import CACHE, download
from lake import exists, publish


def upload(file):
    path = "raw/" + file.relative_to(CACHE).as_posix()
    if not exists(path):
        publish(path, file.read_bytes())


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(upload, download()))
