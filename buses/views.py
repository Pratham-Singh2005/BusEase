from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count, Sum
from .models import Route, Bus, Schedule, Booking, Review, NotificationLog
from .forms import SearchForm, PassengerDetailsForm, ReviewForm, BusForm, RouteForm, ScheduleForm
import json
import re


def is_admin(user):
    return user.is_authenticated and user.is_staff


def home(request):
    form = SearchForm()
    popular_routes = Route.objects.filter(is_popular=True)[:12]
    total_routes = Route.objects.count()
    total_buses = Bus.objects.filter(is_active=True).count()
    total_bookings = Booking.objects.filter(status='Confirmed').count()
    all_cities = set(
        list(Route.objects.values_list('source', flat=True)) +
        list(Route.objects.values_list('destination', flat=True))
    )
    all_cities_list = sorted(list(all_cities))
    context = {
        'form': form,
        'popular_routes': popular_routes,
        'total_routes': total_routes,
        'total_buses': total_buses,
        'total_bookings': total_bookings,
        'all_cities': all_cities_list,
        'all_cities_json': json.dumps(all_cities_list),
        'today': timezone.now().date().isoformat(),
    }
    return render(request, 'home.html', context)


def search_results(request):
    form = SearchForm(request.GET or None)
    schedules = []
    search_performed = False
    if request.GET and form.is_valid():
        search_performed = True
        source = form.cleaned_data['source']
        destination = form.cleaned_data['destination']
        date = form.cleaned_data['date']
        bus_type = form.cleaned_data.get('bus_type', '')
        schedules = Schedule.objects.filter(
            route__source__icontains=source,
            route__destination__icontains=destination,
            departure_datetime__date=date,
            status='Scheduled',
        ).select_related('bus', 'route').order_by('fare', 'departure_datetime')
        if bus_type:
            schedules = schedules.filter(bus__bus_type=bus_type)
    all_cities = sorted(list(set(
        list(Route.objects.values_list('source', flat=True)) +
        list(Route.objects.values_list('destination', flat=True))
    )))
    context = {
        'form': form,
        'schedules': schedules,
        'search_performed': search_performed,
        'all_cities': all_cities,
    }
    return render(request, 'buses/search_results.html', context)


@login_required
def seat_selection(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id, status='Scheduled')
    booked_seats = list(schedule.bookings.filter(status='Confirmed').values_list('seat_number', flat=True))
    if request.method == 'POST':
        seat_number = request.POST.get('seat_number')
        if not seat_number:
            messages.error(request, 'Please select a seat.')
            return redirect('seat_selection', schedule_id=schedule_id)
        seat_number = int(seat_number)
        if seat_number in booked_seats:
            messages.error(request, 'This seat is already booked. Please choose another.')
            return redirect('seat_selection', schedule_id=schedule_id)
        request.session['selected_seat'] = seat_number
        request.session['selected_schedule'] = schedule_id
        return redirect('passenger_details')
    context = {
        'schedule': schedule,
        'booked_seats': json.dumps(booked_seats),
        'total_seats': schedule.bus.total_seats,
    }
    return render(request, 'buses/seat_selection.html', context)


@login_required
def passenger_details(request):
    schedule_id = request.session.get('selected_schedule')
    seat_number = request.session.get('selected_seat')
    if not schedule_id or not seat_number:
        messages.error(request, 'Session expired. Please select a seat again.')
        return redirect('home')
    schedule = get_object_or_404(Schedule, id=schedule_id)
    if request.method == 'POST':
        form = PassengerDetailsForm(request.POST)
        if form.is_valid():
            if Booking.objects.filter(schedule=schedule, seat_number=seat_number, status='Confirmed').exists():
                messages.error(request, 'Seat was just booked by someone else. Please select again.')
                return redirect('seat_selection', schedule_id=schedule_id)
            booking = Booking.objects.create(
                user=request.user,
                schedule=schedule,
                seat_number=seat_number,
                passenger_name=form.cleaned_data['passenger_name'],
                passenger_age=form.cleaned_data['passenger_age'],
                passenger_gender=form.cleaned_data['passenger_gender'],
                contact=form.cleaned_data['contact'],
                email=form.cleaned_data['email'],
                fare_paid=schedule.fare,
                status='Confirmed',
            )
            schedule.available_seats -= 1
            schedule.save()
            del request.session['selected_seat']
            del request.session['selected_schedule']

            # Automated SMS & Email Alerts Dispatch (Twilio & SendGrid)
            try:
                from .notifications import send_ticket_confirmation_alerts
                send_ticket_confirmation_alerts(booking)
            except Exception:
                pass

            return redirect('booking_success', booking_ref=booking.booking_ref)
    else:
        profile = getattr(request.user, 'profile', None)
        initial = {
            'passenger_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'email': request.user.email,
            'contact': profile.phone if profile else '',
            'passenger_gender': profile.gender if profile else 'Male',
        }
        form = PassengerDetailsForm(initial=initial)
    context = {'form': form, 'schedule': schedule, 'seat_number': seat_number}
    return render(request, 'buses/passenger_details.html', context)


