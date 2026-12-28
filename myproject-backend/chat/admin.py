from django.contrib import admin

from .models import Roadmap

# Conversations are private to the student, so they are not listed here.


@admin.register(Roadmap)
class RoadmapAdmin(admin.ModelAdmin):
    list_display = ['career', 'user', 'updated_at']
    readonly_fields = ['user', 'career', 'content', 'done_steps']
