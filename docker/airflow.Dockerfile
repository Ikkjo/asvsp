FROM apache/spark:4.2.0-java17 AS spark
FROM apache/airflow:3.3.2-python3.10
USER root
COPY --from=spark /opt/java/openjdk /opt/java/openjdk
COPY --from=spark /opt/spark /opt/spark
ENV JAVA_HOME=/opt/java/openjdk SPARK_HOME=/opt/spark HADOOP_USER_NAME=spark \
    PYSPARK_PYTHON=python3 TZ=UTC
RUN mkdir -p /cache /opt/airflow/state && chown 185:0 /cache /opt/airflow/state
USER airflow
COPY config /app/config
COPY scripts /app/scripts
COPY dags /opt/airflow/dags
