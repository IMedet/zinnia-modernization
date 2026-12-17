# Vendored forks of abandoned dependencies

Two runtime dependencies of Zinnia have had no release for years and do not
import on current Django or Python. Until they are replaced (roadmap: v2.0),
this repository ships minimal, documented forks. Each fork carries a PEP 440
local version label (`+zinnia.N`) so `pip list` shows it is not the PyPI build.

| Package | Upstream release | Licence | Why it breaks | Patch |
|---|---|---|---|---|
| django-tagging 0.5.0 → `0.5.0+zinnia.1` | 2020-03-06, sha256 `28d68fa4…ef4e8d` | BSD (LICENSE.txt kept) | `smart_text` removed in Django 4.0; empty WHERE raises `FullResultSet` since Django 4.2 | `smart_text` → `smart_str`; treat `FullResultSet` as "no extra criteria"; drop `default_app_config`; `default_auto_field = AutoField`; test URLconf uses `re_path` |
| django-xmlrpc 0.1.8 → `0.1.8+zinnia.1` | 2017-10-14, sha256 `6e47d760…b2f2020` | New BSD (header in each module) | `collections.Callable` removed in Python 3.10; `inspect.getargspec` removed in Python 3.11 | import from `collections.abc`; `getargspec` → `getfullargspec`; drop `default_app_config` |

The unmodified sources were committed first, so `git log -p vendor/` shows the
exact patch. No model, field or table changes: the database schema is identical.

Install: `pip install ./vendor/django-tagging ./vendor/django-xmlrpc` (done by
`requirements/prod.txt`). Exit plan: replace django-tagging by django-taggit
with a data migration, and django-xmlrpc by a small view on the standard
library's `xmlrpc.server.SimpleXMLRPCDispatcher` (see the technical report).
