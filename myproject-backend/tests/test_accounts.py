from unittest.mock import patch

from django.test import override_settings

from .base import Case, User

NEW = {'email': 'Gita@Example.com', 'password': 'river-stone-42', 'first_name': 'Gita', 'last_name': 'Rai'}


class AccountTests(Case):
    def test_register_then_use_the_token(self):
        reply = self.client.post('/api/accounts/register/', NEW)
        self.assertEqual(reply.status_code, 201)
        self.assertEqual(reply.data['user']['email'], 'gita@example.com')
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + reply.data['tokens']['access'])
        self.assertEqual(self.client.get('/api/accounts/profile/').data['first_name'], 'Gita')

    def test_registering_cannot_make_you_staff(self):
        self.client.post('/api/accounts/register/', {**NEW, 'is_staff': True})
        self.assertFalse(User.objects.get(email='gita@example.com').is_staff)

    def test_same_email_in_other_case_is_refused(self):
        reply = self.client.post('/api/accounts/register/', {**NEW, 'email': 'SITA@example.com'})
        self.assertEqual(reply.status_code, 400)
        self.assertIn('email', reply.data)

    def test_weak_password_is_refused(self):
        reply = self.client.post('/api/accounts/register/', {**NEW, 'password': '12345678'})
        self.assertIn('password', reply.data)

    def test_login_gives_one_answer_for_wrong_email_and_wrong_password(self):
        wrong = [
            self.client.post('/api/accounts/login/', {'email': email, 'password': 'nope'})
            for email in ('sita@example.com', 'nobody@example.com')
        ]
        self.assertEqual([r.status_code for r in wrong], [401, 401])
        self.assertEqual(wrong[0].data, wrong[1].data)

    def test_login_ignores_email_case(self):
        reply = self.client.post('/api/accounts/login/', {'email': 'SITA@example.com', 'password': 'river-stone-42'})
        self.assertEqual(reply.status_code, 200)

    def test_logout_ends_the_session(self):
        tokens = self.client.post(
            '/api/accounts/login/', {'email': 'sita@example.com', 'password': 'river-stone-42'}
        ).data['tokens']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + tokens['access'])
        self.assertEqual(self.client.post('/api/accounts/logout/', {'refresh': tokens['refresh']}).status_code, 204)
        self.assertEqual(self.client.post('/api/token/refresh/', {'refresh': tokens['refresh']}).status_code, 401)

    def test_profile_cannot_raise_permissions(self):
        self.sign_in(self.student)
        self.client.patch('/api/accounts/profile/', {'first_name': 'Sitara', 'is_staff': True, 'email': 'x@y.com'})
        self.student.refresh_from_db()
        self.assertEqual((self.student.first_name, self.student.is_staff), ('Sitara', False))
        self.assertEqual(self.student.email, 'sita@example.com')

    def test_changing_password_needs_the_old_one(self):
        self.sign_in(self.student)
        body = {'old_password': 'wrong', 'new_password': 'mountain-lake-77'}
        self.assertEqual(self.client.post('/api/accounts/password/', body).status_code, 400)
        body['old_password'] = 'river-stone-42'
        self.assertEqual(self.client.post('/api/accounts/password/', body).status_code, 204)

    def test_only_staff_can_list_people(self):
        self.sign_in(self.student)
        self.assertEqual(self.client.get('/api/accounts/users/').status_code, 403)
        self.sign_in(self.staff)
        self.assertEqual(len(self.client.get('/api/accounts/users/').data), 3)

    def test_staff_cannot_lock_themselves_out(self):
        self.sign_in(self.staff)
        self.assertEqual(self.client.delete(f'/api/accounts/users/{self.staff.pk}/').status_code, 400)

    @override_settings(GOOGLE_CLIENT_ID='client')
    @patch('accounts.views.id_token.verify_oauth2_token')
    def test_google_takes_over_an_unproven_address_safely(self, verify):
        verify.return_value = {'sub': '1', 'email': 'sita@example.com', 'email_verified': True}
        self.assertEqual(self.client.post('/api/accounts/google/', {'token': 't'}).status_code, 200)
        self.student.refresh_from_db()
        self.assertFalse(self.student.has_usable_password())
