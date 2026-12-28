from rest_framework.routers import SimpleRouter

from .views import BookingViewSet, MentorViewSet

router = SimpleRouter()
router.register('mentors', MentorViewSet, basename='mentor')
router.register('bookings', BookingViewSet, basename='booking')

urlpatterns = router.urls
