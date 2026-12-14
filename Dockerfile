FROM apache/spark:4.2.0-java17
USER root
RUN python3 -m pip install --no-cache-dir confluent-kafka==2.12.2 requests==2.32.5 psycopg2-binary==2.9.11 \
    && mkdir /cache && chown spark:spark /cache
WORKDIR /app
COPY config config
COPY scripts scripts
ENV HOME=/tmp PYTHONUNBUFFERED=1 PYSPARK_PYTHON=python3
USER spark
ENTRYPOINT ["/usr/bin/tini","--"]
