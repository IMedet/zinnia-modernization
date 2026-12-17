"""Smoke tests of the public site rendered with Zinnia's real templates.

The upstream suite reaches 98 % statement coverage but renders views with
test-only templates, so it never noticed that the shipped templates and the
demo URLconf stopped working on the pinned Django version. These tests load
the demo URLconf and the ``helloworld`` fixture and request every public
page type through the real templates.

Known defects of the baseline are recorded as strict expected failures;
the commit that fixes a defect removes its marker.
"""
from unittest import expectedFailure

from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.core.management import call_command
from django.test import TestCase
from django.test import override_settings

from zinnia.signals import disconnect_discussion_signals
from zinnia.signals import disconnect_entry_signals

PUBLIC_TEMPLATES = [{
    'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages',
        'zinnia.context_processors.version']}}]


@override_settings(ROOT_URLCONF='demo.urls', TEMPLATES=PUBLIC_TEMPLATES)
class PublicPagesTestCase(TestCase):
    """Every public page type answers 200 with the shipped templates."""

    @classmethod
    def setUpTestData(cls):
        disconnect_entry_signals()
        disconnect_discussion_signals()
        # helloworld.json references the author with pk=1 but does not
        # contain it: the README asks to create a superuser first.
        get_user_model().objects.create_superuser(
            'admin', 'admin@example.com', 'password')
        call_command('loaddata', 'helloworld', verbosity=0)

    @classmethod
    def tearDownClass(cls):
        super(PublicPagesTestCase, cls).tearDownClass()
        # The fixture renames Site 1; the database change is rolled back but
        # Django's in-memory site cache is not, which leaks into other tests.
        Site.objects.clear_cache()

    def assertPage(self, url, text):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, url)
        self.assertContains(response, text)

    @expectedFailure  # DEF-01: {% load staticfiles %} removed in Django 3.0
    def test_entry_archive(self):
        self.assertPage('/blog/', 'Hello World !')

    @expectedFailure  # DEF-01: {% load staticfiles %} removed in Django 3.0
    def test_entry_detail(self):
        self.assertPage('/blog/2012/01/01/hello-world/', 'Hello World !')

    @expectedFailure  # DEF-01: {% load staticfiles %} removed in Django 3.0
    def test_category_and_tag_pages(self):
        self.assertPage('/blog/categories/', 'Uncategorized')
        self.assertPage('/blog/tags/', 'welcome')

    @expectedFailure  # DEF-01: {% load staticfiles %} removed in Django 3.0
    def test_author_page(self):
        self.assertPage('/blog/authors/admin/', 'Hello World !')

    @expectedFailure  # DEF-01: {% load staticfiles %} removed in Django 3.0
    def test_search(self):
        self.assertPage('/blog/search/?pattern=hello', 'Hello World !')

    def test_feeds(self):
        self.assertPage('/blog/feeds/', 'Hello World !')

    @expectedFailure  # DEF-02: sitemap index reverses a removed dotted view path
    def test_sitemap(self):
        self.assertPage('/sitemap.xml', 'sitemap-blog.xml')

    def test_sitemap_section(self):
        self.assertPage('/sitemap-blog.xml', 'hello-world')
