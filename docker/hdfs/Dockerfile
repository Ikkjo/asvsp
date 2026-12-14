FROM apache/hadoop:3.5.0
USER root
RUN mkdir -p /dfs/name /dfs/data && chown -R hadoop:users /dfs
COPY --chown=hadoop:users *.xml /opt/hadoop/etc/hadoop/
USER hadoop
ENTRYPOINT ["/usr/local/bin/dumb-init", "--", "/opt/starter.sh"]
