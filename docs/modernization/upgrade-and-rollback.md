# Upgrade and rollback runbook (0.20 → 1.0.0)

## Path

| Tag | Django | Python | Lock file | Rollback target |
|---|---|---|---|---|
| `v0.0-baseline` | 3.0.4 | 3.8 | `requirements/upgrade-steps/step0-…` | – |
| `step-1-django-3.2` | 3.2.25 LTS | 3.8 | `step1-django-3.2-py3.8.txt` | baseline |
| `step-2-django-4.2` | 4.2.30 LTS | 3.12 | `step2-django-4.2-py3.12.txt` | step 1 (code still passes on 3.2) |
| `step-3-django-5.2` | 5.2.20 LTS | 3.12 / 3.13 | `step3-django-5.2-py3.12.txt` | step 2 (code still passes on 4.2) |
| `v1.0.0` | 5.2.20 LTS | 3.12 / 3.13 | `requirements/prod.txt` | step 2 |

Rule used for every step: the code of step *N* must pass the full suite on
the environment of step *N−1*. Then a rollback only replaces the
environment (or the image), never the database.

## Upgrade procedure (production)

1. **Backup** the database (`sqlite3 demo.db ".backup pre-1.0.db"` or
   `pg_dump`). Keep the previous image tag.
2. **Rehearse** on a copy of the database: run the new image with
   `DJANGO_DB_PATH` pointing at the copy, then `tools/smoke.sh`.
3. **Deploy**: start the new image; the entrypoint runs `migrate`. The only
   schema operation is `zinnia.0006_entry_indexes`: two index renames, no
   table rebuild, no data change (PostgreSQL renames in the catalog; SQLite
   drops and recreates the two indexes, about 0.3 s per 100,000 entries).
4. **Verify**: `tools/smoke.sh https://<host>`, error rate and logs for
   30 minutes.

Go / no-go criteria: CI green on `main` (all 7 jobs), rehearsal smoke test
passed, backup restored once on the rehearsal host.

## Rollback

| Situation | Action | Data loss |
|---|---|---|
| Smoke test fails right after deploy | Redeploy the previous image tag. Migration 0006 can stay: it only renamed indexes, the 0.20 code does not use index names. | none |
| Need to return the schema exactly | `python demo/manage.py migrate zinnia 0005` on the **new** image (0006 is reversible as a no-op), then redeploy the old image | none |
| Data corruption (not expected) | Stop the service, restore the backup from step 1 | changes since the backup |

Rollback was rehearsed: `tools/check_migrations.sh` (in CI on every push)
creates a database with the code of the previous release
(`step-2-django-4.2`) on Django 4.2, upgrades it with the current code on
Django 5.2, rolls 0006 back, applies it again and compares the schema with
new databases (`evidence/step3/migrations.log`).

## Known limits

- Python 3.8 environments cannot run 1.0.0 (`requires-python >= 3.10`).
- Django 6.x is outside the supported range (`< 6.0`): the code was not
  tested on it, and django-contrib-comments (no release since 2022),
  mots-vides and the two forks are unverified there (DEP-05, DEP-13).
  Django 5.2 LTS receives security fixes until April 2028.
