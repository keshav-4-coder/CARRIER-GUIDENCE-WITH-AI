from datetime import datetime, time, timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Booking, Mentor

OPENING_HOURS = [time(hour) for hour in range(9, 18)]
BOOK_AHEAD = timedelta(days=60)


class MentorSerializer(serializers.ModelSerializer):
    """What everyone can see. The mentor's email stays private."""

    class Meta:
        model = Mentor
        fields = [
            'id', 'full_name', 'expertise', 'category', 'short_bio', 'education', 'experience',
            'rating', 'total_sessions',
        ]


class MentorApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mentor
        fields = ['full_name', 'email', 'expertise', 'category', 'short_bio', 'education', 'experience']


class AdminMentorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mentor
        fields = [*MentorSerializer.Meta.fields, 'email', 'is_approved', 'created_at']
        read_only_fields = ['rating', 'total_sessions']


class BookingSerializer(serializers.ModelSerializer):
    mentor = serializers.PrimaryKeyRelatedField(queryset=Mentor.objects.filter(is_approved=True))
    mentor_name = serializers.CharField(source='mentor.full_name', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'mentor', 'mentor_name', 'student_name', 'student_email', 'booking_date',
            'booking_time', 'topic', 'notes', 'status', 'rating',
        ]
        read_only_fields = ['student_name', 'student_email', 'status', 'rating']
        validators = []  # The slot is checked below, with a clearer message

    def validate_booking_time(self, value):
        if value not in OPENING_HOURS:
            raise serializers.ValidationError('Pick a full hour between 9 am and 5 pm.')
        return value

    def validate(self, data):
        start = timezone.make_aware(datetime.combine(data['booking_date'], data['booking_time']))
        if start <= timezone.now():
            raise serializers.ValidationError({'booking_date': 'Pick a time that hasn’t passed yet.'})
        if data['booking_date'] > timezone.localdate() + BOOK_AHEAD:
            raise serializers.ValidationError({'booking_date': 'You can book up to 60 days ahead.'})
        return data
