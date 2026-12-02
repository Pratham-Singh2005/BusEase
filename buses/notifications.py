"""
BusEase Automated Notification Service
Integrates Twilio (SMS) and SendGrid (Email) for:
1. Automated Ticket Confirmation dispatch
2. Real-time Trip Delay Alerts
3. Cancellation notices
"""

import os
import logging
from django.conf import settings
from django.core.mail import send_mail
from .models import NotificationLog

logger = logging.getLogger(__name__)

# Environment / Setting configuration
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID', getattr(settings, 'TWILIO_ACCOUNT_SID', ''))
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', getattr(settings, 'TWILIO_AUTH_TOKEN', ''))
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', getattr(settings, 'TWILIO_PHONE_NUMBER', ''))

SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY', getattr(settings, 'SENDGRID_API_KEY', ''))
DEFAULT_FROM_EMAIL = getattr(settings, 'DEFAULT_FROM_EMAIL', 'no-reply@busease.com')


def send_sms_via_twilio(to_phone, message_text, booking=None, notification_type='TICKET_CONFIRMATION'):
    """
    Dispatches SMS using Twilio REST API if credentials exist,
    otherwise runs in development simulation mode.
    """
    status = 'Simulated'
    response_id = None

    if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER:
        try:
            from twilio.rest import Client
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            # Ensure number starts with +91 or country code
            formatted_phone = to_phone.strip()
            if not formatted_phone.startswith('+'):
                formatted_phone = f"+91{formatted_phone.lstrip('0')}"

            message = client.messages.create(
                body=message_text,
                from_=TWILIO_PHONE_NUMBER,
                to=formatted_phone
            )
            status = 'Sent'
            response_id = message.sid
            logger.info(f"[Twilio] SMS successfully sent to {formatted_phone} (SID: {message.sid})")
        except Exception as e:
            logger.error(f"[Twilio] Failed to dispatch SMS to {to_phone}: {e}")
            status = 'Failed'
            response_id = f"ERR: {str(e)[:90]}"
    else:
        logger.info(f"[Twilio Simulation] SMS to {to_phone}: {message_text[:80]}...")
        response_id = f"SIM-TWILIO-{os.urandom(4).hex().upper()}"

    # Record notification in database
    log_entry = NotificationLog.objects.create(
        booking=booking,
        recipient_phone=to_phone,
        channel='SMS',
        notification_type=notification_type,
        status=status,
        message_body=message_text,
        gateway_response_id=response_id
    )
    return log_entry


def send_email_via_sendgrid(to_email, subject, html_content, text_content, booking=None, notification_type='TICKET_CONFIRMATION'):
    """
    Dispatches Email using SendGrid API / Django mail backend if configured,
    otherwise runs in development simulation mode.
    """
    status = 'Simulated'
    response_id = None

    if SENDGRID_API_KEY:
        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail
            sg_message = Mail(
                from_email=DEFAULT_FROM_EMAIL,
                to_emails=to_email,
                subject=subject,
                html_content=html_content or text_content
            )
            sg = SendGridAPIClient(SENDGRID_API_KEY)
            response = sg.send(sg_message)
            status = 'Sent'
            response_id = f"SG-{response.status_code}"
            logger.info(f"[SendGrid] Email sent to {to_email} (Status: {response.status_code})")
        except Exception as e:
            logger.error(f"[SendGrid] Failed to dispatch email to {to_email}: {e}")
            status = 'Failed'
            response_id = f"ERR: {str(e)[:90]}"
    elif getattr(settings, 'EMAIL_HOST_USER', '') and getattr(settings, 'EMAIL_HOST_PASSWORD', ''):
        try:
            send_mail(
                subject=subject,
                message=text_content,
                from_email=DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                html_message=html_content,
                fail_silently=False
            )
            status = 'Sent'
            response_id = f"SMTP-GMAIL-{os.urandom(4).hex().upper()}"
            logger.info(f"[Gmail SMTP] Real email dispatched to {to_email}: {subject}")
        except Exception as e:
            logger.error(f"[Gmail SMTP] Failed to send email to {to_email}: {e}")
            status = 'Failed'
            response_id = f"ERR: {str(e)[:90]}"
    else:
        # Development Simulation Mode (When no credentials are configured)
        status = 'Simulated'
        response_id = f"SIM-SENDGRID-{os.urandom(4).hex().upper()}"
        logger.info(f"[Simulation Mode] Simulated Email to {to_email}: {subject}")

    log_entry = NotificationLog.objects.create(
        booking=booking,
        recipient_email=to_email,
        channel='EMAIL',
        notification_type=notification_type,
        status=status,
        subject=subject,
        message_body=text_content or html_content,
        gateway_response_id=response_id
    )
    return log_entry


