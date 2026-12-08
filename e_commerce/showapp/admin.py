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



    