@login_required
def booking_success(request, booking_ref):
    booking = get_object_or_404(Booking, booking_ref=booking_ref, user=request.user)
    notifications = booking.notifications.all()
    return render(request, 'buses/booking_success.html', {'booking': booking, 'notifications': notifications})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related(
        'schedule__bus', 'schedule__route'
    ).order_by('-booked_at')
    return render(request, 'buses/my_bookings.html', {'bookings': bookings})


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        if booking.cancel():
            messages.success(request, f'Booking {booking.booking_ref} cancelled successfully.')
        else:
            messages.error(request, 'This booking cannot be cancelled.')
    return redirect('my_bookings')


@login_required
def print_ticket(request, booking_ref):
    booking = get_object_or_404(Booking, booking_ref=booking_ref, user=request.user)
    return render(request, 'buses/ticket_print.html', {'booking': booking})


@login_required
def write_review(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)
    existing = Review.objects.filter(user=request.user, schedule=schedule).first()
    if existing:
        messages.info(request, 'You have already reviewed this journey.')
        return redirect('my_bookings')
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.schedule = schedule
            review.save()
            messages.success(request, 'Thank you for your review!')
            return redirect('my_bookings')
    else:
        form = ReviewForm()
    return render(request, 'buses/write_review.html', {'form': form, 'schedule': schedule})


# ─── Chatbot API ──────────────────────────────────────────────────────────────

