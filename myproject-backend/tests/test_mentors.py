from datetime import timedelta

from django.core import mail
from django.utils import timezone

from mentors.models import Booking, Mentor

from .base import Case

APPLICATION = {
    'full_name': 'Asha', 'email': 'asha@example.com', 'expertise': 'Design',
    'category': 'Career & Skills', 'short_bio': 'Ten years in design.',
}


class MentorshipTests(Case):
    def setUp(self):
        super().setUp()
        self.mentor = Mentor.objects.create(**{**APPLICATION, 'email': 'm@example.com'}, is_approved=True)
        self.day = str(timezone.localdate() + timedelta(days=3))
        self.slot = {'mentor': self.mentor.pk, 'booking_date': self.day, 'booking_time': '10:00', 'topic': 'CV'}

    def book(self, user=None, **changes):
        self.sign_in(user or self.student)
        return self.client.post('/api/bookings/', {**self.slot, **changes})

    def test_applications_wait_for_approval(self):
        reply = self.client.post('/api/mentors/', {**APPLICATION, 'is_approved': True})
        self.assertEqual(reply.status_code, 201)
        self.assertFalse(Mentor.objects.get(email='asha@example.com').is_approved)
        self.assertEqual(len(self.client.get('/api/mentors/').data), 1)

    def test_mentor_emails_are_not_public(self):
        self.assertNotIn('email', self.client.get('/api/mentors/').data[0])

    def test_only_staff_can_change_or_delete_mentors(self):
        url = f'/api/mentors/{self.mentor.pk}/'
        self.assertEqual(self.client.delete(url).status_code, 401)
        self.sign_in(self.student)
        self.assertEqual(self.client.patch(url, {'full_name': 'x'}).status_code, 403)
        self.sign_in(self.staff)
        self.assertEqual(self.client.patch(url, {'is_approved': False}).status_code, 200)

    def test_booking_uses_the_account_and_emails_the_student(self):
        reply = self.book(student_email='someone-else@example.com')
        self.assertEqual(reply.status_code, 201)
        self.assertEqual(reply.data['student_email'], 'sita@example.com')
        self.assertEqual(mail.outbox[0].to, ['sita@example.com'])

    def test_a_slot_can_only_be_taken_once_until_cancelled(self):
        first = self.book()
        self.assertEqual(self.book(self.other).status_code, 409)
        free = self.client.get(f'/api/mentors/{self.mentor.pk}/slots/?date={self.day}').data
        self.assertNotIn('10:00', free)
        self.sign_in(self.student)
        self.client.post(f"/api/bookings/{first.data['id']}/cancel/")
        self.assertEqual(self.book(self.other).status_code, 201)

    def test_past_times_and_odd_hours_are_refused(self):
        self.assertEqual(self.book(booking_date=str(timezone.localdate() - timedelta(days=1))).status_code, 400)
        self.assertEqual(self.book(booking_time='22:00').status_code, 400)

    def test_students_only_see_their_own_bookings(self):
        self.book()
        self.sign_in(self.other)
        self.assertEqual(self.client.get('/api/bookings/').data, [])
        self.assertEqual(self.client.post(f'/api/bookings/{Booking.objects.get().pk}/cancel/').status_code, 404)

    def test_session_from_booking_to_rating(self):
        url = f"/api/bookings/{self.book().data['id']}/"
        self.assertEqual(self.client.post(url + 'confirm/').status_code, 403)
        self.assertEqual(self.client.post(url + 'rate/', {'rating': 5}, format='json').status_code, 400)
        self.sign_in(self.staff)
        self.client.post(url + 'confirm/')
        self.client.post(url + 'complete/')
        self.sign_in(self.student)
        self.assertEqual(self.client.post(url + 'rate/', {'rating': 6}, format='json').status_code, 400)
        self.assertEqual(self.client.post(url + 'rate/', {'rating': 4}, format='json').status_code, 200)
        self.mentor.refresh_from_db()
        self.assertEqual((self.mentor.rating, self.mentor.total_sessions), (4.0, 1))
