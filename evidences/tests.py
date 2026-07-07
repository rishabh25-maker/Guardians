from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from .models import Evidence
import datetime
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from unittest.mock import patch, MagicMock

User = get_user_model()

class EvidenceTests(APITestCase):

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

    @patch('django.db.models.fields.files.FieldFile.url', 'http://example.com/test.mp4')
    def test_upload_evidence(self):
        video = SimpleUploadedFile("video.mp4", b"file_content", content_type="video/mp4")
        audio = SimpleUploadedFile("audio.mp3", b"file_content", content_type="audio/mpeg")
        data = {
            "location": "Test Location",
            "source": "Source",
            "destination": "Dest",
            "planned_route": '{"route": "test"}',
            "isolated_zone_flag": True,
            "authority_contacted": False,
            "crime_type": "Harassment",
            "action_taken": False,
            "action": "None",
            "action_taken_by": "None",
            "action_taken_timestamp": timezone.now().isoformat(),
            "video": video,
            "audio": audio
        }

        response = self.client.post('/evidences/', data, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Evidence.objects.count(), 1)

    @patch('django.db.models.fields.files.FieldFile.url', 'http://example.com/test.mp4')
    def test_get_evidence_list(self):
        Evidence.objects.create(
            user=self.user,
            location="Test Location",
            source="Source",
            destination="Dest",
            planned_route={"route": "test"},
            isolated_zone_flag=True,
            authority_contacted=False,
            crime_type="Harassment",
            action_taken=False,
            action="None",
            action_taken_by="None",
            action_taken_timestamp=timezone.now()
        )

        response = self.client.get('/evidences/get_evidence/', {'location': 'Test Location'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
