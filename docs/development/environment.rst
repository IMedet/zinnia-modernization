=======================
Development environment
=======================

.. highlightlang:: console

Zinnia used ``zc.buildout`` and ``nose`` until 0.20. Both are unmaintained
(nose does not run on Python 3.10+), so the development environment is now a
plain virtual environment built from locked requirement files.

.. _development-environment:

Creating the environment
========================

Python 3.12 or 3.13 is required. With `uv`_ (or ``python -m venv`` + ``pip``)::

  $ git clone <repository url> zinnia && cd zinnia
  $ uv venv -p 3.12 .venv && source .venv/bin/activate
  $ uv pip install -r requirements/dev.txt -e .

``requirements/prod.txt`` pins every runtime package and installs the patched
forks of ``django-tagging`` and ``django-xmlrpc`` from ``vendor/``;
``requirements/dev.txt`` adds the test and quality tools.

Common tasks
============

::

  $ make test        # python runtests.py --strict-warnings
  $ make coverage    # tests under coverage, fails below 95 %
  $ make kwalitee    # flake8 + bandit + pip-audit
  $ make lock        # regenerate requirements/*.txt from requirements/*.in
  $ make demo        # migrate and run the demo project on :8000

Upgrading a dependency
======================

1. Change the constraint in ``requirements/prod.in`` (or ``pyproject.toml``
   for the supported range), then run ``make lock``.
2. Run ``make test`` and ``tools/check_migrations.sh`` with the old and the new
   environment if Django changes.
3. Open a pull request; CI runs the full matrix and the security audit.

.. _`uv`: https://docs.astral.sh/uv/
