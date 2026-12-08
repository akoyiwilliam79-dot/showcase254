import requests
import base64
from datetime import datetime
from django.conf import settings


def generate_access_token():

    consumer_key = settings.MPESA_CONSUMER_KEY
    consumer_secret = settings.MPESA_CONSUMER_SECRET

    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"

    response = requests.get(
        url,
        auth=(consumer_key, consumer_secret),
        timeout=30
    )

    response.raise_for_status()

    return response.json()['access_token']


def generate_password():

    shortcode = settings.MPESA_SHORTCODE
    passkey = settings.MPESA_PASSKEY

    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')

    password_string = shortcode + passkey + timestamp

    password = base64.b64encode(
        password_string.encode()
    ).decode('utf-8')

    return password, timestamp


def normalize_phone_number(phone):

    phone = phone.strip().replace(' ', '').replace('-', '')

    if phone.startswith('+'):
        phone = phone[1:]

    if phone.startswith('0'):
        phone = '254' + phone[1:]

    if phone.startswith('7') or phone.startswith('1'):
        phone = '254' + phone

    if not phone.startswith('254') or len(phone) != 12:
        raise ValueError("Invalid Kenyan M-Pesa phone number.")

    return phone


def stk_push(phone_number, amount, booking_id):

    access_token = generate_access_token()

    password, timestamp = generate_password()

    phone_number = normalize_phone_number(phone_number)

    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    payload = {
        "BusinessShortCode": settings.MPESA_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(amount),
        "PartyA": phone_number,
        "PartyB": settings.MPESA_SHORTCODE,
        "PhoneNumber": phone_number,
        "CallBackURL": settings.MPESA_CALLBACK_URL,
        "AccountReference": f"BOOKING-{booking_id}",
        "TransactionDesc": "Booking Payment"
    }

    response = requests.post(
        url,
        json=payload,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    return response.json()