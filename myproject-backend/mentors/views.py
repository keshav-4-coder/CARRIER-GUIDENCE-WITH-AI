from datetime import date

from django.db import IntegrityError, transaction
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .emails import notify_student
from .models import Booking, Mentor
from .serializers import (
    OPENING_HOURS,
    AdminMentorSerializer,
    BookingSerializer,
    MentorApplicationSerializer,
    MentorSerializer,
)


class MentorViewSet(viewsets.ModelViewSet):
    """Anyone can browse approved mentors or apply. Only staff can change or approve them."""

    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']
    filterset_fields = ['category']
    search_fields = ['full_name', 'expertise', 'short_bio']

    def get_permissions(self):
        return [IsAdminUser() if self.action in ('partial_update', 'destroy') else AllowAny()]

    def get_queryset(self):
        mentors = Mentor.objects.all()
        return mentors if self.request.user.is_staff else mentors.filter(is_approved=True)

    def get_serializer_class(self):
        if self.request.user.is_staff:
            return AdminMentorSerializer
        return MentorApplicationSerializer if self.action == 'create' else MentorSerializer

    def perform_create(self, serializer):
        # Applications always wait for approval, whatever the request says.
        serializer.save(is_approved=False)

    @action(detail=True, permission_classes=[AllowAny])
    def slots(self, request, pk=None):
        """Free hours on ?date=YYYY-MM-DD"""
        try:
            day = date.fromisoformat(request.query_params.get('date', ''))
        except ValueError:
            return Response({'detail': 'Add a date such as ?date=2027-01-15.'}, status=400)
        taken = set(
            self.get_object().bookings.filter(booking_date=day)
            .exclude(status=Booking.Status.CANCELLED)
            .values_list('booking_time', flat=True)
        )
        return Response([hour.strftime('%H:%M') for hour in OPENING_HOURS if hour not in taken])


class BookingViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    """Students see and manage their own bookings. Staff see all of them."""

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        bookings = Booking.objects.select_related('mentor')
        return bookings if self.request.user.is_staff else bookings.filter(student=self.request.user)

    def create(self, request, *args, **kwargs):
        form = self.get_serializer(data=request.data)
        form.is_valid(raise_exception=True)
        student = request.user
        try:
            with transaction.atomic():
                booking = form.save(
                    student=student, student_name=student.get_full_name(), student_email=student.email
                )
        except IntegrityError:
            return Response({'detail': 'Someone just took that time. Pick another one.'}, status=409)
        notify_student(booking)
        return Response(self.get_serializer(booking).data, status=201)

    def _move(self, allowed, status):
        booking = self.get_object()
        if booking.status not in allowed:
            return Response({'detail': f'A {booking.status} session can’t be {status}.'}, status=400)
        booking.status = status
        booking.save(update_fields=['status', 'updated_at'])
        booking.mentor.refresh_totals()
        notify_student(booking)
        return Response(self.get_serializer(booking).data)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def confirm(self, request, pk=None):
        return self._move([Booking.Status.PENDING], Booking.Status.CONFIRMED)

    @action(detail=True, methods=['post'], permission_classes=[IsAdminUser])
    def complete(self, request, pk=None):
        return self._move([Booking.Status.CONFIRMED], Booking.Status.COMPLETED)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        return self._move([Booking.Status.PENDING, Booking.Status.CONFIRMED], Booking.Status.CANCELLED)

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        booking = self.get_object()
        rating = request.data.get('rating')
        if booking.student_id != request.user.pk or booking.status != Booking.Status.COMPLETED:
            return Response({'detail': 'You can rate your own sessions once they are completed.'}, status=400)
        if type(rating) is not int or not 1 <= rating <= 5:
            return Response({'detail': 'Give a rating from 1 to 5.'}, status=400)
        booking.rating = rating
        booking.save(update_fields=['rating', 'updated_at'])
        booking.mentor.refresh_totals()
        return Response(self.get_serializer(booking).data)
