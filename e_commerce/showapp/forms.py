from django import forms
from .models import *


class BookingForm(forms.ModelForm):

    class Meta:
        model = Booking

        fields = [
            'name',
            'email',
            'phone',
            'box_type',
            'timeline',
            'message',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your name',
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'you@example.com',
            }),

            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your phone number',
            }),

            'box_type': forms.Select(attrs={
                'class': 'form-select',
            }),

            'timeline': forms.Select(attrs={
                'class': 'form-select',
            }),

            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your package contents',
            }),
        }