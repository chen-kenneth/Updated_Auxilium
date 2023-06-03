"""
tests
ICS4U
Kenneth Chen
June 2023
Description: Sets up unit test case using Django's testing frameworks. Tests existence and availability of home page and about page.
"""

from django.test import TestCase
from django.urls import resolve, reverse
from django.contrib.auth import get_user_model

User = get_user_model() # Retrieve the User model that is currently active in project

class PageOpenTestCase(TestCase):
    """
    Test case class for web application pages
    Inherits:
        test.TestCase: built-in subclass from Django to perform testing
    """
    def test_home_page_exists(self):
        """Checks if home page is accessible"""
        url = reverse('home')
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200) # Response status code of 200 means the request was successful

    def test_about_page_exists(self):
        """Checks if about page is accessible"""
        url = reverse('about')
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200) # Response status code of 200 means the request was successful
