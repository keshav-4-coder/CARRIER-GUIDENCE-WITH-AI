from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name', 'phone', 'date_of_birth',
            'bio', 'auth_provider', 'is_staff', 'is_active', 'created_at',
        ]
        read_only_fields = ['id', 'email', 'auth_provider', 'is_staff', 'is_active', 'created_at']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'password', 'first_name', 'last_name']
        extra_kwargs = {'first_name': {'required': True, 'allow_blank': False}, 'email': {'validators': []}}

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('There is already an account with this email. Sign in instead.')
        return value

    def validate(self, data):
        candidate = User(email=data['email'], first_name=data['first_name'], last_name=data.get('last_name', ''))
        try:
            validate_password(data['password'], candidate)
        except DjangoValidationError as error:
            raise serializers.ValidationError({'password': error.messages}) from error
        return data

    def create(self, data):
        return User.objects.create_user(username=data['email'], **data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField()
    new_password = serializers.CharField()

    def validate_old_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('That is not your current password.')
        return value

    def validate_new_password(self, value):
        try:
            validate_password(value, self.context['request'].user)
        except DjangoValidationError as error:
            raise serializers.ValidationError(error.messages) from error
        return value


class AdminUserSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        read_only_fields = ['id', 'email', 'auth_provider', 'is_staff', 'created_at']
