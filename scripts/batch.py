"""Build hourly city series, the B01 report and a static reference for R01/R03."""

import sys

import psycopg2
import requests
from download import config, power_rows
from lake import ROOT, WEB
from psycopg2.extras import execute_values
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F


def weather_rows():
    for city in config("cities"):
        name = city["city"]
        r = requests.get(
            WEB + f"raw/power-v2/{name}.json",
            timeout=30,
            params={"op": "OPEN", "user.name": "spark"},
        )
        r.raise_for_status()
        for row in power_rows(r.json()):
            yield (name, *row)


def b01(hourly):
    # Compare city pairs at the same instant. Match weather at POWER's precision.
    complete = hourly.na.drop(subset=["pm10", "pm25"])
    rs = complete.where("country = 'RS'").alias("rs")
    at = complete.where("country = 'AT'").alias("at")
    return (
        rs.join(at, "utc")
        .where(
            "abs(round(rs.temperature - at.temperature, 2)) <= 2 "
            "AND abs(round(rs.wind - at.wind, 2)) <= 1"
        )
        .groupBy(
            F.col("rs.city").alias("rs_city"),
            F.col("at.city").alias("at_city"),
            F.trunc("rs.local_time", "month").alias("period"),
        )
        .agg(
            F.count("*").alias("hours"),
            F.avg(F.expr("rs.pm10 - at.pm10")).alias("d10"),
            F.avg(F.expr("rs.pm25 - at.pm25")).alias("d25"),
            F.avg("rs.pm25").alias("rs25"),
            F.avg("at.pm25").alias("at25"),
        )
        .where("hours >= 24")
    )


def city_months(hourly):
    monthly = (
        hourly.na.drop(subset=["pm10", "pm25"])
        .groupBy("city", F.trunc("local_time", "month").alias("period"))
        .agg(
            F.avg("pm10").alias("pm10"),
            F.avg("pm25").alias("pm25"),
            F.avg("temperature").alias("temperature"),
            F.avg("wind").alias("wind"),
            F.count("*").alias("hours"),
        )
    )
    months = Window.partitionBy("city").orderBy("period")
    return monthly.withColumn("change_pm25", F.col("pm25") - F.lag("pm25").over(months))


def station_catalog(spark):
    metadata = config("stations")
    stations = {row["samplingpoint"]: row for row in metadata}
    if len(stations) != len(metadata):
        raise ValueError("Ambiguous EEA station metadata")
    mapping = []
    for row in config("eea"):
        key = row["country"] + "/" + row["url"].split("/")[-1].removesuffix(".parquet")
        meta = stations.get(key, {})
        mapping.append(
            (
                key,
                row["country"],
                row["city"] or None,
                meta.get("station"),
                meta.get("area"),
                int(meta["altitude_m"]) if meta.get("altitude_m") else None,
            )
        )
    return spark.createDataFrame(
        mapping,
        "Samplingpoint string, country string, city string, station string, area string, altitude_m int",
    )


def run(spark):
    catalog = station_catalog(spark)
    points = (
        spark.read.option("recursiveFileLookup", "true")
        .parquet(ROOT + "/raw/eea")
        .filter(
            "AggType='hour' AND Validity=1 AND Verification=1 AND Unit='ug.m-3'"
            " AND Value IS NOT NULL AND Pollutant IN (5,6001)"
        )
        .join(F.broadcast(catalog), "Samplingpoint")
        .selectExpr(
            "country",
            "city",
            "Samplingpoint",
            "station",
            "area",
            "altitude_m",
            "Pollutant",
            "Start - INTERVAL 1 HOUR AS utc",
            "cast(Value as double) AS pm",
        )
    )
    points.write.mode("overwrite").partitionBy("country").parquet(
        ROOT + "/silver/points"
    )
    points = spark.read.parquet(ROOT + "/silver/points")
    # Both countries share the same civil clock in 2024 and 2025.
    cities = (
        points.where("city IS NOT NULL")
        .withColumn("local_time", F.from_utc_timestamp("utc", "Europe/Belgrade"))
        .filter("year(local_time) IN (2024,2025)")
        .groupBy("country", "city", "utc", "local_time")
        .pivot("Pollutant", [5, 6001])
        .agg(F.percentile_approx("pm", 0.5))
        .withColumnRenamed("5", "pm10")
        .withColumnRenamed("6001", "pm25")
    )
    weather = spark.createDataFrame(
        spark.sparkContext.parallelize(list(weather_rows()), 12),
        "city string, utc timestamp, temperature double, humidity double, wind double, rain double, wind_direction_deg double, pressure_kpa double",
    )
    hourly = cities.join(weather, ["city", "utc"], "left")
    hourly.write.mode("overwrite").partitionBy("city").parquet(ROOT + "/silver/hourly")
    hourly = spark.read.parquet(ROOT + "/silver/hourly")
    if hourly.where(
        "temperature IS NULL OR humidity IS NULL OR wind IS NULL OR rain IS NULL OR wind_direction_deg IS NULL OR pressure_kpa IS NULL"
    ).take(1):
        raise ValueError("An EEA city-hour had no matching NASA POWER weather")
    reference = (
        hourly.groupBy(
            "country",
            "city",
            F.month("local_time").alias("month"),
            F.hour("local_time").alias("hour"),
        )
        .agg(F.count("pm25").alias("n"), F.percentile_approx("pm25", 0.9).alias("p90"))
        .filter("n >= 30")
    )
    reference.write.mode("overwrite").parquet(ROOT + "/curated/reference")
    comparison = b01(hourly)
    comparison.write.mode("overwrite").parquet(ROOT + "/curated/comparison")
    pairs = spark.read.parquet(ROOT + "/curated/comparison").collect()
    monthly = city_months(hourly)
    monthly.write.mode("overwrite").parquet(ROOT + "/curated/monthly")
    rows = monthly.drop("change_pm25").collect()
    if len(rows) != 144:
        raise ValueError(f"Expected 6 cities x 24 months, got {len(rows)}")
    with psycopg2.connect("") as db, db.cursor() as cursor:
        cursor.execute("""CREATE TABLE IF NOT EXISTS comparison (
            rs_city text, at_city text, period date, hours integer,
            d10 double precision, d25 double precision, rs25 double precision, at25 double precision,
            PRIMARY KEY (rs_city, at_city, period))""")
        cursor.execute("GRANT SELECT ON comparison TO dashboard")
        cursor.execute("TRUNCATE comparison, monthly")
        execute_values(cursor, "INSERT INTO comparison VALUES %s", pairs)
        execute_values(cursor, "INSERT INTO monthly VALUES %s", rows)
    print(
        "B01:",
        len(pairs),
        "pair-months;",
        len(rows),
        "city-months;",
        reference.count(),
        "reference groups",
    )


if __name__ == "__main__":
    spark = (
        SparkSession.builder.appName("B01")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.hadoop.dfs.replication", "1")
        .config("spark.sql.shuffle.partitions", 6)
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    try:
        if "--demo" in sys.argv:
            report = b01(spark.read.parquet(ROOT + "/silver/hourly"))
            report.where("rs_city='Beograd' AND at_city='Wien'").orderBy(
                "period"
            ).select(
                "rs_city",
                "at_city",
                "period",
                "hours",
                *[F.round(c, 2).alias(c) for c in ("rs25", "at25", "d25", "d10")],
            ).show(12)
        else:
            run(spark)
    finally:
        spark.stop()
