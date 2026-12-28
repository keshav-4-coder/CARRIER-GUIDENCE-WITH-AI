from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from rest_framework_simplejwt.views import TokenRefreshView

from chat import mentor


def config(request):
    """What the website needs to know before anyone signs in."""
    return JsonResponse({
        'google_client_id': settings.GOOGLE_CLIENT_ID,
        'mentor_ready': mentor.ready(),
    })


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/config/', config),
    path('api/token/refresh/', TokenRefreshView.as_view()),
    path('api/accounts/', include('accounts.urls')),
    path('api/chat/', include('chat.urls')),
    path('api/', include('mentors.urls')),
    # React handles every other address. This stays last.
    re_path(r'^(?!api/|static/).*$', TemplateView.as_view(template_name='index.html')),
]
