#!/usr/bin/env bash
set -eo pipefail   # bỏ -u để không die khi biến rỗng

BACKUP_DIR="${BACKUP_DIR:-/opt/airflow/backups}"
mkdir -p "$BACKUP_DIR"

STAMP=$(date +"%Y%m%d_%H%M%S")
OUT="${BACKUP_DIR}/mangodb_${STAMP}.sql.gz"

# --- Resolve biến với fallback rõ ràng ---
HOST="${POSTGRES_HOST:-${PGHOST:-localhost}}"
PORT="${POSTGRES_PORT:-${PGPORT:-5432}}"
DB="${POSTGRES_DB:-${PGDATABASE:-}}"
USER="${POSTGRES_USER:-${PGUSER:-}}"
PASS="${POSTGRES_PASSWORD:-${PGPASSWORD:-}}"

# Validate bắt buộc
[ -n "$DB" ]   || { echo "[backup] ERROR: POSTGRES_DB/PGDATABASE not set"; exit 1; }
[ -n "$USER" ] || { echo "[backup] ERROR: POSTGRES_USER/PGUSER not set"; exit 1; }
[ -n "$PASS" ] || { echo "[backup] ERROR: POSTGRES_PASSWORD/PGPASSWORD not set"; exit 1; }

export PGPASSWORD="$PASS"

echo "[backup] Dumping ${DB} from ${HOST}:${PORT} ..."
pg_dump -h "$HOST" -p "$PORT" -U "$USER" -d "$DB" -F p | gzip > "$OUT"
echo "[backup] Done: $OUT"

# Trả path về XCom
echo "$OUT"
