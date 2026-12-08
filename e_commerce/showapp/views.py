from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
import json

from .models import *
from .mpesa import stk_push


def starter_page(request):

    if request.method == 'POST':

        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        box_type = request.POST.get('type')
        timeline = request.POST.get('timeline')
        message = request.POST.get('message')

        booking = Booking.objects.create(
            name=name,
            email=email,
            phone=phone,
            box_type=box_type,
            timeline=timeline,
            message=message
        )

        messages.success(
            request,
            'Your booking has been submitted successfully!'
        )

        return redirect('payment_page', booking_id=booking.id)

    return render(request, 'index.html')


def payment_page(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    if request.method == 'POST':

        phone_number = request.POST.get('phone_number')

        try:
            # Create a pending payment record
            payment = Payment.objects.create(
                booking=booking,
                phone_number=phone_number,
                amount=booking.price,
                status='PENDING'
            )

            # Send STK Push request
            response = stk_push(
                phone_number=phone_number,
                amount=booking.price,
                booking_id=booking.id
            )

            if response.get('ResponseCode') == '0':

                payment.merchant_request_id = response.get(
                    'MerchantRequestID'
                )

                payment.checkout_request_id = response.get(
                    'CheckoutRequestID'
                )

                payment.result_description = response.get(
                    'CustomerMessage', 'STK Push sent successfully'
                )

                payment.save()

                return render(request, 'payment_pending.html', {
                    'booking': booking,
                    'payment': payment
                })

            payment.status = 'FAILED'
            payment.result_description = response.get(
                'ResponseDescription', 'Payment request failed'
            )
            payment.save()

            messages.error(request, payment.result_description)

        except (ValueError, Exception) as error:

            if 'payment' in locals():
                payment.status = 'FAILED'
                payment.result_description = str(error)
                payment.save()

            messages.error(request, f'Payment request failed: {error}')

    return render(request, 'payment.html', {
        'booking': booking
    })


@csrf_exempt
def mpesa_callback(request):

    if request.method != 'POST':
        return JsonResponse({
            'error': 'POST method required'
        }, status=405)

    try:
        data = json.loads(request.body)

        callback = data.get('Body', {}).get('stkCallback', {})

        checkout_id = callback.get('CheckoutRequestID')
        result_code = callback.get('ResultCode')

        with transaction.atomic():

            payment = Payment.objects.select_for_update().get(
                checkout_request_id=checkout_id
            )

            if result_code == 0:

                metadata = callback.get(
                    'CallbackMetadata', {}
                ).get('Item', [])

                items = {
                    item['Name']: item.get('Value')
                    for item in metadata
                }

                payment.status = 'SUCCESS'
                payment.mpesa_receipt_number = items.get(
                    'MpesaReceiptNumber'
                )

                payment.result_description = 'Payment successful'

            else:

                payment.status = 'FAILED'
                payment.result_description = callback.get(
                    'ResultDesc', 'Payment failed'
                )

            payment.save()

        return JsonResponse({
            'ResultCode': 0,
            'ResultDesc': 'Callback processed successfully'
        })

    except Payment.DoesNotExist:

        return JsonResponse({
            'ResultCode': 0,
            'ResultDesc': 'Payment record not found'
        })

    except (json.JSONDecodeError, KeyError, TypeError, ValueError):

        return JsonResponse({
            'ResultCode': 1,
            'ResultDesc': 'Invalid callback data'
        }, status=400)


def home(request):
    return render(request, 'index.html')



def payment_status(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    return JsonResponse({
        'status': payment.status,
        'receipt': payment.mpesa_receipt_number or '',
        'description': payment.result_description or '',
    })