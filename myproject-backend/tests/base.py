from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework.test import APITestCase

User = get_user_model()


class Case(APITestCase):
    def setUp(self):
        cache.clear()  # Rate limits are kept in the cache
        self.student = self.person('sita@example.com', 'Sita')
        self.other = self.person('ram@example.com', 'Ram')
        self.staff = self.person('staff@example.com', 'Staff', is_staff=True)

    def person(self, email, name, **extra):
        return User.objects.create_user(
            username=email, email=email, password='river-stone-42', first_name=name, **extra
        )

    def sign_in(self, user):
        self.client.force_authenticate(user)
