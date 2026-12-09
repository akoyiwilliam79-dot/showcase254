from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
import json

from .models import *
from .mpesa import stk_push
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count, Q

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
        BookingTracking.objects.create(
            booking=booking,
            status='AWAITING_PAYMENT'   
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
                tracking, created = BookingTracking.objects.get_or_create(
                    booking=payment.booking,
                    defaults={'status': 'CONFIRMED'}
                )

                if not created and tracking.status == 'AWAITING_PAYMENT':
                    tracking.status = 'CONFIRMED'
                    tracking.save()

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


@staff_member_required(login_url='/admin/login/')
def admin_dashboard(request):

    search_query = request.GET.get('search', '')

    bookings = Booking.objects.prefetch_related('payments').order_by('-created_at')

    # Search bookings
    if search_query:
        bookings = bookings.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        ).distinct()

    # Dashboard statistics
    total_bookings = Booking.objects.count()

    successful_payments = Payment.objects.filter(status='SUCCESS')

    total_revenue = successful_payments.aggregate(
        total=Sum('amount')
    )['total'] or 0

    successful_count = successful_payments.count()

    pending_payments = Payment.objects.filter(status='PENDING').count()

    failed_payments = Payment.objects.filter(status='FAILED').count()

    context = {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'successful_count': successful_count,
        'pending_payments': pending_payments,
        'failed_payments': failed_payments,
        'bookings': bookings[:20],
        'search_query': search_query,
    }

    return render(request, 'admin_dashboard.html', context)



@staff_member_required(login_url='/admin/login/')
def booking_details(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    payments = booking.payments.all().order_by('-created_at')

    context = {
        'booking': booking,
        'payments': payments,
        'status_choices': BookingTracking.STATUS_CHOICES,
    }

    return render(request, 'booking_details.html', context)


@staff_member_required(login_url='/admin/login/')
def update_booking_status(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    tracking, created = BookingTracking.objects.get_or_create(
        booking=booking
    )

    if request.method == 'POST':

        new_status = request.POST.get('status')

        valid_statuses = dict(BookingTracking.STATUS_CHOICES)

        if new_status in valid_statuses:

            tracking.status = new_status
            tracking.save()

            messages.success(
                request,
                'Booking status updated successfully!'
            )

        else:
            messages.error(request, 'Invalid booking status.')

    return redirect('booking_details', booking_id=booking.id)


def track_booking(request):

    booking = None
    tracking = None
    error = None

    if request.method == 'POST':

        booking_id = request.POST.get('booking_id', '').strip()
        phone = request.POST.get('phone', '').strip()

        if not booking_id.isdigit():
            error = "Please enter a valid booking reference number."

        else:
            booking = Booking.objects.filter(
                id=booking_id,
                phone=phone
            ).first()

            if booking:
                tracking = BookingTracking.objects.filter(
                    booking=booking
                ).first()

                if not tracking:
                    error = "Tracking information is not yet available."
                    booking = None

            else:
                error = "No booking found. Check your reference number and phone number."

    return render(request, 'track_booking.html', {
        'booking': booking,
        'tracking': tracking,
        'error': error,
    })