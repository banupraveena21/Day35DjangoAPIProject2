from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.contrib.auth.models import User
from .models import Book
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.throttling import UserRateThrottle

class BookVersioningThrottleTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass')
        self.token = Token.objects.create(user=self.user)  # <-- Add this line
        self.client = APIClient()
        self.client.login(username='testuser', password='pass')
        self.book = Book.objects.create(title="Test Book", author="Author", published_date="2020-01-01")

    def test_url_path_versioning(self):
        response = self.client.get('/api/v1/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        UserRateThrottle().cache.clear()

    def test_query_param_versioning(self):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION='Token ' + self.user.auth_token.key)
        response = client.get('/api/books/?version=1')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        UserRateThrottle().cache.clear()

    def test_header_versioning(self):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION='Token ' + self.user.auth_token.key)
        response = client.get('/api/books/', HTTP_X_API_VERSION='1')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        UserRateThrottle().cache.clear()

    def test_throttling_limit_exceeded(self):
        for i in range(5):
            self.client.get('/api/v1/books/')
        response = self.client.get('/api/v1/books/')
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        UserRateThrottle().cache.clear()