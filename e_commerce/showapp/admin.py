# Register your models here.
from django.contrib import admin
from .models import *


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        'phone',
        'box_type',
        'price',
        'created_at',
    )

    list_filter = (
        'box_type',
        'timeline',
        'created_at',
    )

    search_fields = (
        'name',
        'email',
        'phone',
    )

    readonly_fields = ('price', 'created_at')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'booking',
        'phone_number',
        'amount',
        'status',
        'mpesa_receipt_number',
        'created_at'
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'phone_number',
        'mpesa_receipt_number'
    )

@admin.register(BookingTracking)
class BookingTrackingAdmin(admin.ModelAdmin):
    list_display = ('booking', 'status', 'updated_at')
    list_filter = ('status',)
    search_fields = ('booking__name', 'booking__phone')
    