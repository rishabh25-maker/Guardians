from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from .models import Blog
import datetime

User = get_user_model()

class BlogsTests(APITestCase):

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

        self.blog = Blog.objects.create(
            title="Test Blog",
            content="Test Content",
            author="Test Author"
        )

    def test_get_blogs(self):
        response = self.client.get(reverse('Blogs', kwargs={'pk': 'All'}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_create_blog(self):
        data = {
            "title": "New Blog",
            "content": "New Content",
            "author": "New Author"
        }
        response = self.client.post(reverse('Blogs', kwargs={'pk': 'create'}), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Blog.objects.count(), 2)

    def test_update_blog(self):
        data = {"content": "Updated Content"}
        response = self.client.patch(reverse('Blogs', kwargs={'pk': self.blog.id}), data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.blog.refresh_from_db()
        self.assertEqual(self.blog.content, "Updated Content")

    def test_delete_blog(self):
        response = self.client.delete(reverse('Blogs', kwargs={'pk': self.blog.id}))
        self.assertEqual(response.status_code, status.HTTP_202_ACCEPTED)
        self.assertEqual(Blog.objects.count(), 0)
