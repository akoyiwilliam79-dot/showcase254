# Create your views here.
from django.shortcuts import render, redirect
from .forms import *
from django.contrib import messages



def starter_page(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        box_type = request.POST.get('type')
        timeline = request.POST.get('timeline')
        message = request.POST.get('message')

        Booking.objects.create(
            name=name,
            email=email,
            phone=phone,
            box_type=box_type,
            timeline=timeline,
            message=message
        )

        messages.success(
            request,
            'Your request has been submitted successfully!'
        )

        return redirect('starter_page')

    return render(request, 'index.html')

    
def home(request):
    return render(request, 'index.html')

