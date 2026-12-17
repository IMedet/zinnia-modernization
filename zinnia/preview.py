"""Preview for Zinnia"""
import re

from bs4 import BeautifulSoup
from bs4 import Comment

from django.utils.functional import cached_property
from django.utils.html import strip_tags

from zinnia.settings import PREVIEW_MAX_WORDS
from zinnia.settings import PREVIEW_MORE_STRING
from zinnia.settings import PREVIEW_SPLITTERS


class HTMLPreview(object):
    """
    Build an HTML preview of an HTML content.
    """

    def __init__(self, content, lead='',
                 splitters=PREVIEW_SPLITTERS,
                 max_words=PREVIEW_MAX_WORDS,
                 more_string=PREVIEW_MORE_STRING):
        self._preview = None

        self.lead = lead
        self.content = content
        self.splitters = splitters
        self.max_words = max_words
        self.more_string = more_string

    @property
    def preview(self):
        """
        The preview is a cached property.
        """
        if self._preview is None:
            self._preview = self.build_preview()
        return self._preview

    @property
    def has_more(self):
        """
        Boolean telling if the preview has hidden content.
        """
        return bool(self.content and self.preview != self.content)

    def __str__(self):
        """
        Method used to render the preview in templates.
        """
        return str(self.preview)

    def build_preview(self):
        """
        Build the preview by:

        - Returning the lead attribut if not empty.
        - Checking if a split marker is present in the content
          Then split the content with the marker to build the preview.
        - Splitting the content to a fixed number of words.
        """
        if self.lead:
            return self.lead
        for splitter in self.splitters:
            if splitter in self.content:
                return self.split(splitter)
        return self.truncate()

    def truncate(self):
        """
        Truncate the HTML content after max_words words,
        append the more string to the last displayed word
        and drop everything after it.

        Django 5.0 rewrote Truncator.words(html=True): it now strips
        comments and puts the more string in the next element
        ('<p>Hello World</p><p> ...</p>'), so the preview is built
        with BeautifulSoup to keep the documented output.
        """
        soup = BeautifulSoup(self.content, 'html.parser')
        counted = 0
        cut = None
        for string in soup.find_all(string=True):
            if isinstance(string, Comment):
                continue
            words = len(string.split())
            if not words:
                continue
            if counted + words > self.max_words:
                keep = self.max_words - counted
                if keep:
                    cut = (string, keep)
                break
            counted += words
            cut = (string, words)
        else:
            return self.content

        if cut is None:
            return self.more_string.strip()
        string, keep = cut
        for element in list(string.next_elements):
            element.extract()
        last_word = list(re.finditer(r'\S+', string))[keep - 1]
        string.replace_with(string[:last_word.end()] + self.more_string)
        return str(soup)

    def split(self, splitter):
        """
        Split the HTML content with a marker
        without breaking closing markups.
        """
        soup = BeautifulSoup(self.content.split(splitter)[0],
                             'html.parser')
        last_string = soup.find_all(string=True)[-1]
        last_string.replace_with(last_string.string + self.more_string)
        return soup

    @cached_property
    def total_words(self):
        """
        Return the total of words contained
        in the content and in the lead.
        """
        return len(strip_tags('%s %s' % (self.lead, self.content)).split())

    @cached_property
    def displayed_words(self):
        """
        Return the number of words displayed in the preview.
        """
        return (len(strip_tags(self.preview).split()) -
                (len(self.more_string.split()) * int(not bool(self.lead))))

    @cached_property
    def remaining_words(self):
        """
        Return the number of words remaining after the preview.
        """
        return self.total_words - self.displayed_words

    @cached_property
    def displayed_percent(self):
        """
        Return the percentage of the content displayed in the preview.
        """
        return (self.displayed_words / self.total_words) * 100

    @cached_property
    def remaining_percent(self):
        """
        Return the percentage of the content remaining after the preview.
        """
        return (self.remaining_words / self.total_words) * 100
