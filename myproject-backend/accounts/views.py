from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    AdminUserSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    RegisterSerializer,
    UserSerializer,
)

User = get_user_model()


def signed_in(user, status=200):
    refresh = RefreshToken.for_user(user)
    return Response(
        {
            'user': UserSerializer(user).data,
            'tokens': {'refresh': str(refresh), 'access': str(refresh.access_token)},
        },
        status=status,
    )


class PublicView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_scope = 'auth'


class RegisterView(PublicView):
    def post(self, request):
        form = RegisterSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        return signed_in(form.save(), status=201)


class LoginView(PublicView):
    def post(self, request):
        form = LoginSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        account = User.objects.filter(email__iexact=form.validated_data['email']).first()
        user = authenticate(
            request,
            username=account.username if account else '',
            password=form.validated_data['password'],
        )
        if user is None:
            # The same answer for a wrong email and a wrong password, so nobody can test which emails exist.
            return Response({'detail': 'That email and password don’t match an account.'}, status=401)
        return signed_in(user)


class GoogleView(PublicView):
    def post(self, request):
        if not settings.GOOGLE_CLIENT_ID:
            return Response({'detail': 'Google sign-in is not set up.'}, status=503)
        try:
            info = id_token.verify_oauth2_token(
                request.data.get('token', ''), google_requests.Request(), settings.GOOGLE_CLIENT_ID
            )
        except ValueError:
            return Response({'detail': 'Google could not confirm that sign-in. Try again.'}, status=400)
        if not info.get('email_verified'):
            return Response({'detail': 'Verify your email with Google first.'}, status=400)

        email = info['email'].lower()
        user = User.objects.filter(google_id=info['sub']).first() or User.objects.filter(email__iexact=email).first()
        if user is None:
            user = User(username=email, email=email, auth_provider='google')
            user.first_name = info.get('given_name', '')
            user.last_name = info.get('family_name', '')
            user.set_unusable_password()
        elif not user.is_verified:
            # Someone may have registered this address without owning it. Google has now proved who does.
            user.set_unusable_password()
        if not user.is_active and user.pk:
            return Response({'detail': 'This account is turned off.'}, status=403)
        user.google_id = info['sub']
        user.is_verified = True
        user.save()
        return signed_in(user)


class LogoutView(APIView):
    def post(self, request):
        try:
            RefreshToken(request.data.get('refresh', '')).blacklist()
        except TokenError:
            pass  # Already expired or signed out
        return Response(status=204)


class ProfileView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        form = UserSerializer(request.user, data=request.data, partial=True)
        form.is_valid(raise_exception=True)
        form.save()
        return Response(form.data)


class PasswordView(APIView):
    throttle_scope = 'auth'

    def post(self, request):
        form = ChangePasswordSerializer(data=request.data, context={'request': request})
        form.is_valid(raise_exception=True)
        request.user.set_password(form.validated_data['new_password'])
        request.user.save(update_fields=['password'])
        return Response(status=204)


class AdminUserViewSet(
    mixins.ListModelMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet
):
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdminUser]
    http_method_names = ['get', 'patch', 'delete', 'head', 'options']

    def _is_self(self):
        return self.get_object().pk == self.request.user.pk

    def update(self, request, *args, **kwargs):
        if self._is_self():
            return Response({'detail': 'Use your profile page to change your own account.'}, status=400)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if self._is_self():
            return Response({'detail': 'You can’t delete the account you’re signed in with.'}, status=400)
        return super().destroy(request, *args, **kwargs)
