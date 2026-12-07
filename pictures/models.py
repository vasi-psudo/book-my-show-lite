from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
import uuid

class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class City(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Venue(models.Model):
    name = models.CharField(max_length=200)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='venues')

    def __str__(self):
        return f"{self.name}, {self.city.name}"

class Movie(models.Model):
    name = models.CharField(max_length=200)
    date = models.DateTimeField()
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='movies')
    poster = models.ImageField(upload_to='posters/', blank=True, null=True)
    genres = models.ManyToManyField(Genre, related_name='movies')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0)
    total_seats = models.PositiveIntegerField()
    available_seats = models.PositiveIntegerField()
    rows = models.IntegerField(default=10)
    columns = models.IntegerField(default=10)

    def __str__(self):
        return f"{self.name} ({self.date.strftime('%d %b %Y %H:%M')})"

    def save(self, *args, **kwargs):
        if not self.pk:
            self.available_seats = self.total_seats
        super().save(*args, **kwargs)

class Seat(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='seats')
    row_char = models.CharField(max_length=2)
    seat_number = models.IntegerField()
    is_booked = models.BooleanField(default=False)
    booked_by = models.ForeignKey('Booking', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ('movie', 'row_char', 'seat_number')

    def __str__(self):
        return f"{self.row_char}{self.seat_number}"

class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    booking_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='bookings')
    seats = models.ManyToManyField(Seat, related_name='bookings')
    customer_name = models.CharField(max_length=200)
    number_of_tickets = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    booked_at = models.DateTimeField(auto_now_add=True)
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')   # NEW

    def __str__(self):
        return f"{self.booking_id} - {self.customer_name} ({self.get_status_display()})"