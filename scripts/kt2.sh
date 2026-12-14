#!/usr/bin/env bash
# The running terminal may predate addition of the current user to the docker group.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! docker info >/dev/null 2>&1 && [[ " $(id -nG "$(id -un)") " == *" docker "* ]] && [[ " $(id -nG) " != *" docker "* ]]; then
    printf -v command '%q ' bash scripts/kt2.sh "$@"
    exec sg docker -c "$command"
fi
case "${1:-}" in
    up) docker compose up --build -d ;;
    status) docker compose ps -a
            docker compose exec -T airflow airflow dags list-runs air_quality ;;
    rerun) docker compose exec -T airflow airflow dags trigger air_quality ;;
    check) docker compose run --rm --no-deps stream python3 scripts/check.py ;;
    demo) docker compose run --rm --no-deps stream /opt/spark/bin/spark-submit --master 'local[2]' scripts/batch.py --demo ;;
    down) docker compose down ;;
    *) echo "Usage: bash scripts/kt2.sh {up|status|rerun|check|demo|down}" >&2; exit 2 ;;
esac
