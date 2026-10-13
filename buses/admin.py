from django.contrib import admin
from .models import Route, Bus, Schedule, Booking, Review, NotificationLog


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['source', 'destination', 'distance_km', 'base_fare', 'is_popular']
    list_filter = ['is_popular']
    search_fields = ['source', 'destination']
    list_editable = ['is_popular']


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ['bus_number', 'bus_name', 'bus_type', 'total_seats', 'is_active']
    list_filter = ['bus_type', 'is_active']
    search_fields = ['bus_number', 'bus_name']
    list_editable = ['is_active']


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['bus', 'route', 'departure_datetime', 'arrival_datetime', 'fare', 'available_seats', 'status']
    list_filter = ['status', 'bus__bus_type']
    search_fields = ['bus__bus_number', 'route__source', 'route__destination']
    date_hierarchy = 'departure_datetime'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_ref', 'passenger_name', 'schedule', 'seat_number', 'status', 'fare_paid', 'booked_at']
    list_filter = ['status']
    search_fields = ['booking_ref', 'passenger_name', 'email', 'contact']
    readonly_fields = ['booking_ref', 'booked_at']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'schedule', 'rating', 'created_at']
    list_filter = ['rating']


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ['channel', 'notification_type', 'recipient_phone', 'recipient_email', 'status', 'created_at']
    list_filter = ['channel', 'notification_type', 'status']
    search_fields = ['recipient_phone', 'recipient_email', 'message_body', 'gateway_response_id']
