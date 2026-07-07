from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from .models import DummyAadharInfo, Address, EmergencyContact
import datetime

User = get_user_model()

class AccountsTests(APITestCase):

    def setUp(self):
        self.aadhar_num = 123456789012
        self.phone_num = 9876543210
        self.dummy_aadhar = DummyAadharInfo.objects.create(
            uid=self.aadhar_num,
            first_name="Test",
            last_name="User",
            dob=datetime.date(1990, 1, 1),
            gender="Female",
            phone=self.phone_num,
            email="test@example.com",
            house_number="123",
            locality="Locality",
            landmark="Landmark",
            street="Street",
            district="District",
            state="State",
            pincode=123456
        )

    def test_signup_success(self):
        data = {'aadhar_number': str(self.aadhar_num)}
        response = self.client.post(reverse('Signup'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['detail'], 'OTP sent')
        self.assertTrue(User.objects.filter(aadhar_number=self.aadhar_num).exists())

    def test_signup_invalid_aadhar(self):
        data = {'aadhar_number': '000000000000'}
        response = self.client.post(reverse('Signup'), data)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_verify_phone_success(self):
        # First signup to create user
        self.client.post(reverse('Signup'), {'aadhar_number': str(self.aadhar_num)})

        data = {
            'aadhar_number': str(self.aadhar_num),
            'code': '123456' # Mocked code in verifyPhone.py
        }
        response = self.client.post(reverse('PhoneVerify'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.json())

        user = User.objects.get(aadhar_number=self.aadhar_num)
        self.assertTrue(user.is_active)

    def test_login_success(self):
        # Create an active user
        user = User.objects.create_user(
            email="test@example.com",
            username="testuser",
            firstname="Test",
            lastname="User",
            password="password123",
            aadhar_number=self.aadhar_num,
            phone_number=self.phone_num,
            gender="Female",
            DOB=datetime.date(1990, 1, 1),
            image=None,
            role="User"
        )
        user.is_active = True
        user.save()

        data = {
            'phone': self.phone_num,
            'password': 'password123'
        }
        response = self.client.post(reverse('Login'), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.json())

    def test_user_profile_authenticated(self):
        user = User.objects.create_user(
            email="test@example.com",
            username="testuser",
            firstname="Test",
            lastname="User",
            password="password123",
            aadhar_number=self.aadhar_num,
            phone_number=self.phone_num,
            gender="Female",
            DOB=datetime.date(1990, 1, 1),
            image=None,
            role="User"
        )
        user.is_active = True
        user.save()

        self.client.force_authenticate(user=user)
        response = self.client.get(reverse('User Profile'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['username'], 'testuser')
