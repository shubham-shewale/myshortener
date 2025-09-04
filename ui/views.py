import secrets
import hashlib
import base64
import requests
import time
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.conf import settings
from .api import APIClient
from .forms import LinkForm, PasswordVerifyForm
import json


def login_view(request):
    if 'access_token' in request.session:
        return redirect('dashboard')

    # Generate PKCE code verifier and challenge
    code_verifier = secrets.token_urlsafe(32)
    code_challenge = base64.urlsafe_b64encode(
        hashlib.sha256(code_verifier.encode()).digest()
    ).decode().rstrip('=')

    request.session['code_verifier'] = code_verifier

    auth_url = (
        f"{settings.AUTHORIZATION_URL}?"
        f"client_id={settings.CLIENT_ID}&"
        f"redirect_uri={settings.REDIRECT_URI}&"
        f"response_type=code&"
        f"scope=openid profile email&"
        f"code_challenge={code_challenge}&"
        f"code_challenge_method=S256"
    )

    return render(request, 'login.html', {'auth_url': auth_url})


@csrf_exempt
def oauth_callback(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    code = request.POST.get('code')
    if not code:
        messages.error(request, 'Authorization code not provided')
        return redirect('login')

    code_verifier = request.session.get('code_verifier')
    if not code_verifier:
        messages.error(request, 'Code verifier not found')
        return redirect('login')

    # Exchange code for tokens
    token_data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': settings.REDIRECT_URI,
        'client_id': settings.CLIENT_ID,
        'client_secret': settings.CLIENT_SECRET,
        'code_verifier': code_verifier,
    }

    response = requests.post(settings.TOKEN_URL, data=token_data)
    if response.status_code != 200:
        messages.error(request, 'Failed to exchange code for tokens')
        return redirect('login')

    tokens = response.json()
    request.session['access_token'] = tokens['access_token']
    request.session['refresh_token'] = tokens.get('refresh_token')
    request.session['token_expires'] = tokens.get('expires_in', 3600) + time.time()

    return redirect('dashboard')


def logout_view(request):
    request.session.flush()
    messages.success(request, 'Logged out successfully')
    return redirect('login')


def dashboard(request):
    if 'access_token' not in request.session:
        return redirect('login')

    api_client = APIClient(request)
    response = api_client.get_links()

    if response.status_code == 200:
        links = response.json()
    else:
        links = []
        messages.error(request, 'Failed to load links')

    return render(request, 'dashboard.html', {'links': links})


def create_link(request):
    if 'access_token' not in request.session:
        return redirect('login')

    if request.method == 'POST':
        form = LinkForm(request.POST)
        if form.is_valid():
            data = {
                'long_url': form.cleaned_data['long_url'],
            }
            if form.cleaned_data.get('alias'):
                data['alias'] = form.cleaned_data['alias']
            if form.cleaned_data.get('password'):
                data['password'] = form.cleaned_data['password']
            if form.cleaned_data.get('expires_at'):
                data['expires_at'] = form.cleaned_data['expires_at'].isoformat()
            if form.cleaned_data.get('max_clicks'):
                data['max_clicks'] = form.cleaned_data['max_clicks']

            api_client = APIClient(request)
            response = api_client.create_link(data)

            if response.status_code == 201:
                link_data = response.json()
                messages.success(request, f'Link created: {link_data["short_url"]}')
                return redirect('dashboard')
            else:
                messages.error(request, 'Failed to create link')
    else:
        form = LinkForm()

    return render(request, 'link_form.html', {'form': form, 'title': 'Create Link'})


def edit_link(request, code):
    if 'access_token' not in request.session:
        return redirect('login')

    api_client = APIClient(request)

    if request.method == 'POST':
        form = LinkForm(request.POST)
        if form.is_valid():
            data = {}
            if form.cleaned_data.get('password'):
                data['password'] = form.cleaned_data['password']
            if form.cleaned_data.get('expires_at'):
                data['expires_at'] = form.cleaned_data['expires_at'].isoformat()
            if form.cleaned_data.get('max_clicks'):
                data['max_clicks'] = form.cleaned_data['max_clicks']

            response = api_client.update_link(code, data)
            if response.status_code == 200:
                messages.success(request, 'Link updated successfully')
                return redirect('dashboard')
            else:
                messages.error(request, 'Failed to update link')
    else:
        # Get current link data
        response = api_client.get_links()
        if response.status_code == 200:
            links = response.json()
            link = next((l for l in links if l['code'] == code), None)
            if link:
                initial = {
                    'long_url': link['long_url'],
                    'alias': link.get('alias', ''),
                    'expires_at': link.get('expires_at'),
                    'max_clicks': link.get('max_clicks'),
                }
                form = LinkForm(initial=initial)
            else:
                messages.error(request, 'Link not found')
                return redirect('dashboard')
        else:
            messages.error(request, 'Failed to load link')
            return redirect('dashboard')

    return render(request, 'link_form.html', {'form': form, 'title': 'Edit Link', 'code': code})


def delete_link(request, code):
    if 'access_token' not in request.session:
        return redirect('login')

    if request.method == 'POST':
        api_client = APIClient(request)
        response = api_client.delete_link(code)
        if response.status_code == 204:
            messages.success(request, 'Link deleted successfully')
        else:
            messages.error(request, 'Failed to delete link')
        return redirect('dashboard')

    return render(request, 'confirm_delete.html', {'code': code})


def get_stats(request, code):
    if 'access_token' not in request.session:
        return JsonResponse({'error': 'Unauthorized'}, status=401)

    api_client = APIClient(request)
    response = api_client.get_link_stats(code)

    if response.status_code == 200:
        return JsonResponse(response.json())
    else:
        return JsonResponse({'error': 'Failed to load stats'}, status=400)


def preview_link(request, code):
    if request.method == 'POST':
        form = PasswordVerifyForm(request.POST)
        if form.is_valid():
            api_client = APIClient()
            response = api_client.verify_password(code, form.cleaned_data['password'])
            if response.status_code == 200:
                data = response.json()
                return render(request, 'preview.html', {'long_url': data['long_url']})
            else:
                messages.error(request, 'Invalid password')
    else:
        form = PasswordVerifyForm()

    return render(request, 'password_preview.html', {'form': form, 'code': code})