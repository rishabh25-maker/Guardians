from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from .models import UserWarrior, Notification
import datetime

User = get_user_model()

class NetworkTests(APITestCase):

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

        self.warrior = User.objects.create_user(
            email="warrior@example.com",
            username="warrioruser",
            firstname="Warrior",
            lastname="User",
            password="password123",
            aadhar_number=223456789012,
            phone_number=8876543210,
            gender="Male",
            DOB=datetime.date(1990, 1, 1),
            image=None,
            role="User"
        )
        self.warrior.is_active = True
        self.warrior.save()

        self.client.force_authenticate(user=self.user)

    def test_send_warrior_request(self):
        data = {'phone': '8876543210'}
        response = self.client.post('/network/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(UserWarrior.objects.filter(user=self.user, warrior=self.warrior).exists())

    def test_accept_warrior_request(self):
        uw = UserWarrior.objects.create(user=self.warrior, warrior=self.user)
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/network/accept/{uw.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        uw.refresh_from_db()
        self.assertTrue(uw.accept)

    def test_send_notification(self):
        data = {
            'latitude': '12.34',
            'longitude': '56.78'
        }
        response = self.client.post(f'/network/notification/{self.warrior.id}/', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(Notification.objects.filter(user=self.user, user_notify=self.warrior).exists())
