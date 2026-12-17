===================================
Django Blog Zinnia |latest-version|
===================================

Modernized fork (2026)
======================

This repository is a maintenance fork of Zinnia 0.20 (last upstream commit
2020-03-09), modernized as a course project (SFT7303, topic 14: dependency
modernization and upgrade management):

* Django 3.0 → **5.2 LTS** in three LTS steps, Python 3.8 → **3.12 / 3.13**
* 181 known vulnerabilities in the 2020 pins → **0** (pip-audit)
* nose, zc.buildout and Travis CI replaced by Django's test runner,
  ``pyproject.toml`` + locked ``requirements/*.txt`` and GitHub Actions
* abandoned ``django-tagging`` and ``django-xmlrpc`` kept as patched forks
  in ``vendor/`` (`ADR 0001 <docs/adr/0001-vendor-abandoned-dependencies.md>`_)
* demo configured from the environment, Docker image, HTTP smoke test

Quick start::

  $ uv venv -p 3.12 .venv && source .venv/bin/activate
  $ uv pip install -r requirements/dev.txt -e .
  $ make test                       # 311 tests, --strict-warnings
  $ docker build -t zinnia . && docker run -p 8000:8000 \
      -e DJANGO_SECRET_KEY=$(openssl rand -base64 48) -e ZINNIA_LOAD_DEMO=1 zinnia

See `dependency register <docs/modernization/dependency-register.md>`_,
`upgrade and rollback runbook <docs/modernization/upgrade-and-rollback.md>`_
and ``CHANGELOG``.


Simple yet powerful and really extendable application for managing a blog
within your Django Web site.

Zinnia has been made for publishing Weblog entries and designed to do it well.

Basically any feature that can be provided by another reusable app has been
left out.
Why should we re-implement something that is already done and reviewed by
others and tested?

|paypal|

Features
========

More than a long speech, here the list of the main features:

* Comments
* `Sitemaps`_
* Archives views
* Related entries
* Private entries
* RSS or Atom Feeds
* Tags and categories views
* `Advanced search engine`_
* Prepublication and expiration
* `Custom templates for various contents`_
* Editing in `Markdown`_, `Textile`_ or `reStructuredText`_
* Widgets (Popular entries, Similar entries, ...)
* Spam protection with `Akismet`_, `TypePad`_ or `Mollom`_
* Admin dashboard
* `MetaWeblog API`_
* Ping Directories
* Ping External links
* `Bit.ly`_ support
* `Twitter`_ support
* `Gravatar`_ support
* `Django-CMS`_ plugins
* Collaborative work
* Tags autocompletion
* `Entry model extendable`_
* Pingback/Trackback support
* `Blogger conversion utility`_
* `WordPress conversion utility`_
* `WYMeditor`_, `TinyMCE`_ , `CKEditor`_ and `MarkItUp`_ support
* Efficient database queries
* Ready to use and extendable templates
* `Compass`_ and `Sass3`_ integration
* `Windows Live Writer`_ compatibility

Examples
========

Take a look at the online demo at: http://demo.django-blog-zinnia.com/
or you can visit these websites who use Zinnia.

* `Fantomas' side`_
* `Vidzor Studio LLC`_
* `Bookshadow`_
* `Future Proof Games`_
* `Programeria`_
* `Tihomir Blajev Blog`_
* `Branchspot`_

If you are a proud user of Zinnia, send me the URL of your website and I
will add it to the list.

Online resources
================

More information and help available at these URLs:

* `Code repository`_
* `Documentation`_
* Discussions and help at `Google Group`_
* For reporting a bug use `GitHub Issues`_

.. |latest-version| image:: https://img.shields.io/pypi/v/django-blog-zinnia.svg
   :alt: Latest version on Pypi
   :target: https://pypi.python.org/pypi/django-blog-zinnia/
.. |paypal| image:: https://www.paypalobjects.com/en_US/i/btn/btn_donate_SM.gif
   :alt:  Make a free donation with Paypal to encourage the development
   :target: https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=68T48HR8KK9KG
.. _`Sitemaps`: http://docs.django-blog-zinnia.com/en/latest/getting-started/configuration.html#module-zinnia.sitemaps
.. _`Advanced search engine`: http://docs.django-blog-zinnia.com/en/latest/topics/search_engines.html
.. _`Custom templates for various contents`: http://docs.django-blog-zinnia.com/en/latest/getting-started/configuration.html#templates-for-entries
.. _`Markdown`: http://daringfireball.net/projects/markdown/
.. _`Textile`: http://redcloth.org/hobix.com/textile/
.. _`reStructuredText`: http://docutils.sourceforge.net/rst.html
.. _`Akismet`: https://github.com/Fantomas42/zinnia-spam-checker-akismet
.. _`TypePad`: https://github.com/Fantomas42/zinnia-spam-checker-akismet#using-typepad-antispam
.. _`Mollom`: https://github.com/Fantomas42/zinnia-spam-checker-mollom
.. _`MetaWeblog API`: http://www.xmlrpc.com/metaWeblogApi
.. _`Bit.ly`: https://github.com/Fantomas42/zinnia-url-shortener-bitly
.. _`Twitter`:  https://github.com/Fantomas42/zinnia-twitter
.. _`Gravatar`: http://gravatar.com/
.. _`Django-CMS`: http://docs.django-blog-zinnia.com/en/latest/getting-started/configuration.html#django-cms
.. _`Entry model extendable`: http://django-blog-zinnia.rtfd.org/extending-entry
.. _`WYMeditor`: https://github.com/django-blog-zinnia/zinnia-wysiwyg-wymeditor
.. _`TinyMCE`: https://github.com/django-blog-zinnia/zinnia-wysiwyg-tinymce
.. _`CKEditor`: https://github.com/django-blog-zinnia/zinnia-wysiwyg-ckeditor
.. _`MarkItUp`: https://github.com/django-blog-zinnia/zinnia-wysiwyg-markitup
.. _`Blogger conversion utility`: https://github.com/django-blog-zinnia/blogger2zinnia
.. _`WordPress conversion utility`: https://github.com/django-blog-zinnia/wordpress2zinnia
.. _`Compass`: http://compass-style.org/
.. _`Sass3`: http://sass-lang.com/
.. _`Windows Live Writer`: http://explore.live.com/windows-live-writer
.. _`Fantomas' side`: http://fantomas.site/blog/
.. _`Vidzor Studio LLC`: http://vidzor.com/blog/
.. _`Bookshadow`: http://bookshadow.com/weblog/
.. _`Future Proof Games`: http://futureproofgames.com/blog/
.. _`Programeria`: https://programeria.pl/
.. _`Tihomir Blajev Blog`: http://www.tihoblajev.com/weblog/
.. _`Branchspot`: https://www.branchspot.com/blog/
.. _`Code repository`: https://github.com/Fantomas42/django-blog-zinnia
.. _`Documentation`: http://docs.django-blog-zinnia.com/
.. _`Google Group`: http://groups.google.com/group/django-blog-zinnia/
.. _`GitHub Issues`: https://github.com/Fantomas42/django-blog-zinnia/issues/
