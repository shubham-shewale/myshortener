import time
from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse
from ..api import APIClient


class TokenRefreshMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if 'access_token' in request.session:
            expires_at = request.session.get('token_expires', 0)
            if time.time() > expires_at - 120:  # Refresh if expires in less than 2 minutes
                api_client = APIClient(request)
                if not api_client.refresh_token():
                    # Refresh failed, clear session
                    request.session.flush()
                    return redirect(reverse('login'))

        response = self.get_response(request)
        return response