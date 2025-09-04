from django import forms
from django.utils import timezone
from datetime import datetime


class LinkForm(forms.Form):
    long_url = forms.URLField(
        label='Long URL',
        widget=forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com'}),
        required=True
    )
    alias = forms.CharField(
        label='Custom Alias (optional)',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'my-link'}),
        required=False,
        max_length=100
    )
    password = forms.CharField(
        label='Password (optional)',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
        max_length=100
    )
    expires_at = forms.DateTimeField(
        label='Expires At (optional)',
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        required=False
    )
    max_clicks = forms.IntegerField(
        label='Max Clicks (optional)',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        required=False,
        min_value=1
    )

    def clean_expires_at(self):
        expires_at = self.cleaned_data.get('expires_at')
        if expires_at and expires_at <= timezone.now():
            raise forms.ValidationError('Expiration date must be in the future.')
        return expires_at


class PasswordVerifyForm(forms.Form):
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=True
    )