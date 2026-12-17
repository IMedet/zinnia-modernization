#!/usr/bin/env python
"""Run the Zinnia test suite with Django's own test runner.

Replaces the nose/zc.buildout runner (nose does not run on Python 3.10+).

Usage:  python runtests.py [test labels...] [--database sqlite|postgres|mysql]
                          [--strict-warnings]

--strict-warnings turns every DeprecationWarning / PendingDeprecationWarning
raised *from Zinnia's own modules* into an error, so CI fails as soon as the
code uses an API scheduled for removal (warnings raised from third-party
packages are still only reported).
"""
import os
import sys
import warnings


def main():
    args = sys.argv[1:]
    database = 'sqlite'
    if '--database' in args:
        index = args.index('--database')
        database = args[index + 1]
        del args[index:index + 2]
    if '--strict-warnings' in args:
        args.remove('--strict-warnings')
        for category in (DeprecationWarning, PendingDeprecationWarning):
            warnings.filterwarnings('error', category=category,
                                    module=r'zinnia(\.|$)')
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
