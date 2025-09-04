import requests
from django.conf import settings
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.urls import reverse
import json
import time
from datetime import datetime, timedelta


class APIClient:
    def __init__(self, request=None):
        self.request = request
        self.base_url = settings.API_BASE_URL.rstrip('/')
        self.session = requests.Session()

    def _get_auth_headers(self):
        if not self.request or 'access_token' not in self.request.session:
            return {}
        return {'Authorization': f"Bearer {self.request.session['access_token']}"}

    def _handle_response(self, response):
        if response.status_code == 401:
            # Token expired, redirect to login
            if self.request:
                messages.error(self.request, 'Session expired. Please login again.')
                return HttpResponseRedirect(reverse('login'))
        return response

    def get_links(self):
        url = f"{self.base_url}/links?owner=self"
        headers = self._get_auth_headers()
        response = self.session.get(url, headers=headers)
        self._handle_response(response)
        return response

    def create_link(self, data):
        url = f"{self.base_url}/links"
        headers = self._get_auth_headers()
        headers['Content-Type'] = 'application/json'
        response = self.session.post(url, json=data, headers=headers)
        self._handle_response(response)
        return response

    def update_link(self, code, data):
        url = f"{self.base_url}/links/{code}"
        headers = self._get_auth_headers()
        headers['Content-Type'] = 'application/json'
        response = self.session.patch(url, json=data, headers=headers)
        self._handle_response(response)
        return response

    def delete_link(self, code):
        url = f"{self.base_url}/links/{code}"
        headers = self._get_auth_headers()
        response = self.session.delete(url, headers=headers)
        self._handle_response(response)
        return response

    def get_link_stats(self, code):
        url = f"{self.base_url}/links/{code}/stats"
        headers = self._get_auth_headers()
        response = self.session.get(url, headers=headers)
        self._handle_response(response)
        return response

    def verify_password(self, code, password):
        url = f"{self.base_url}/links/{code}/verify"
        data = {'password': password}
        headers = {'Content-Type': 'application/json'}
        response = self.session.post(url, json=data, headers=headers)
        return response

    def refresh_token(self):
        if not self.request or 'refresh_token' not in self.request.session:
            return False

        token_url = settings.TOKEN_URL
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.request.session['refresh_token'],
            'client_id': settings.CLIENT_ID,
            'client_secret': settings.CLIENT_SECRET,
        }
        response = requests.post(token_url, data=data)
        if response.status_code == 200:
            token_data = response.json()
            self.request.session['access_token'] = token_data['access_token']
            self.request.session['refresh_token'] = token_data.get('refresh_token', self.request.session['refresh_token'])
            self.request.session['token_expires'] = time.time() + token_data.get('expires_in', 3600)
            return True
        return False