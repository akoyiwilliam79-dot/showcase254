from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.home, name='home'),
    path('', views.starter_page, name='starter_page'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('payment/<int:booking_id>/',views.payment_page,name='payment_page'),
    path('payment-status/<int:payment_id>/',views.payment_status,name='payment_status'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/booking/<int:booking_id>/',views.booking_details,name='booking_details'),
    path('dashboard/booking/<int:booking_id>/update-status/',views.update_booking_status,name='update_booking_status'),
    path('track-booking/', views.track_booking, name='track_booking'),
]