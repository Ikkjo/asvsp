"""Check results. Only the final Airflow task publishes readiness."""

import json
import sys
import time
from math import isclose

import psycopg2
import requests
from lake import READY, WEB, exists, publish, request


def check(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)
    print("OK:", message)


def check_batch(*, regression):
    summary = request("GET", "raw/eea", "GETCONTENTSUMMARY").json()["ContentSummary"]
    check(
        summary["fileCount"] == 401 and summary["length"] > 300_000_000,
        f"EEA: {summary['fileCount']} files, {summary['length']} bytes",
    )
    power = request("GET", "raw/power-v2", "GETCONTENTSUMMARY").json()["ContentSummary"]
    check(power["fileCount"] == 6, "NASA POWER: six UTC series")
    for path in [
        "curated/comparison",
        "silver/points",
        "silver/hourly",
        "curated/reference",
        "curated/monthly",
    ]:
        check(exists(path + "/_SUCCESS"), path)
    with psycopg2.connect("") as db, db.cursor() as cursor:
        cursor.execute("SELECT count(*), count(distinct city), min(hours) FROM monthly")
        count, cities, hours = cursor.fetchone()
        check(count == 144 and cities == 6 and hours > 0, "B01: six cities x 24 months")
        cursor.execute("SELECT count(*), min(hours) FROM comparison")
        count, minimum = cursor.fetchone()
        check(
            0 < count <= 216 and minimum >= 24, f"B01: {count} matched city-pair months"
        )
        # The live sources can revise historical data. Only the manual check
        # asserts numerical agreement with the KT2 snapshot in the slides.
        if not regression:
            return
        check(count == 195, "KT2 snapshot: 195 comparisons")
        cursor.execute(
            "SELECT pm25, hours FROM monthly WHERE city='Beograd' ORDER BY period LIMIT 2"
        )
        jan, feb = cursor.fetchall()
        check(
            (jan[1], feb[1]) == (680, 694)
            and isclose(feb[0] - jan[0], -3.85445, abs_tol=0.0001),
            f"Beograd, Jan/Feb 2024: PM2.5 {jan[0]:.1f} -> {feb[0]:.1f}",
        )
        cursor.execute("""SELECT hours, d25, d10 FROM comparison WHERE rs_city='Beograd'
                        AND at_city='Wien' AND period='2024-01-01'""")
        n, d25, d10 = cursor.fetchone()
        check(
            n == 102
            and isclose(d25, 22.87, abs_tol=0.005)
            and isclose(d10, 26.34, abs_tol=0.005),
            f"Beograd - Wien, Jan 2024: {n} hours, PM2.5 {d25:.2f}, PM10 {d10:.2f}",
        )


def check_live():
    with psycopg2.connect("") as db, db.cursor() as cursor:
        deadline = time.monotonic() + 100
        while True:
            cursor.execute("""SELECT country, count(*), count(p90), count(*) FILTER
                           (WHERE (city IS NULL) <> (p90 IS NULL)), max(last_event) FROM live
                           WHERE last_event >= now() - interval '8 minutes' GROUP BY country""")
            countries = cursor.fetchall()
            ready = {
                c for c, _, matched, errors, _ in countries if matched and not errors
            }
            if ready == {"RS", "AT"} or time.monotonic() >= deadline:
                break
            time.sleep(5)
        check(
            ready == {"RS", "AT"},
            f"R01: recent locations and P90 matches in RS and AT: {countries}",
        )
    files = request("GET", "raw/sensors", "LISTSTATUS").json()["FileStatuses"][
        "FileStatus"
    ]
    paths = sorted(
        f["pathSuffix"] for f in files if f["pathSuffix"].endswith(".jsonl")
    )[-9:]
    ids = []
    for path in paths:
        response = requests.get(
            WEB + "raw/sensors/" + path,
            timeout=20,
            params={"op": "OPEN", "user.name": "spark"},
        )
        response.raise_for_status()
        ids.extend(json.loads(line)["id"] for line in response.iter_lines())
    check(
        ids and len(ids) == len(set(ids)),
        f"{len(ids)} distinct IDs in {len(paths)} recent files",
    )
    dashboard = requests.get(
        "http://grafana:3000/api/dashboards/uid/vazduh", timeout=10
    )
    dashboard.raise_for_status()
    panels = dashboard.json()["dashboard"]["panels"]
    check(len(panels) == 3, "Grafana: three panels")
    for panel in panels:
        data = requests.post(
            "http://grafana:3000/api/ds/query",
            timeout=15,
            json={"queries": panel["targets"], "from": "now-6h", "to": "now"},
        )
        data.raise_for_status()
        check(data.json()["results"]["A"]["status"] == 200, panel["title"])


if __name__ == "__main__":
    publishing = "--publish" in sys.argv
    if not publishing:
        deadline = time.monotonic() + 900
        if not exists(READY):
            print("Waiting for air_quality. Check its task logs in Airflow.")
        while not exists(READY):
            if time.monotonic() >= deadline:
                raise SystemExit(
                    "Airflow has not published the reference after 15 minutes"
                )
            time.sleep(10)
    check_batch(regression=not publishing)
    if publishing:
        if not exists(READY):
            publish(READY, b"comparison, monthly and reference\n")
    else:
        check(exists(READY), "Airflow verified B01 and reference")
        check_live()
