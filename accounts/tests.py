from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


User = get_user_model()


class AdminLoginTests(APITestCase):
    def test_created_superuser_can_log_in_as_admin(self):
        email = 'admin@example.com'
        password = 'SecureTestPassword123!'
        User.objects.create_superuser(
            email=email,
            username='admin',
            password=password,
        )

        response = self.client.post(
            '/api/auth/login/',
            {'email': email, 'password': password},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['user']['role'], 'admin')
        self.assertIn('access', response.data)
