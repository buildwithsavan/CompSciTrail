from rest_framework import serializers


class PublicOverviewSerializer(serializers.Serializer):
    """Serializer for public homepage overview payload."""

    site_name = serializers.CharField()
    tagline = serializers.CharField()
    track_count = serializers.IntegerField()
    course_count = serializers.IntegerField()
    status = serializers.CharField()


class CurrentUserSerializer(serializers.Serializer):
    """Serializer for the authenticated user's basic profile."""

    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField(allow_blank=True)
    first_name = serializers.CharField(allow_blank=True)
    last_name = serializers.CharField(allow_blank=True)
