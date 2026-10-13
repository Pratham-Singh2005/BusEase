from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('search/', views.search_results, name='search_results'),
    # Booking flow
    path('seat/<int:schedule_id>/', views.seat_selection, name='seat_selection'),
    path('passenger/', views.passenger_details, name='passenger_details'),
    path('booking/success/<str:booking_ref>/', views.booking_success, name='booking_success'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('ticket/<str:booking_ref>/', views.print_ticket, name='print_ticket'),
    path('review/<int:schedule_id>/', views.write_review, name='write_review'),
    # Chatbot
    path('api/chatbot/', views.chatbot_api, name='chatbot_api'),
    # Admin
    path('busease-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('busease-admin/buses/', views.admin_buses, name='admin_buses'),
    path('busease-admin/buses/add/', views.admin_add_bus, name='admin_add_bus'),
    path('busease-admin/buses/edit/<int:bus_id>/', views.admin_edit_bus, name='admin_edit_bus'),
    path('busease-admin/buses/delete/<int:bus_id>/', views.admin_delete_bus, name='admin_delete_bus'),
    path('busease-admin/routes/', views.admin_routes, name='admin_routes'),
    path('busease-admin/routes/add/', views.admin_add_route, name='admin_add_route'),
    path('busease-admin/routes/edit/<int:route_id>/', views.admin_edit_route, name='admin_edit_route'),
    path('busease-admin/routes/delete/<int:route_id>/', views.admin_delete_route, name='admin_delete_route'),
    path('busease-admin/schedules/', views.admin_schedules, name='admin_schedules'),
    path('busease-admin/schedules/add/', views.admin_add_schedule, name='admin_add_schedule'),
    path('busease-admin/schedules/edit/<int:schedule_id>/', views.admin_edit_schedule, name='admin_edit_schedule'),
    path('busease-admin/schedules/delete/<int:schedule_id>/', views.admin_delete_schedule, name='admin_delete_schedule'),
    path('busease-admin/schedules/delay/<int:schedule_id>/', views.admin_broadcast_delay, name='admin_broadcast_delay'),
    path('busease-admin/bookings/', views.admin_bookings, name='admin_bookings'),
    path('busease-admin/notifications/', views.admin_notifications, name='admin_notifications'),
]
