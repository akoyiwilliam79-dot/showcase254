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