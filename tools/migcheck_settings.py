"""Settings for tools/check_migrations.sh: test settings + a file database."""
import os

from zinnia.tests.implementations.settings import *  # noqa: F401,F403

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3',
                         'NAME': os.environ['MIGDB']}}
