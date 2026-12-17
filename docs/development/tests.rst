====================
Testing and Coverage
====================

  *"An application without tests, is a dead-born application."*
    Someone very serious

.. module:: zinnia.tests

.. highlightlang:: console

Writing tests is important, maybe more important than coding.

And this for a lot of reasons, but I'm not here to convince you about
the benefits of software testing, some prophets will do it better than me.

* http://en.wikipedia.org/wiki/Software_testing
* https://docs.djangoproject.com/en/dev/topics/testing/

Of course Zinnia is tested using the `unittest`_  approach.
All the tests belong in the directory :file:`zinnia/tests/`.

.. _lauching-test-suite:

Launching the test suite
========================

The suite runs with Django's own test runner (``nose`` was removed because
it does not run on Python 3.10+)::

  $ python runtests.py                    # whole suite on SQLite
  $ python runtests.py zinnia.tests.test_entry
  $ python runtests.py --strict-warnings  # what CI runs

``--strict-warnings`` turns every deprecation warning raised by Zinnia's own
code into an error, so an API scheduled for removal in the next Django
release is caught before the upgrade.

``zinnia/tests/test_public_pages.py`` renders every public page with the
shipped templates; it catches template and URL errors that the unit tests,
which use dummy templates, cannot see.

.. _coverage:

Coverage
========

Despite my best efforts, some functionnalities are not yet tested, that's why
I need your help !

As I write these lines the **308** tests in Zinnia cover **98%** of the code
bundled in Zinnia; CI fails below 95%. A real effort has been made to obtain this percentage,
for ensuring the quality of the code.

I know that a coverage percent does not represent the quality of the tests,
but maintaining or increasing this percentage ensures the quality of
Zinnia and his future evolutions.

I hope that you will write some tests and find some bugs. :)

.. _`unittest`: http://docs.python.org/library/unittest.html
