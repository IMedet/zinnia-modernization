#!/usr/bin/env bash
# Verify the zinnia migration graph across an upgrade step.
#   tools/check_migrations.sh <python of OLD env> <python of NEW env>
#   OLD_REF=<git tag of the previous release> (default: step-2-django-4.2)
# 1. new database on both environments with the current code
# 2. database created by the PREVIOUS RELEASE's code on the OLD environment,
#    then upgraded by the current code on the NEW environment
# 3. rollback on NEW to the previous migration, forward again
# 4. the zinnia schema of all three databases must be identical
set -euo pipefail
abs() { echo "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; }
OLD=$(abs "$1"); NEW=$(abs "$2"); OLD_REF=${OLD_REF:-step-2-django-4.2}; PREV=${PREV:-0005}
ROOT=$(cd "$(dirname "$0")/.." && pwd); cd "$ROOT"
export DJANGO_SETTINGS_MODULE=migcheck_settings
TMP=$(mktemp -d)
git worktree add -q --detach "$TMP/old-code" "$OLD_REF"
trap 'git worktree remove --force "$TMP/old-code"; rm -rf "$TMP"' EXIT
ver() { "$1" -c 'import django,sys;print("Django",django.get_version(),"/ Python",sys.version.split()[0])'; }
new_code() { PYTHONPATH="$ROOT:$ROOT/tools" "$@"; }
old_code() { (cd "$TMP/old-code" && PYTHONPATH="$TMP/old-code:$ROOT/tools" "$@"); }
idx() { python3 tools/schema_dump.py "$1" --indexes | grep -E '_idx\(' | sort; }

for side in OLD NEW; do
  py=${!side}; export MIGDB=$TMP/fresh_$side.db
  echo "== new database, current code, $side ($(ver "$py"))"
  new_code "$py" -m django migrate -v0
  new_code "$py" -m django showmigrations zinnia | tail -n +2
  new_code "$py" -m django makemigrations zinnia --check --dry-run
done

export MIGDB=$TMP/upgrade.db
echo "== database created by $OLD_REF code on OLD ($(ver "$OLD"))"
old_code "$OLD" -m django migrate -v0
old_code "$OLD" -m django showmigrations zinnia | tail -n +2
echo "composite indexes before the upgrade:"; idx "$MIGDB"
echo "== upgraded by the current code on NEW ($(ver "$NEW"))"
new_code "$NEW" -m django migrate zinnia
echo "composite indexes after the upgrade:"; idx "$MIGDB"
echo "== rollback on NEW to $PREV, then forward again"
new_code "$NEW" -m django migrate zinnia "$PREV"
new_code "$NEW" -m django migrate zinnia -v0
new_code "$NEW" -m django showmigrations zinnia | tail -n +2

echo "== schema comparison (columns, foreign keys, indexes; column order and index names ignored)"
for db in fresh_OLD fresh_NEW upgrade; do
  python3 tools/schema_dump.py "$TMP/$db.db" > "$TMP/$db.sql"
  printf "%-10s %s schema facts\n" "$db" "$(wc -l < "$TMP/$db.sql")"
done
diff "$TMP/fresh_OLD.sql" "$TMP/upgrade.sql"
diff "$TMP/fresh_NEW.sql" "$TMP/upgrade.sql"
echo "composite index names, new vs upgraded database:"
diff <(idx "$TMP/fresh_NEW.db") <(idx "$TMP/upgrade.db")
echo "  identical"
echo "RESULT: identical schema on new and upgraded databases"
