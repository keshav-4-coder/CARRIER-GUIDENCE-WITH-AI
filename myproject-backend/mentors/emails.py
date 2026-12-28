import logging

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)

SUBJECTS = {
    'pending': 'We got your booking request',
    'confirmed': 'Your mentoring session is confirmed',
    'completed': 'How was your mentoring session?',
    'cancelled': 'Your mentoring session is cancelled',
}
LINES = {
    'pending': 'We’ll email you again when it’s confirmed.',
    'confirmed': 'Please be ready a few minutes early.',
    'completed': 'Sign in to PathFinders to rate it. Your rating helps other students choose.',
    'cancelled': 'You can book another time on PathFinders whenever you like.',
}


def notify_student(booking):
    """Email the student about their booking. A mail problem never blocks the booking itself."""
    when = f'{booking.booking_date:%A, %d %B %Y} at {booking.booking_time:%I:%M %p}'
    body = (
        f'Hello {booking.student_name},\n\n'
        f'Mentor: {booking.mentor.full_name}\nWhen: {when}\nTopic: {booking.topic}\n\n'
        f'{LINES[booking.status]}\n\nPathFinders'
    )
    try:
        send_mail(SUBJECTS[booking.status], body, settings.DEFAULT_FROM_EMAIL, [booking.student_email])
    except OSError:
        logger.exception('Could not email the student about booking %s', booking.pk)
