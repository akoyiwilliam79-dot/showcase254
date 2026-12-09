from django.db import models

# Create your models here.



class Booking(models.Model):

    BOX_CHOICES = [
        ('Small box', 'Small box'),
        ('Medium box', 'Medium box'),
        ('Large box', 'Large box'),
    ]

    TIMELINE_CHOICES = [
        ('As soon as possible', 'As soon as possible'),
        ('Within a month', 'Within a month'),
        ('No fixed date', 'No fixed date'),
    ]

    BOX_PRICES = {
        'Small box': 468,
        'Medium box': 990,
        'Large box': 2240,
    }

    name = models.CharField(max_length=100)

    email = models.EmailField()

    phone = models.CharField(max_length=20)

    box_type = models.CharField(
        max_length=20,
        choices=BOX_CHOICES
    )

    timeline = models.CharField(
        max_length=50,
        choices=TIMELINE_CHOICES
    )

    message = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.price = self.BOX_PRICES[self.box_type]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.box_type}"

    class Meta:
        ordering = ['-created_at']





class Payment(models.Model):

    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Successful'),
        ('FAILED', 'Failed'),
    ]

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='payments'
    )

    phone_number = models.CharField(max_length=15)

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    merchant_request_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    checkout_request_id = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
        null=True
    )

    mpesa_receipt_number = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=10,
        choices=PAYMENT_STATUS,
        default='PENDING'
    )

    result_description = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.booking.name} - {self.status}"

    class Meta:
        ordering = ['-created_at']


class BookingTracking(models.Model):

    STATUS_CHOICES = [
        ('AWAITING_PAYMENT', 'Awaiting Payment'),
        ('CONFIRMED', 'Confirmed'),
        ('PROCESSING', 'Processing'),
        ('DISPATCHED', 'Dispatched'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='tracking'
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='AWAITING_PAYMENT'
    )

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Booking #{self.booking.id} - {self.get_status_display()}"