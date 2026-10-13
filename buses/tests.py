import json
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Route, Bus, Schedule, Booking, Review


class BusEaseTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testpassenger', password='password123', email='passenger@example.com', first_name='John', last_name='Doe'
        )
        self.admin_user = User.objects.create_superuser(
            username='adminuser', password='password123', email='admin@example.com'
        )
        self.route = Route.objects.create(
            source='Delhi', destination='Mumbai', distance_km=1400, base_fare=1200, is_popular=True
        )
        self.bus = Bus.objects.create(
            bus_number='BE999', bus_name='Test Express', bus_type='AC', total_seats=40,
            amenities_ac=True, amenities_wifi=True
        )
        departure = timezone.now() + timedelta(days=2)
        arrival = departure + timedelta(hours=20)
        self.schedule = Schedule.objects.create(
            bus=self.bus, route=self.route, departure_datetime=departure,
            arrival_datetime=arrival, fare=1250.00, available_seats=40, status='Scheduled'
        )

    def test_home_page(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'BusEase')
        self.assertContains(response, 'Delhi')

    def test_search_results(self):
        travel_date = self.schedule.departure_datetime.date().isoformat()
        response = self.client.get(reverse('search_results'), {
            'source': 'Delhi',
            'destination': 'Mumbai',
            'date': travel_date,
            'bus_type': 'AC'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Express')
        self.assertContains(response, 'BE999')

    def test_chatbot_api(self):
        # Greeting
        response = self.client.post(
            reverse('chatbot_api'),
            data=json.dumps({'message': 'Hello'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('BusBot', data['reply'])

        # Booking help
        response = self.client.post(
            reverse('chatbot_api'),
            data=json.dumps({'message': 'How to book a ticket?'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('How to book', data['reply'])

    def test_seat_selection_and_booking_flow(self):
        self.client.login(username='testpassenger', password='password123')
        
        # 1. Seat selection POST
        seat_url = reverse('seat_selection', args=[self.schedule.id])
        response = self.client.post(seat_url, {'seat_number': 12})
        self.assertRedirects(response, reverse('passenger_details'))

        # Session should contain selected seat
        session = self.client.session
        self.assertEqual(session.get('selected_seat'), 12)
        self.assertEqual(session.get('selected_schedule'), self.schedule.id)

        # 2. Submit passenger details
        pass_url = reverse('passenger_details')
        response = self.client.post(pass_url, {
            'passenger_name': 'John Doe',
            'passenger_age': 28,
            'passenger_gender': 'Male',
            'contact': '+91 9876543210',
            'email': 'john@example.com'
        })
        self.assertEqual(response.status_code, 302)
        
        # Verify Booking created and seat count decremented
        booking = Booking.objects.get(user=self.user, seat_number=12)
        self.assertEqual(booking.status, 'Confirmed')
        self.schedule.refresh_from_db()
        self.assertEqual(self.schedule.available_seats, 39)

        # 3. Booking success page
        success_url = reverse('booking_success', args=[booking.booking_ref])
        response = self.client.get(success_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, booking.booking_ref)

        # 4. Print ticket
        ticket_url = reverse('print_ticket', args=[booking.booking_ref])
        response = self.client.get(ticket_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, booking.booking_ref)

        # 5. Cancel booking
        cancel_url = reverse('cancel_booking', args=[booking.id])
        response = self.client.post(cancel_url)
        self.assertRedirects(response, reverse('my_bookings'))
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'Cancelled')
        self.schedule.refresh_from_db()
        self.assertEqual(self.schedule.available_seats, 40)

    def test_admin_dashboard_restricted_for_regular_user(self):
        self.client.login(username='testpassenger', password='password123')
        response = self.client.get(reverse('admin_dashboard'))
        # Should redirect to login since not staff
        self.assertEqual(response.status_code, 302)

    def test_admin_dashboard_accessible_by_staff(self):
        self.client.login(username='adminuser', password='password123')
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Admin Dashboard')
