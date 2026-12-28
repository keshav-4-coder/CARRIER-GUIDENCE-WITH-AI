from rest_framework import serializers

from .models import Message, Roadmap


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ['id', 'role', 'text', 'roadmap', 'created_at']


class SendSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=2000, error_messages={'blank': 'Write a message first.'})


class RoadmapSerializer(serializers.ModelSerializer):
    class Meta:
        model = Roadmap
        fields = ['id', 'career', 'content', 'done_steps', 'created_at', 'updated_at']
        read_only_fields = ['career', 'content']

    def validate_done_steps(self, value):
        count = len(self.instance.content.get('steps', []))
        if not isinstance(value, list) or any(type(i) is not int or not 0 <= i < count for i in value):
            raise serializers.ValidationError('That step is not in this roadmap.')
        return sorted(set(value))
