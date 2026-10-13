from django.db import models
from django.contrib.auth.models import User
import random
import string
from django.utils import timezone


class Route(models.Model):
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    distance_km = models.PositiveIntegerField(default=0)
    base_fare = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_popular = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.source} → {self.destination}"

    class Meta:
        unique_together = ['source', 'destination']
        ordering = ['source']


BUS_TYPES = [
    ('AC', 'AC'),
    ('Non-AC', 'Non-AC'),
    ('Sleeper', 'Sleeper'),
    ('Semi-Sleeper', 'Semi-Sleeper'),
    ('Luxury', 'Luxury'),
]


class Bus(models.Model):
    bus_number = models.CharField(max_length=20, unique=True)
    bus_name = models.CharField(max_length=100)
    bus_type = models.CharField(max_length=20, choices=BUS_TYPES, default='AC')
    total_seats = models.PositiveIntegerField(default=40)
    amenities_ac = models.BooleanField(default=False, verbose_name='Air Conditioning')
    amenities_wifi = models.BooleanField(default=False, verbose_name='WiFi')
    amenities_usb = models.BooleanField(default=False, verbose_name='USB Charging')
    amenities_water = models.BooleanField(default=False, verbose_name='Water Bottle')
    amenities_blanket = models.BooleanField(default=False, verbose_name='Blanket')
    amenities_snacks = models.BooleanField(default=False, verbose_name='Snacks')
    operator_name = models.CharField(max_length=100, blank=True, default='BusEase Travels')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.bus_number} - {self.bus_name} ({self.bus_type})"

    def get_amenities_list(self):
        amenities = []
        if self.amenities_ac:
            amenities.append(('AC', 'bi-snow'))
        if self.amenities_wifi:
            amenities.append(('WiFi', 'bi-wifi'))
        if self.amenities_usb:
            amenities.append(('USB Charging', 'bi-plug'))
        if self.amenities_water:
            amenities.append(('Water Bottle', 'bi-droplet'))
        if self.amenities_blanket:
            amenities.append(('Blanket', 'bi-brightness-high'))
        if self.amenities_snacks:
            amenities.append(('Snacks', 'bi-cup-straw'))
        return amenities

    class Meta:
        verbose_name_plural = 'Buses'
        ordering = ['bus_number']


SCHEDULE_STATUS = [
    ('Scheduled', 'Scheduled'),
    ('Delayed', 'Delayed'),
    ('Cancelled', 'Cancelled'),
    ('Completed', 'Completed'),
]


class Schedule(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='schedules')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='schedules')
    departure_datetime = models.DateTimeField()
    arrival_datetime = models.DateTimeField()
    fare = models.DecimalField(max_digits=8, decimal_places=2)
    available_seats = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=SCHEDULE_STATUS, default='Scheduled')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.bus.bus_number} | {self.route} | {self.departure_datetime.strftime('%d %b %Y %H:%M')}"

    @property
    def duration(self):
        delta = self.arrival_datetime - self.departure_datetime
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes = remainder // 60
        return f"{hours}h {minutes}m"

    @property
    def booked_seats(self):
        return self.bookings.filter(status='Confirmed').values_list('seat_number', flat=True)

    @property
    def is_available(self):
        return self.available_seats > 0 and self.status == 'Scheduled'

    class Meta:
        ordering = ['departure_datetime']


BOOKING_STATUS = [
    ('Confirmed', 'Confirmed'),
    ('Cancelled', 'Cancelled'),
    ('Completed', 'Completed'),
    ('Pending', 'Pending'),
]


def generate_booking_ref():
    year = timezone.now().year
    suffix = ''.join(random.choices(string.digits, k=6))
    return f"BRS-{year}-{suffix}"


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='bookings')
    seat_number = models.PositiveIntegerField()
    passenger_name = models.CharField(max_length=100)
    passenger_age = models.PositiveIntegerField()
    passenger_gender = models.CharField(max_length=10, choices=[
        ('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')
    ], default='Male')
    contact = models.CharField(max_length=15)
    email = models.EmailField()
    booking_ref = models.CharField(max_length=20, unique=True, default=generate_booking_ref)
    status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='Confirmed')
    fare_paid = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    booked_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.booking_ref} | {self.passenger_name} | Seat {self.seat_number}"

    def cancel(self):
        if self.status == 'Confirmed':
            self.status = 'Cancelled'
            self.cancelled_at = timezone.now()
            self.save()
            schedule = self.schedule
            schedule.available_seats += 1
            schedule.save()
            return True
        return False

    class Meta:
        ordering = ['-booked_at']


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.schedule.bus.bus_number} ({self.rating}★)"

    class Meta:
        unique_together = ['user', 'schedule']
        ordering = ['-created_at']


class NotificationLog(models.Model):
    CHANNELS = [
        ('SMS', 'SMS (Twilio)'),
        ('EMAIL', 'Email (SendGrid)'),
    ]
    TYPES = [
        ('TICKET_CONFIRMATION', 'Ticket Confirmation'),
        ('TRIP_DELAY', 'Trip Delay Alert'),
        ('CANCELLATION', 'Booking Cancellation'),
    ]
    STATUSES = [
        ('Sent', 'Sent'),
        ('Delivered', 'Delivered'),
        ('Simulated', 'Simulated (Dev Mode)'),
        ('Failed', 'Failed'),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    recipient_phone = models.CharField(max_length=25, blank=True)
    recipient_email = models.EmailField(blank=True)
    channel = models.CharField(max_length=10, choices=CHANNELS)
    notification_type = models.CharField(max_length=30, choices=TYPES)
    status = models.CharField(max_length=20, choices=STATUSES, default='Sent')
    subject = models.CharField(max_length=255, blank=True)
    message_body = models.TextField()
    gateway_response_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.channel}] {self.notification_type} -> {self.recipient_phone or self.recipient_email} ({self.status})"

    class Meta:
        ordering = ['-created_at']