def chatbot_api(request):
    """Rule-based BusEase chatbot endpoint."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    try:
        data = json.loads(request.body)
        user_msg = data.get('message', '').strip().lower()
    except Exception:
        return JsonResponse({'reply': 'Sorry, I could not understand that.'})

    reply = get_chatbot_reply(user_msg, request.user)
    return JsonResponse({'reply': reply})


def get_chatbot_reply(msg, user):
    """Returns a reply string based on keyword matching."""

    # Greetings
    if re.search(r'\b(hi|hello|hey|howdy|greetings)\b', msg):
        name = user.first_name if user.is_authenticated and user.first_name else 'there'
        return (f"👋 Hello {name}! I'm BusBot, your BusEase assistant.\n\n"
                "I can help you with:\n"
                "• 🔍 Searching buses\n"
                "• 🎫 Booking tickets\n"
                "• ❌ Cancelling bookings\n"
                "• ℹ️ General info\n\n"
                "What would you like help with?")

    # Booking related
    if re.search(r'\b(book|booking|ticket|reserve|reservation)\b', msg):
        if re.search(r'\b(cancel|cancell)\b', msg):
            return ("❌ **To cancel a booking:**\n\n"
                    "1. Go to **My Bookings** from the navbar\n"
                    "2. Find the booking you want to cancel\n"
                    "3. Click the **Cancel** button\n\n"
                    "Note: Only confirmed bookings can be cancelled.")
        if re.search(r'\b(how|how to|steps|process)\b', msg):
            return ("🎫 **How to book a bus ticket on BusEase:**\n\n"
                    "1. **Search** — Enter From, To city and Date\n"
                    "2. **Select Bus** — Choose from available results\n"
                    "3. **Pick Seat** — Click your preferred seat on the seat map\n"
                    "4. **Passenger Info** — Fill your name, age, contact\n"
                    "5. **Confirm** — Get your e-ticket instantly!\n\n"
                    "Click the **Search Buses** button to get started.")
        return ("🎫 To book a ticket:\n"
                "1. Use the search form on the homepage\n"
                "2. Select your bus and seat\n"
                "3. Fill passenger details & confirm\n\n"
                "You'll get an instant booking reference ID!")

    # Search related
    if re.search(r'\b(search|find|look|available|buses)\b', msg):
        return ("🔍 **Searching for buses:**\n\n"
                "Go to the **Home page** and enter:\n"
                "• **From** city (source)\n"
                "• **To** city (destination)\n"
                "• **Date** of travel\n"
                "• **Bus Type** (optional: AC, Sleeper, etc.)\n\n"
                "Then click **Search** to see available buses!")

    # Seat related
    if re.search(r'\b(seat|seats|window|aisle|seat map)\b', msg):
        return ("💺 **About Seat Selection:**\n\n"
                "BusEase has an **interactive seat map** where you can:\n"
                "• 🟢 Green seats = Available\n"
                "• 🟠 Orange seat = Your selection\n"
                "• 🔴 Red seats = Already booked\n\n"
                "Click any available seat to select it, then proceed to fill passenger details.")

    # Routes / cities
    if re.search(r'\b(route|routes|city|cities|destination|from|to)\b', msg):
        try:
            routes = Route.objects.filter(is_popular=True)[:5]
            if routes:
                route_list = '\n'.join([f"• {r.source} → {r.destination}" for r in routes])
                return f"🗺️ **Popular Routes:**\n\n{route_list}\n\nVisit the homepage to see all available routes and book your ticket!"
        except Exception:
            pass
        return ("🗺️ We operate on many popular routes across India!\n"
                "Visit the homepage to search for your specific route.")

    # Fare / price
    if re.search(r'\b(fare|price|cost|charge|fee|rupee|rs|inr)\b', msg):
        return ("💰 **Fare Information:**\n\n"
                "Bus fares vary depending on:\n"
                "• Route (distance)\n"
                "• Bus type (AC, Non-AC, Sleeper, Luxury)\n\n"
                "Search for your route to see exact fares. "
                "Fares are displayed on the search results page per seat.")

    # Bus types
    if re.search(r'\b(ac|non-?ac|sleeper|luxury|semi.sleeper|type)\b', msg):
        return ("🚌 **Bus Types available on BusEase:**\n\n"
                "• **AC** — Air-conditioned, comfortable seating\n"
                "• **Non-AC** — Economy, budget-friendly\n"
                "• **Sleeper** — Sleeping berths for overnight travel\n"
                "• **Semi-Sleeper** — Reclining seats\n"
                "• **Luxury** — Premium coaches with all amenities\n\n"
                "You can filter by bus type in the search form!")

    # My bookings
    if re.search(r'\b(my bookings?|my tickets?|my reservation)\b', msg):
        if user.is_authenticated:
            count = Booking.objects.filter(user=user, status='Confirmed').count()
            return (f"🎟️ You have **{count} confirmed booking(s)**.\n\n"
                    "Click **My Bookings** in the navbar to view all your tickets, "
                    "print them, write reviews, or cancel them.")
        return ("🎟️ Please **log in** to view your bookings.\n\n"
                "Click the **Login** button in the top-right corner.")

    # Login / register
    if re.search(r'\b(login|log in|sign in|signin|register|signup|sign up|account)\b', msg):
        if user.is_authenticated:
            return (f"✅ You're already logged in as **{user.username}**!\n\n"
                    "You can manage your profile by clicking your name in the navbar.")
        return ("👤 **Account access:**\n\n"
                "• **Login**: Click the Login button in the top-right\n"
                "• **Register**: Click Register to create a new account\n\n"
                "You need an account to book tickets.")

    # Refund
    if re.search(r'\b(refund|money back|payment)\b', msg):
        return ("💳 **Payment & Refund:**\n\n"
                "BusEase is currently a **demo system** — no actual payments are processed.\n\n"
                "In the future, we plan to integrate:\n"
                "• Razorpay / UPI\n"
                "• Stripe\n"
                "• Net Banking\n\n"
                "Stay tuned for updates!")

    # Amenities
    if re.search(r'\b(wifi|ameniti|usb|water|blanket|snack|charging)\b', msg):
        return ("🛎️ **Bus Amenities:**\n\n"
                "Some buses on BusEase offer:\n"
                "• ❄️ Air Conditioning\n"
                "• 📶 WiFi\n"
                "• 🔌 USB Charging\n"
                "• 💧 Water Bottle\n"
                "• 🛌 Blanket\n"
                "• 🍪 Snacks\n\n"
                "Amenities are shown as icons on each bus in the search results.")

    # Print / download ticket
    if re.search(r'\b(print|download|e.?ticket|pdf)\b', msg):
        return ("🖨️ **Printing your ticket:**\n\n"
                "After booking, go to **My Bookings** and click the **Ticket** button (🖨 icon).\n\n"
                "You can print a professional-looking e-ticket directly from your browser. "
                "No physical ticket is needed — just show the e-ticket!")

    # Review / rating
    if re.search(r'\b(review|rating|feedback|rate)\b', msg):
        return ("⭐ **Writing a Review:**\n\n"
                "After your journey, go to **My Bookings** and click the **Review** button (⭐ icon) next to your booking.\n\n"
                "Rate your journey from 1 to 5 stars and share your experience!")

    # Admin
    if re.search(r'\b(admin|dashboard|manage|staff)\b', msg):
        return ("🔧 **Admin Panel:**\n\n"
                "Admins can access the BusEase Dashboard at `/busease-admin/`\n\n"
                "From there, you can:\n"
                "• Add / edit / delete buses, routes, schedules\n"
                "• View all bookings and revenue\n"
                "• See analytics charts\n\n"
                "Default admin credentials: **admin / admin123**")

    # About / project
    if re.search(r'\b(about|project|who|developer|chitkara|pratham)\b', msg):
        return ("📌 **About BusEase:**\n\n"
                "BusEase is a Bus Reservation System built with:\n"
                "• 🐍 Python & Django\n"
                "• 🎨 Bootstrap 5 + Custom CSS\n"
                "• 🗃️ SQLite Database\n\n"
                "**Developer:** Pratham Singh Jaswal\n"
                "**Roll No:** 2310993906\n"
                "**Institution:** CUIET, Chitkara University\n"
                "**Guide:** Dr. Swati Malik")

    # Help
    if re.search(r'\b(help|what can you|options|menu)\b', msg):
        return ("🤖 **I can help you with:**\n\n"
                "• 🔍 **Search** — find available buses\n"
                "• 🎫 **Booking** — how to book tickets\n"
                "• ❌ **Cancel** — cancelling a booking\n"
                "• 💺 **Seats** — seat selection guide\n"
                "• 💰 **Fares** — pricing information\n"
                "• 🚌 **Bus types** — AC, Sleeper, etc.\n"
                "• 🖨️ **Print ticket** — e-ticket guide\n"
                "• ⭐ **Reviews** — how to rate a journey\n\n"
                "Just type your question!")

    # Thanks
    if re.search(r'\b(thanks|thank you|thankyou|great|awesome|nice|good)\b', msg):
        return "😊 You're welcome! Have a great journey with BusEase! 🚍"

    # Bye
    if re.search(r'\b(bye|goodbye|see you|exit|close)\b', msg):
        return "👋 Goodbye! Safe travels with BusEase! 🚍"

    # Default
    return ("🤔 I'm not sure about that. Here's what I can help with:\n\n"
            "• Searching & booking buses\n"
            "• Cancelling bookings\n"
            "• Seat selection guide\n"
            "• Fare information\n"
            "• Bus types & amenities\n\n"
            "Type **help** to see all options, or visit the homepage to search for buses!")


# ─── Admin Views ──────────────────────────────────────────────────────────────

@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_dashboard(request):
    total_bookings = Booking.objects.count()
    confirmed_bookings = Booking.objects.filter(status='Confirmed').count()
    cancelled_bookings = Booking.objects.filter(status='Cancelled').count()
    total_revenue = Booking.objects.filter(status='Confirmed').aggregate(total=Sum('fare_paid'))['total'] or 0
    total_buses = Bus.objects.filter(is_active=True).count()
    total_routes = Route.objects.count()
    total_users = Booking.objects.values('user').distinct().count()
    recent_bookings = Booking.objects.select_related('user', 'schedule__bus', 'schedule__route').order_by('-booked_at')[:10]
    popular_routes = Route.objects.annotate(booking_count=Count('schedules__bookings')).order_by('-booking_count')[:5]
    from django.db.models.functions import TruncMonth
    monthly_data = (
        Booking.objects.filter(status='Confirmed')
        .annotate(month=TruncMonth('booked_at'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')[:6]
    )
    chart_labels = [d['month'].strftime('%b %Y') for d in monthly_data]
    chart_data = [d['count'] for d in monthly_data]
    context = {
        'total_bookings': total_bookings,
        'confirmed_bookings': confirmed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'total_revenue': total_revenue,
        'total_buses': total_buses,
        'total_routes': total_routes,
        'total_users': total_users,
        'recent_bookings': recent_bookings,
        'popular_routes': popular_routes,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
    }
    return render(request, 'buses/admin/dashboard.html', context)


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_buses(request):
    buses = Bus.objects.all().order_by('-created_at')
    return render(request, 'buses/admin/manage_buses.html', {'buses': buses})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_add_bus(request):
    form = BusForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Bus added successfully!')
        return redirect('admin_buses')
    return render(request, 'buses/admin/bus_form.html', {'form': form, 'title': 'Add Bus'})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_edit_bus(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    form = BusForm(request.POST or None, instance=bus)
    if form.is_valid():
        form.save()
        messages.success(request, 'Bus updated successfully!')
        return redirect('admin_buses')
    return render(request, 'buses/admin/bus_form.html', {'form': form, 'title': 'Edit Bus', 'bus': bus})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_delete_bus(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    if request.method == 'POST':
        bus.delete()
        messages.success(request, 'Bus deleted.')
    return redirect('admin_buses')


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_routes(request):
    routes = Route.objects.all().order_by('source')
    return render(request, 'buses/admin/manage_routes.html', {'routes': routes})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_add_route(request):
    form = RouteForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Route added successfully!')
        return redirect('admin_routes')
    return render(request, 'buses/admin/route_form.html', {'form': form, 'title': 'Add Route'})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_edit_route(request, route_id):
    route = get_object_or_404(Route, id=route_id)
    form = RouteForm(request.POST or None, instance=route)
    if form.is_valid():
        form.save()
        messages.success(request, 'Route updated successfully!')
        return redirect('admin_routes')
    return render(request, 'buses/admin/route_form.html', {'form': form, 'title': 'Edit Route', 'route': route})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_delete_route(request, route_id):
    route = get_object_or_404(Route, id=route_id)
    if request.method == 'POST':
        route.delete()
        messages.success(request, 'Route deleted.')
    return redirect('admin_routes')


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_schedules(request):
    schedules = Schedule.objects.select_related('bus', 'route').order_by('-departure_datetime')
    return render(request, 'buses/admin/manage_schedules.html', {'schedules': schedules})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_add_schedule(request):
    form = ScheduleForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Schedule added successfully!')
        return redirect('admin_schedules')
    return render(request, 'buses/admin/schedule_form.html', {'form': form, 'title': 'Add Schedule'})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_edit_schedule(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)
    form = ScheduleForm(request.POST or None, instance=schedule)
    if form.is_valid():
        form.save()
        messages.success(request, 'Schedule updated successfully!')
        return redirect('admin_schedules')
    return render(request, 'buses/admin/schedule_form.html', {'form': form, 'title': 'Edit Schedule'})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_delete_schedule(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)
    if request.method == 'POST':
        schedule.delete()
        messages.success(request, 'Schedule deleted.')
    return redirect('admin_schedules')


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_bookings(request):
    bookings = Booking.objects.select_related('user', 'schedule__bus', 'schedule__route').order_by('-booked_at')
@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_broadcast_delay(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)
    if request.method == 'POST':
        delay_minutes = int(request.POST.get('delay_minutes', 30))
        reason = request.POST.get('reason', 'Operational / Traffic hold-up').strip()
        schedule.status = 'Delayed'
        schedule.save()
        from .notifications import broadcast_trip_delay_alerts
        count = broadcast_trip_delay_alerts(schedule, delay_minutes, reason)
        messages.success(request, f'⚠️ Trip delay alert broadcasted to {count} passenger(s) via Twilio SMS & SendGrid Email!')
        return redirect('admin_schedules')
    confirmed_count = schedule.bookings.filter(status='Confirmed').count()
    return render(request, 'buses/admin/broadcast_delay.html', {'schedule': schedule, 'confirmed_count': confirmed_count})


@user_passes_test(is_admin, login_url='/accounts/login/')
def admin_notifications(request):
    logs = NotificationLog.objects.select_related('booking').order_by('-created_at')[:100]
    return render(request, 'buses/admin/notifications_list.html', {'logs': logs})


# ─── Error Handlers ───────────────────────────────────────────────────────────

def handler404(request, exception):
    return render(request, '404.html', status=404)


def handler500(request):
    return render(request, '500.html', status=500)
