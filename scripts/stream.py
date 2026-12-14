"""Event-time hourly PM aggregates enriched with the B01 reference series."""

import time

import psycopg2
from download import config
from lake import READY, ROOT, exists
from psycopg2.extras import execute_values
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

SCHEMA = """id long, timestamp string,
 location struct<country:string,indoor:int,id:bigint,latitude:string,longitude:string>,
 sensor struct<sensor_type:struct<name:string>>,
 sensordatavalues array<struct<value_type:string,value:string>>"""


def save(frame, batch_id):
    # Only a few hundred aggregate updates per trigger. A repeated batch replaces the same keys.
    rows = frame.collect()
    if not rows:
        return
    with psycopg2.connect("") as db, db.cursor() as cursor:
        execute_values(
            cursor,
            """
            INSERT INTO live VALUES %s ON CONFLICT (hour_utc, country, location_id)
            DO UPDATE SET (city,pm10,pm25,readings,quarters,p90,last_event) =
            (excluded.city,excluded.pm10,excluded.pm25,excluded.readings,
             excluded.quarters,excluded.p90,excluded.last_event)
        """,
            rows,
        )
    print(f"Trigger {batch_id}: {len(rows)} location-hours")


def city_area():
    # Approximate public coordinates. These study areas are disjoint.
    city = F.lit(None).cast("string")
    for row in config("cities"):
        lat, lon = float(row["latitude"]), float(row["longitude"])
        a = (
            F.sin(F.radians(F.col("location.latitude").try_cast("double") - lat) / 2)
            ** 2
        )
        b = (
            F.sin(F.radians(F.col("location.longitude").try_cast("double") - lon) / 2)
            ** 2
        )
        distance = 12742 * F.asin(
            F.sqrt(
                a
                + b
                * F.cos(F.radians(F.lit(lat)))
                * F.cos(F.radians(F.col("location.latitude").try_cast("double")))
            )
        )
        city = F.when(
            (F.col("location.country") == row["country"]) & (distance <= 15),
            row["city"],
        ).otherwise(city)
    return city


def start(spark):
    records = (
        spark.readStream.schema(SCHEMA)
        .json(ROOT + "/raw/sensors")
        .filter("location.country IN ('RS', 'AT') AND location.indoor = 0")
        .filter("sensor.sensor_type.name IN ('SDS011','PMS7003','PMS5003','SPS30')")
        .select(
            "location.country",
            F.col("location.id").alias("location_id"),
            city_area().alias("city"),
            F.to_timestamp("timestamp").alias("event"),
            F.expr("map_from_entries(sensordatavalues)").alias("v"),
        )
        .selectExpr(
            "*",
            "try_cast(v['P1'] as double) AS pm10",
            "try_cast(v['P2'] as double) AS pm25",
        )
        .filter("event IS NOT NULL AND pm10 >= 0 AND pm25 >= 0")
        .withWatermark("event", "10 minutes")
    )
    hourly = (
        records.groupBy(F.window("event", "1 hour"), "country", "location_id", "city")
        .agg(
            F.avg("pm10").alias("pm10"),
            F.avg("pm25").alias("pm25"),
            F.count("*").alias("readings"),
            F.size(F.collect_set(F.floor(F.minute("event") / 15))).alias("quarters"),
            F.max("event").alias("last_event"),
        )
        .withColumn(
            "local_time", F.from_utc_timestamp("window.start", "Europe/Belgrade")
        )
        .withColumn("month", F.month("local_time"))
        .withColumn("hour", F.hour("local_time"))
    )
    reference = spark.read.parquet(ROOT + "/curated/reference")
    report = hourly.join(
        F.broadcast(reference), ["country", "city", "month", "hour"], "left"
    ).select(
        "window.start",
        "country",
        "location_id",
        "city",
        "pm10",
        "pm25",
        "readings",
        "quarters",
        "p90",
        "last_event",
    )
    return (
        report.writeStream.outputMode("update")
        .trigger(processingTime="1 minute")
        .option("checkpointLocation", ROOT + "/state/pm_hour_rs_at")
        .foreachBatch(save)
        .start()
    )


if __name__ == "__main__":
    print("Waiting for Airflow to verify B01 and the historical profile...")
    while not exists(READY):
        time.sleep(10)
    spark = (
        SparkSession.builder.appName("R01")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.hadoop.dfs.replication", "1")
        .config("spark.sql.shuffle.partitions", 2)
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    start(spark).awaitTermination()
