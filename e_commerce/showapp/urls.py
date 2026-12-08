from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.home, name='home'),
    path('', views.starter_page, name='starter_page'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('payment/<int:booking_id>/',views.payment_page,name='payment_page'),
    path('payment-status/<int:payment_id>/',views.payment_status,name='payment_status'),

]