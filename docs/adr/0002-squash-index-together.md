# ADR 0002 – Replace `index_together` and squash migrations 0001–0006

- Status: accepted
- Date: 2026-12-17
- Context: upgrade step 3 (Django 4.2 LTS → 5.2 LTS)

## Context

Django 5.1 removed `Meta.index_together`. Two consequences for Zinnia:

1. `AbstractEntry.Meta.index_together` makes the `Entry` model fail at import
   time (`TypeError: 'class Meta' got invalid attribute(s): index_together`).
2. The historical migrations 0001 and 0003 still contain `index_together`.
   On Django 5.1+ `CreateModel` no longer creates those indexes, so when a
   **new** database is migrated, `AlterIndexTogether` in 0003 cannot find
   the index it must drop and stops with
   `ValueError: Found wrong number (0) of constraints for zinnia_entry(slug, creation_date)`.
   Every test run builds a new database, so all 308 tests failed.

## Decision

- Declare the two composite indexes with `Meta.indexes`.
- Generate migration `0006_entry_indexes` **on Django 4.2** (where
  `index_together` still works). It contains two `RenameIndex` operations
  that give the existing indexes stable names. PostgreSQL renames them in
  the catalog; SQLite has no index rename, so Django drops and recreates
  the two indexes (about 0.3 s for 100,000 entries,
  evidence/step3/migration_timing.txt). No table is rebuilt, no data changes.
- Squash 0001–0006 into `0001_squashed_0006` and edit it by hand:
  the composite indexes are created by `indexes=[...]` with the names used
  by 0006, the `RenameIndex` operations and the 0003 data migration (a no-op
  on an empty database) are removed.
- Keep the original migrations for one release so existing databases can
  move through 0006; remove them in the release after (standard Django
  squash procedure).

## Alternatives considered

| Option | Why not |
|---|---|
| Edit migrations 0001/0003 in place | Rewrites history that existing installations have already applied; schema of old and new databases could diverge silently. |
| Keep `index_together` through a compatibility shim | Not possible – the option is rejected by the model metaclass on 5.1+. |
| Drop the composite indexes | Changes query performance of the archive and detail views. |

## Verification (evidence/step3/migrations.log)

- New database on Django 4.2 and on 5.2: only `0001_squashed_0006` is applied,
  `makemigrations --check` reports no changes.
- Existing database created by the previous release's code (tag
  `step-2-django-4.2`, Django 4.2, auto-named indexes), then upgraded by the
  new code on Django 5.2: `0006_entry_indexes` applies and gives the indexes
  the same names a new database gets.
- Rollback on 5.2 from 0006 to 0005 works (`RenameIndex` with `old_fields`
  is a no-op backwards; the indexes keep their new names and columns).
- The `zinnia_*` schema of the three databases is identical (columns with
  type, NOT NULL, default and key; foreign keys; indexes and their names).
  Only the column order differs on the upgraded SQLite database, because
  SQLite rebuilds a table on `AlterField` (migration 0003).

## Consequences

- Step-3 code needs Django ≥ 4.1 (`RenameIndex`), so the rollback target of
  step 3 is the step-2 environment (Django 4.2), not Django 3.2.
