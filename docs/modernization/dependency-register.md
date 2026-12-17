# Dependency register

Snapshot of every runtime and build dependency before (2020 pins, upstream
commit 881101a9) and after modernization (release 1.0.0, 2026-12-17).
Source: PyPI JSON API (`evidence/baseline/dependency_inventory.txt`),
`pip-audit` (`evidence/*/pip_audit.json`). CVE = known vulnerabilities
reported by pip-audit for the pinned version.

| ID | Dependency | Before (release date) | CVE before | After | CVE after | Status / decision |
|---|---|---|---|---|---|---|
| DEP-01 | Django | 3.0.4 (2020-03) – EOL 2021-04 | 35 | 5.2.20 LTS (support to 2028-04) | 0 | Upgraded in three LTS steps 3.0 → 3.2 → 4.2 → 5.2 |
| DEP-02 | Python | 3.8 – EOL 2024-10 | – | 3.12 and 3.13 | – | Upgraded with Django step 2; CI tests both |
| DEP-03 | django-tagging | 0.5.0 (2020-03), abandoned | 0 | 0.5.0+zinnia.1 (vendored fork) | n/a | Fork (ADR 0001); exit plan: django-taggit (v2.0) |
| DEP-04 | django-xmlrpc | 0.1.8 (2017-10), abandoned | 0 | 0.1.8+zinnia.1 (vendored fork) | n/a | Fork (ADR 0001); exit plan: stdlib `SimpleXMLRPCDispatcher` |
| DEP-05 | django-contrib-comments | 1.9.2 (2019-12) | 0 | 2.2.0 (2022-01, last release) | 0 | Upgraded; **watch**: no release since 2022, untested on Django 6 (emits RemovedInDjango60Warning about the URLField default scheme) |
| DEP-06 | pyparsing | 2.4.6 | 0 | 3.3.4 | 0 | Upgraded; code moved to the snake_case API |
| DEP-07 | nose (test runner) | 1.3.7 (2015), broken on Py ≥ 3.10 | – | removed | – | Replaced by Django's DiscoverRunner (`runtests.py`) |
| DEP-08 | zc.buildout + versions.cfg | buildout 2.x | – | removed | – | Replaced by `pyproject.toml` + `requirements/*.txt` locked with uv |
| DEP-09 | beautifulsoup4 (+ soupsieve) | 4.8.2 / 2.0 | 0 / 10 | 4.15.0 / 4.1.5 | 0 | Upgraded; `findParent`/`text=` replaced |
| DEP-10 | docutils | 0.16 | 0 | 0.23.1 | 0 | Upgraded; `writer_name` replaced by a Writer instance |
| DEP-11 | pytz | 2019.3 | 0 | removed | – | Not used since Django 4.0 (zoneinfo) |
| DEP-12 | pillow | 7.0.0 | **120** | 13.0.0 | 0 | Upgraded (no API change for Zinnia) |
| DEP-13 | mots-vides | 2015.5.11, abandoned | 0 | 2015.5.11 | 0 | Accepted: data-only package (stop-word lists), works on 3.13; watch |
| DEP-14 | django-mptt (+ django-js-asset) | 0.11.0 / 1.2.2 | 0 | 0.23.0 / 5.0.0 | 0 | Upgraded; private `ChoiceField._set_choices` use removed |
| DEP-15 | Travis CI | .travis.yml (py2.7/3.x) | – | GitHub Actions | – | New pipeline, weekly audit run |
| DEP-16 | markdown / textile | 3.2.1 / 4.0.1 | 2 / 0 | 3.11.4 / 4.0.5 | 0 | Upgraded (optional extras) |
| DEP-17 | sqlparse (via Django) | 0.3.1 | 14 | 0.6.1 | 0 | Upgraded transitively |
| DEP-18 | regex | 2020.2.20 | 0 | 2026.12.10 | 0 | Upgraded |
| DEP-19 | html5lib, six, webencodings | 1.0.1 / 1.14 / 0.5.1 | 0 | removed | – | No longer pulled in (textile 4.0.5 uses nh3) |
| DEP-20 | gunicorn, whitenoise | – | – | 27.0.1 / 6.12.0 | 0 | New: WSGI server and static files of the demo image |

**Totals:** 181 known vulnerabilities in 5 of 21 pinned runtime packages →
0 in 19 locked packages (pip-audit, 2026-12-17).

## Defects found during the work

| ID | Defect | Found by | Fixed in |
|---|---|---|---|
| DEF-01 | `{% load staticfiles %}` – every public page raised TemplateSyntaxError on the pinned Django 3.0.4 | public-page smoke tests | step 1 |
| DEF-02 | `/sitemap.xml` raised NoReverseMatch in the demo | public-page smoke tests | step 1 |
| DEF-03 | pagination template half-converted from `ifequal` (regression of step 1) | CI removed-API guard | 1.0.0 |
| SEC-01 | `pingback.ping` fetched any URI incl. `file://` | bandit B310 | 1.0.0 |
| SEC-02 | tag names could close the `<script>` of the admin tag widget | review of bandit B308 | 1.0.0 |
| SEC-03 | hard-coded `SECRET_KEY` in `demo/settings.py` | manual review | 1.0.0 |
| TB-01/02 | two tests with hard-coded "future" dates (2020-03-15, 2030-01-01) | baseline run | step 0 |
