"""
sitemaps
ICS4U
Kenneth Chen
June 2023
Description: Organizies and presents URLS of websites to search engines
"""

from django.contrib import sitemaps
from django.urls import reverse

class StaticViewSitemap(sitemaps.Sitemap):
    """
    Sitemap class for static views.
    Inherits:
        sitemaps.Sitemap: Django's sitemaps framework class
    Attr:
        changefreq (str, optional): The change frequency for all URLs in the sitemap, default set to 'monthly'
    """
    changefreq = 'monthly'
    def items(self):
        """
        Returns the list of static view names to be included in the sitemap.
        Returns:
            list: A list of view names as strings.
        """
        return ['home', 'about']

    def location(self, item):
        """
        Returns the URL for a given view name.
        Args:
            item (str): The view name as a string.
        Returns:
            str: The URL for the corresponding view.
        """
        return reverse(item)

