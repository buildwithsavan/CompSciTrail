from rest_framework import serializers

from .models import Course, CurriculumTrack


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for course listing and detail endpoints."""

    track_title = serializers.CharField(source="track.title", read_only=True)
    track_slug = serializers.SlugField(source="track.slug", read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "code",
            "title",
            "slug",
            "description",
            "level",
            "estimated_hours",
            "display_order",
            "track",
            "track_title",
            "track_slug",
            "is_published",
        ]


class CurriculumTrackSerializer(serializers.ModelSerializer):
    """Serializer for curriculum overview tracks with course counts."""

    course_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = CurriculumTrack
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "level",
            "display_order",
            "course_count",
            "is_published",
        ]
