from django.db import transaction
from rest_framework import mixins, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from . import mentor
from .models import Message, Roadmap
from .serializers import MessageSerializer, RoadmapSerializer, SendSerializer


class ConversationView(APIView):
    """GET the conversation, POST a message, DELETE to start again."""

    def get_throttles(self):
        self.throttle_scope = 'mentor-chat' if self.request.method == 'POST' else None
        return super().get_throttles()

    def get(self, request):
        return Response(MessageSerializer(request.user.messages.all(), many=True).data)

    def post(self, request):
        form = SendSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        text = form.validated_data['message']

        history = [{'role': m.role, 'content': m.text} for m in request.user.messages.all()]
        history.append({'role': 'user', 'content': text})
        try:
            reply = mentor.ask(history, request.user.first_name)
        except mentor.MentorError as error:
            return Response({'detail': error.message}, status=error.status)

        # Both sides are saved together, so a failed answer never leaves half a conversation.
        roadmap = reply.roadmap.model_dump() if reply.roadmap else None
        with transaction.atomic():
            question = Message.objects.create(user=request.user, role=Message.Role.STUDENT, text=text)
            answer = Message.objects.create(
                user=request.user, role=Message.Role.MENTOR, text=reply.message, roadmap=roadmap
            )
            if roadmap:
                Roadmap.objects.update_or_create(
                    user=request.user,
                    career=roadmap['career'][:120],
                    defaults={'content': roadmap, 'done_steps': []},
                )
        return Response(MessageSerializer([question, answer], many=True).data, status=201)

    def delete(self, request):
        request.user.messages.all().delete()
        return Response(status=204)


class RoadmapViewSet(
    mixins.ListModelMixin, mixins.UpdateModelMixin, mixins.DestroyModelMixin, viewsets.GenericViewSet
):
    serializer_class = RoadmapSerializer
    http_method_names = ['get', 'patch', 'delete', 'head', 'options']

    def get_queryset(self):
        return self.request.user.roadmaps.all()
