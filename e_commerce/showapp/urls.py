from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.home, name='home'),
     path('', views.starter_page, name='starter_page'),
]