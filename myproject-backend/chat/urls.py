from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import ConversationView, RoadmapViewSet

router = SimpleRouter()
router.register('roadmaps', RoadmapViewSet, basename='roadmap')

urlpatterns = [path('', ConversationView.as_view()), path('', include(router.urls))]
