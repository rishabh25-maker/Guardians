from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
import datetime

User = get_user_model()

class LocationStreamTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            username="testuser",
            firstname="Test",
            lastname="User",
            password="password123",
            aadhar_number=123456789012,
            phone_number=9876543210,
            gender="Female",
            DOB=datetime.date(1990, 1, 1),
            image=None,
            role="User"
        )
        self.user.is_active = True
        self.user.save()
        self.client.force_authenticate(user=self.user)

    def test_update_location(self):
        data = {
            'latitude': '12.3456',
            'longitude': '78.9012'
        }
        response = self.client.post('/location_stream/update_location/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.latitude, '12.3456')
        self.assertEqual(self.user.longitude, '78.9012')
