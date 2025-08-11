from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('game-sessions/', views.GameSessionListCreateView.as_view(), name='game-sessions'),
    path('stats/', views.user_stats, name='user-stats'),
]