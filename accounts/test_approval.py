
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import User


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ApprovalTests(TestCase):
    def make_user(self, status):
        return User.objects.create_user(
            username='tester', password='Sajilo-test-2026',
            phone='9800000001', role='employer', approval_status=status,
        )

    def test_registration_is_pending(self):
        buffer = BytesIO()
        Image.new('RGB', (10, 10)).save(buffer, format='PNG')
        photo = SimpleUploadedFile('nid.png', buffer.getvalue(), 'image/png')
        self.client.post(reverse('register'), {
            'username': 'newuser', 'email': 'new@example.com',
            'phone': '9800000002', 'role': 'worker',
            'nid_number': '1111111111', 'nid_photo': photo,
            'password1': 'Sajilo-test-2026', 'password2': 'Sajilo-test-2026',
        })
        user = User.objects.get(username='newuser')
        self.assertEqual(user.approval_status, 'pending')

    def test_pending_user_is_blocked(self):
        self.client.force_login(self.make_user('pending'))
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, reverse('waiting'))

    def test_approved_user_reaches_dashboard(self):
        self.client.force_login(self.make_user('approved'))
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
