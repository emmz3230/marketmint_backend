from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from orders.models import Order
from vendors.models import Vendor


class InitializePaymentTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            email='customer@example.com',
            username='customer',
            password='Strong-password-123',
        )
        vendor = Vendor.objects.create(
            user=get_user_model().objects.create_user(
                email='vendor@example.com',
                username='vendor',
                password='Strong-password-123',
            ),
            store_name='Test Vendor',
        )
        self.order = Order.objects.create(
            customer=self.user,
            vendor=vendor,
            total_price='1250.50',
        )
        self.client.force_authenticate(self.user)

    @patch('payments.views.PAYSTACK_SECRET_KEY', '')
    def test_missing_paystack_secret_returns_service_unavailable(self):
        response = self.client.post(
            '/api/payments/initialize/',
            {'order_ids': [self.order.id]},
            format='json',
        )

        self.assertEqual(response.status_code, 503)
        self.assertIn('PAYSTACK_SECRET_KEY', str(response.data))

    @patch('payments.views.PAYSTACK_SECRET_KEY', 'sk_test_example')
    def test_invalid_order_id_returns_bad_request(self):
        response = self.client.post(
            '/api/payments/initialize/',
            {'order_ids': [999999]},
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('invalid_order_ids', response.data)

    @patch('payments.views.PAYSTACK_SECRET_KEY', 'sk_test_example')
    @patch('payments.views.requests.post')
    def test_initializes_payment_and_links_orders(self, mock_post):
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {
            'status': True,
            'data': {
                'reference': 'test-reference',
                'authorization_url': 'https://checkout.paystack.com/test-reference',
            },
        }

        response = self.client.post(
            '/api/payments/initialize/',
            {'order_ids': [self.order.id]},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['reference'], 'test-reference')
        payload = mock_post.call_args.kwargs['json']
        self.assertEqual(payload['email'], 'customer@example.com')
        self.assertEqual(payload['amount'], 125050)