# ─────────────────────────────────────────────────────────────────────────────
# High-Level Automated Dispatch Workflows
# ─────────────────────────────────────────────────────────────────────────────

def send_ticket_confirmation_alerts(booking):
    """
    Dispatches both Twilio SMS and SendGrid Email upon ticket booking.
    """
    schedule = booking.schedule
    bus = schedule.bus
    route = schedule.route
    dep_time = schedule.departure_datetime.strftime("%d %b %Y at %I:%M %p")

    # 1. SMS Message (Concise for SMS Gateway)
    sms_text = (
        f"BusEase Booking Confirmed!\n"
        f"Ref: {booking.booking_ref}\n"
        f"Route: {route.source} -> {route.destination}\n"
        f"Bus: {bus.bus_name} ({bus.bus_number})\n"
        f"Seat: {booking.seat_number}\n"
        f"Dep: {dep_time}\n"
        f"Fare: Rs. {booking.fare_paid}\n"
        f"Show this SMS at boarding. Safe Travels!"
    )
    sms_log = send_sms_via_twilio(
        to_phone=booking.contact,
        message_text=sms_text,
        booking=booking,
        notification_type='TICKET_CONFIRMATION'
    )

    # 2. Email (Formatted HTML + Plain text)
    email_subject = f"Your BusEase E-Ticket Confirmation — {booking.booking_ref}"
    email_text = (
        f"Dear {booking.passenger_name},\n\n"
        f"Your bus reservation with BusEase is CONFIRMED!\n\n"
        f"BOOKING DETAILS:\n"
        f"• Booking Reference: {booking.booking_ref}\n"
        f"• Route: {route.source} to {route.destination}\n"
        f"• Departure Time: {dep_time}\n"
        f"• Bus: {bus.bus_name} ({bus.bus_number}) - {bus.bus_type}\n"
        f"• Allocated Seat: Seat {booking.seat_number}\n"
        f"• Passenger: {booking.passenger_name} ({booking.passenger_gender}, {booking.passenger_age} yrs)\n"
        f"• Fare Paid: Rs. {booking.fare_paid}\n\n"
        f"You can view and print your ticket anytime from your BusEase dashboard.\n"
        f"Thank you for choosing BusEase Travels!"
    )

    email_html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; background: #0a1628; color: #e2e8f0; border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.1);">
        <div style="background: #1a2942; padding: 24px; text-align: center; border-bottom: 2px solid #f97316;">
            <h1 style="color: #ffffff; margin: 0; font-size: 26px;">Bus<span style="color: #f97316;">Ease</span></h1>
            <p style="color: #94a3b8; margin: 4px 0 0; font-size: 14px;">Automated Ticket Dispatch</p>
        </div>
        <div style="padding: 28px;">
            <h2 style="color: #22c55e; margin-top: 0;">Reservation Confirmed!</h2>
            <p>Dear <strong>{booking.passenger_name}</strong>, your seat has been reserved successfully.</p>
            <div style="background: #1e293b; padding: 18px; border-radius: 8px; margin: 20px 0;">
                <p style="margin: 6px 0;"><strong>Booking Reference:</strong> <span style="color: #f97316; font-family: monospace; font-size: 16px;">{booking.booking_ref}</span></p>
                <p style="margin: 6px 0;"><strong>Route:</strong> {route.source} &rarr; {route.destination}</p>
                <p style="margin: 6px 0;"><strong>Departure:</strong> {dep_time}</p>
                <p style="margin: 6px 0;"><strong>Bus:</strong> {bus.bus_name} ({bus.bus_type})</p>
                <p style="margin: 6px 0;"><strong>Seat Number:</strong> <span style="color: #f97316; font-size: 18px; font-weight: bold;">Seat {booking.seat_number}</span></p>
                <p style="margin: 6px 0;"><strong>Fare Paid:</strong> &#8377;{booking.fare_paid}</p>
            </div>
            <p style="font-size: 13px; color: #94a3b8;">This e-ticket is valid for travel. No physical paper copy is required.</p>
        </div>
        <div style="background: #060e1a; padding: 16px; text-align: center; font-size: 12px; color: #64748b;">
            &copy; 2026 BusEase Reservation System | Powered by Twilio & SendGrid
        </div>
    </div>
    """

    email_log = send_email_via_sendgrid(
        to_email=booking.email,
        subject=email_subject,
        html_content=email_html,
        text_content=email_text,
        booking=booking,
        notification_type='TICKET_CONFIRMATION'
    )

    return {'sms': sms_log, 'email': email_log}


def broadcast_trip_delay_alerts(schedule, delay_minutes=30, reason="Traffic congestion / Operational delay"):
    """
    Dispatches automated SMS & Email alerts to ALL confirmed passengers on a schedule.
    """
    confirmed_bookings = schedule.bookings.filter(status='Confirmed')
    dispatched_count = 0
    route = schedule.route
    bus = schedule.bus
    orig_time = schedule.departure_datetime.strftime("%I:%M %p")

    for booking in confirmed_bookings:
        # SMS Alert
        sms_text = (
            f"[ALERT] BusEase Trip Delay Alert!\n"
            f"Dear {booking.passenger_name}, your bus {bus.bus_number} ({route.source} -> {route.destination}) "
            f"scheduled for {orig_time} is delayed by approx {delay_minutes} minutes.\n"
            f"Reason: {reason}.\n"
            f"We regret the inconvenience caused."
        )
        send_sms_via_twilio(
            to_phone=booking.contact,
            message_text=sms_text,
            booking=booking,
            notification_type='TRIP_DELAY'
        )

        # Email Alert
        subject = f"[ALERT] Trip Delay Notice: {bus.bus_name} ({route.source} to {route.destination})"
        email_text = (
            f"Dear {booking.passenger_name},\n\n"
            f"This is an automated operational alert from BusEase.\n\n"
            f"Your scheduled journey on {bus.bus_name} ({bus.bus_number}) on route "
            f"{route.source} to {route.destination} departing at {orig_time} has been DELAYED by "
            f"approximately {delay_minutes} minutes.\n\n"
            f"Delay Reason: {reason}\n"
            f"Booking Reference: {booking.booking_ref}\n"
            f"Allocated Seat: {booking.seat_number}\n\n"
            f"We sincerely apologize for the delay and are working to resume scheduled operations as soon as possible."
        )
        email_html = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; background: #0a1628; color: #e2e8f0; border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.1);">
            <div style="background: #78350f; padding: 24px; text-align: center; border-bottom: 2px solid #f59e0b;">
                <h1 style="color: #ffffff; margin: 0; font-size: 24px;">⚠️ Trip Delay Alert</h1>
                <p style="color: #fde68a; margin: 4px 0 0; font-size: 14px;">BusEase Operational Notice</p>
            </div>
            <div style="padding: 28px;">
                <p>Dear <strong>{booking.passenger_name}</strong>,</p>
                <p>Your bus journey on <strong>{bus.bus_name} ({bus.bus_number})</strong> from <strong>{route.source}</strong> to <strong>{route.destination}</strong> has experienced a delay.</p>
                <div style="background: #1e293b; padding: 18px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #f59e0b;">
                    <p style="margin: 6px 0;"><strong>Estimated Delay:</strong> <span style="color: #f59e0b; font-weight: bold;">+{delay_minutes} Minutes</span></p>
                    <p style="margin: 6px 0;"><strong>Original Departure:</strong> {orig_time}</p>
                    <p style="margin: 6px 0;"><strong>Reason:</strong> {reason}</p>
                    <p style="margin: 6px 0;"><strong>Your Seat:</strong> Seat {booking.seat_number} (Ref: {booking.booking_ref})</p>
                </div>
                <p style="font-size: 13px; color: #94a3b8;">Our operators are expediting travel to minimize further hold-ups. Thank you for your patience.</p>
            </div>
            <div style="background: #060e1a; padding: 14px; text-align: center; font-size: 12px; color: #64748b;">
                BusEase Dispatch System &bull; Powered by Twilio &amp; SendGrid
            </div>
        </div>
        """
        send_email_via_sendgrid(
            to_email=booking.email,
            subject=subject,
            html_content=email_html,
            text_content=email_text,
            booking=booking,
            notification_type='TRIP_DELAY'
        )
        dispatched_count += 1

    return dispatched_count
