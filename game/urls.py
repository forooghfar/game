from django.urls import path
from . import views

urlpatterns = [
    path('', views.play_game, name='play_game'),
    path('start/', views.start_game, name='start_game'),
]