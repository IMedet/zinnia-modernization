#!/usr/bin/env python
"""Run the Zinnia test suite with Django's own test runner.

Replaces the nose/zc.buildout runner (nose does not run on Python 3.10+).

Usage:  python runtests.py [test labels...] [--database sqlite|postgres|mysql]
"""
import os
import sys


def main():
    args = sys.argv[1:]
    database = 'sqlite'
    if '--database' in args:
        index = args.index('--database')
        database = args[index + 1]
        del args[index:index + 2]
    os.environ.setdefault(
        'DJANGO_SETTINGS_MODULE',
        'zinnia.tests.implementations.%s' % database)

    import django
    from django.conf import settings
    from django.test.utils import get_runner

    django.setup()
    runner = get_runner(settings)(pattern='test_*.py', verbosity=1)
    failures = runner.run_tests(args or ['zinnia'])
    sys.exit(bool(failures))


if __name__ == '__main__':
    main()
