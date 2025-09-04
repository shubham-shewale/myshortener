import json
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.messages.middleware import MessageMiddleware
from unittest.mock import patch, MagicMock
import responses


class UITestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.api_base = 'http://test-api.com/v1'

    def _add_session_to_request(self, request):
        """Add session to request for testing"""
        middleware = SessionMiddleware()
        middleware.process_request(request)
        request.session.save()
        return request

    @responses.activate
    def test_dashboard_authenticated(self):
        """Test dashboard view with authenticated user"""
        # Mock API response
        responses.add(
            responses.GET,
            f'{self.api_base}/links?owner=self',
            json=[
                {
                    'code': 'abc123',
                    'short_url': 'http://short.ly/abc123',
                    'long_url': 'https://example.com',
                    'clicks': 42,
                    'expires_at': None
                }
            ],
            status=200
        )

        # Create request with session
        request = self.client.get(reverse('dashboard'))
        request = self._add_session_to_request(request)
        request.session['access_token'] = 'test-token'

        # Mock the API call
        with patch('ui.api.APIClient') as mock_api:
            mock_api.return_value.get_links.return_value = MagicMock(
                status_code=200,
                json=lambda: [{'code': 'abc123', 'short_url': 'http://short.ly/abc123', 'long_url': 'https://example.com', 'clicks': 42}]
            )

            response = self.client.get(reverse('dashboard'))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'abc123')

    def test_dashboard_unauthenticated(self):
        """Test dashboard redirects to login when not authenticated"""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, reverse('login'))

    @responses.activate
    def test_create_link(self):
        """Test creating a new link"""
        responses.add(
            responses.POST,
            f'{self.api_base}/links',
            json={
                'code': 'new123',
                'short_url': 'http://short.ly/new123',
                'long_url': 'https://new-example.com'
            },
            status=201
        )

        request = self.client.post(reverse('create_link'), {
            'long_url': 'https://new-example.com',
            'alias': 'new123'
        })
        request = self._add_session_to_request(request)
        request.session['access_token'] = 'test-token'

        with patch('ui.api.APIClient') as mock_api:
            mock_api.return_value.create_link.return_value = MagicMock(
                status_code=201,
                json=lambda: {'short_url': 'http://short.ly/new123'}
            )

            response = self.client.post(reverse('create_link'), {
                'long_url': 'https://new-example.com'
            })
            self.assertEqual(response.status_code, 302)  # Redirect to dashboard

    def test_login_view(self):
        """Test login view renders correctly"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Login')

    @patch('ui.views.requests.post')
    def test_oauth_callback(self, mock_post):
        """Test OAuth callback"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'access_token': 'new-access-token',
            'refresh_token': 'new-refresh-token',
            'expires_in': 3600
        }
        mock_post.return_value = mock_response

        request = self.client.post(reverse('oauth_callback'), {'code': 'test-code'})
        request = self._add_session_to_request(request)
        request.session['code_verifier'] = 'test-verifier'

        response = self.client.post(reverse('oauth_callback'), {'code': 'test-code'})
        self.assertEqual(response.status_code, 302)  # Redirect to dashboard


class APIClientTestCase(TestCase):
    def setUp(self):
        from ui.api import APIClient
        self.api_client = APIClient()

    @responses.activate
    def test_get_links(self):
        """Test API client get_links method"""
        responses.add(
            responses.GET,
            f'{self.api_base}/links?owner=self',
            json=[],
            status=200
        )

        response = self.api_client.get_links()
        self.assertEqual(response.status_code, 200)

    @responses.activate
    def test_create_link(self):
        """Test API client create_link method"""
        responses.add(
            responses.POST,
            f'{self.api_base}/links',
            json={'code': 'test'},
            status=201
        )

        response = self.api_client.create_link({'long_url': 'https://test.com'})
        self.assertEqual(response.status_code, 201)


class FormTestCase(TestCase):
    def test_link_form_valid(self):
        """Test LinkForm with valid data"""
        from ui.forms import LinkForm
        form_data = {
            'long_url': 'https://example.com',
            'alias': 'test123'
        }
        form = LinkForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_link_form_invalid_url(self):
        """Test LinkForm with invalid URL"""
        from ui.forms import LinkForm
        form_data = {
            'long_url': 'not-a-url'
        }
        form = LinkForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('long_url', form.errors)