from django.urls import path
from . import views

app_name = 'ui'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('oauth/callback/', views.oauth_callback, name='oauth_callback'),
    path('logout/', views.logout_view, name='logout'),
    path('create/', views.create_link, name='create_link'),
    path('edit/<str:code>/', views.edit_link, name='edit_link'),
    path('delete/<str:code>/', views.delete_link, name='delete_link'),
    path('stats/<str:code>/', views.get_stats, name='get_stats'),
    path('preview/<str:code>/', views.preview_link, name='preview_link'),
]