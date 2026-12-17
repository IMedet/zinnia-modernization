#!/usr/bin/env bash
# Verify the zinnia migration graph across an upgrade step.
#   tools/check_migrations.sh <python of OLD env> <python of NEW env>
# 1. new DB on both envs   2. DB built on OLD at the previous migration,
# migrated on NEW          3. rollback on NEW   4. schemas must be identical
set -euo pipefail
OLD=$1; NEW=$2; PREV=${PREV:-0005}
cd "$(dirname "$0")/.."
export DJANGO_SETTINGS_MODULE=migcheck_settings PYTHONPATH=.:tools
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
ver() { "$1" -c 'import django,sys;print("Django",django.get_version(),"/ Python",sys.version.split()[0])'; }
dj() { "$1" -m django "${@:2}"; }

for side in OLD NEW; do
  py=${!side}; export MIGDB=$TMP/fresh_$side.db
  echo "== new database on $side ($(ver "$py"))"
  dj "$py" migrate -v0
  dj "$py" showmigrations zinnia | tail -n +2
  dj "$py" makemigrations zinnia --check --dry-run
done

export MIGDB=$TMP/upgrade.db
echo "== database built on OLD up to $PREV, then upgraded on NEW"
dj "$OLD" migrate -v0; dj "$OLD" migrate zinnia "$PREV" -v0
dj "$NEW" migrate zinnia
echo "== rollback on NEW to $PREV, then forward again"
dj "$NEW" migrate zinnia "$PREV"
python3 tools/schema_dump.py "$MIGDB" --indexes | grep '_idx'
dj "$NEW" migrate zinnia -v0
dj "$NEW" showmigrations zinnia | tail -n +2

echo "== schema comparison (tables + indexes)"
for db in fresh_OLD fresh_NEW upgrade; do
  python3 tools/schema_dump.py "$TMP/$db.db" > "$TMP/$db.sql"
  printf '%-10s %s statements\n' "$db" "$(wc -l < "$TMP/$db.sql")"
done
diff "$TMP/fresh_OLD.sql" "$TMP/upgrade.sql"
diff "$TMP/fresh_NEW.sql" "$TMP/upgrade.sql"
echo "composite indexes:"; python3 tools/schema_dump.py "$TMP/upgrade.db" --indexes | grep '_idx'
echo "RESULT: identical schema on new and upgraded databases"
