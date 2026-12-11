from django.conf import settings
from django.core.mail import send_mail


def send_customer_email(subject, message, recipient):

    if not recipient:
        print("EMAIL ERROR: No recipient email provided.")
        return False

    result = send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[recipient],
        fail_silently=False,
    )

    print(f"EMAIL RESULT: {result}")

    return result == 1