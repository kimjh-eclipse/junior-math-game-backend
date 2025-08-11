from django.urls import path
from . import views

app_name = 'games'

urlpatterns = [
    path('submit/', views.submit_answer, name='submit-answer'),
    path('results/', views.GameResultListView.as_view(), name='results'),
    path('stats/', views.game_statistics, name='statistics'),
]