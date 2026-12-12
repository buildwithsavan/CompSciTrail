from rest_framework import serializers

from .models import FeaturedContent, HomepageContent, Region


class HomepageContentSerializer(serializers.ModelSerializer):
    """Serializer for dynamically managed homepage copy and CTAs."""

    class Meta:
        model = HomepageContent
        fields = [
            "hero_title",
            "hero_subtitle",
            "hero_cta_label",
            "hero_cta_url",
            "hero_secondary_label",
            "hero_secondary_url",
            "intro_title",
            "intro_body",
            "cs_overview_title",
            "cs_overview_body",
        ]


class RegionSerializer(serializers.ModelSerializer):
    """Serializer for regional pathway cards."""

    target_url = serializers.SerializerMethodField()

    class Meta:
        model = Region
        fields = [
            "id",
            "name",
            "slug",
            "code",
            "description",
            "target_url",
            "display_order",
        ]

    def get_target_url(self, obj: Region) -> str:
        return obj.get_resolved_url()


class FeaturedContentSerializer(serializers.ModelSerializer):
    """Serializer for featured computing highlights."""

    class Meta:
        model = FeaturedContent
        fields = [
            "id",
            "title",
            "summary",
            "category",
            "badge",
            "target_url",
            "display_order",
        ]


class PublicOverviewSerializer(serializers.Serializer):
    """Serializer for the public homepage overview payload."""

    site_name = serializers.CharField()
    tagline = serializers.CharField()
    track_count = serializers.IntegerField()
    course_count = serializers.IntegerField()
    region_count = serializers.IntegerField()
    status = serializers.CharField()
    homepage = serializers.DictField()
    regions = serializers.ListField(child=serializers.DictField())
    featured_content = serializers.ListField(child=serializers.DictField())


class CurrentUserSerializer(serializers.Serializer):
    """Serializer for the authenticated user's basic profile."""

    id = serializers.IntegerField()
    username = serializers.CharField()
    email = serializers.EmailField(allow_blank=True)
    first_name = serializers.CharField(allow_blank=True)
    last_name = serializers.CharField(allow_blank=True)
