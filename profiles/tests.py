"""
profiles/tests
ICS4U
Kenneth Chen
June 2023
Contains test cases for checking existence of home and about pages, and creation of user profiles.
"""

from django.test import TestCase
from django.urls import resolve, reverse
from django.contrib.auth import get_user_model

User = get_user_model()

class PageOpenTestCase(TestCase):
    """
    Class with test cases that check if home and about pages exist
    """
    def test_home_page_exists(self):
        """Method that tests existence of home page"""
        url = reverse('home')
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200) # 200 status means success

    def test_about_page_exists(self):
        """Method that tests existance of about page"""
        url = reverse('about')
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200) # 200 status means success


class ProfileTestCase(TestCase):
    """Class with test cases that check the creat of user profiles"""
    def test_profiles_created(self):
        """Method that creates a dummy/sample user to check if a profile can be associated with it"""
        u = User.objects.create_user(email='dummy@example.com')
        self.assertIsNotNone(u.profile)
