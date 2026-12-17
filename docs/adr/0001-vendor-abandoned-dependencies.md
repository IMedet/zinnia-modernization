# ADR 0001 – Vendor patched forks of django-tagging and django-xmlrpc

- Status: accepted
- Date: 2026-12-16
- Context: upgrade step 2 (Django 3.2 → 4.2, Python 3.8 → 3.12)

## Context

Two runtime dependencies are abandoned and break on current Django and Python:

| Package | Last release | Breaks on | Error |
|---|---|---|---|
| django-tagging 0.5.0 | 2020-03-06 | Django 4.0 / 4.2 | `ImportError: cannot import name 'smart_text'`; `FullResultSet` on empty WHERE |
| django-xmlrpc 0.1.8 | 2017-10-14 | Python 3.10 / 3.11 | `collections.Callable`, `inspect.getargspec` removed |

A fresh `pip install django-blog-zinnia` on Python 3.13 resolves Django 6.x and
fails at import (evidence/baseline/fresh_install_py313.log). Both packages are
used deeply: tags are a model field (`TagField`) with their own tables, and
`django_xmlrpc` provides the MetaWeblog/pingback endpoint.

## Options

| | A. Vendored fork with minimal patch | B. Replace with django-taggit + stdlib XML-RPC | C. Runtime monkeypatch shim |
|---|---|---|---|
| Effort | ~1 day (2 small patches) | ~2 weeks: new model field, data migration of tags, rewrite of tag views/templatetags/admin widget/search, XML-RPC view | ~1 day |
| Schema change | none | yes (tag tables migrated) | none |
| Risk | low – patch is small and covered by both packages' code paths in Zinnia's 308 tests | high – touches public URLs, templates and stored data | high – patches `django.utils.encoding` and `collections` globally; breaks silently on the next change |
| Reversibility | revert one commit | hard (data migration) | easy |
| Long-term | we own two small packages | best | worst |

## Decision

Option A now, option B as the exit plan (roadmap v2.0).

- Unmodified upstream sources are committed first (sha256 recorded), the
  patch in a second commit, so `git log -p vendor/` is the full patch.
- Each fork has a PEP 440 local version (`0.5.0+zinnia.1`, `0.1.8+zinnia.1`).
  `pyproject.toml` requires exactly these versions, so pip refuses the broken
  PyPI releases instead of installing an application that fails at import.
- `requirements/prod.txt` installs them from `./vendor/`.

## Consequences

- Security advisories for these packages must be watched manually
  (`pip-audit` cannot query a local build). Both have no known advisory.
- The forks are re-tested on every CI run (they are imported by the suite).
- Option B removes this maintenance; estimated in the backlog as DEP-03/DEP-04 follow-ups.
