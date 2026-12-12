from rest_framework import serializers

from .models import Category, Course, CurriculumTrack


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for curriculum and course classification categories."""

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "display_order"]


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for course listing and detail endpoints."""

    track_title = serializers.CharField(source="track.title", read_only=True)
    track_slug = serializers.SlugField(source="track.slug", read_only=True)
    region_name = serializers.SerializerMethodField()
    region_slug = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    category_slug = serializers.SerializerMethodField()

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
            "region",
            "region_name",
            "region_slug",
            "category",
            "category_name",
            "category_slug",
            "is_published",
        ]

    def get_region_name(self, obj: Course):
        region = obj.get_effective_region()
        return region.name if region else None

    def get_region_slug(self, obj: Course):
        region = obj.get_effective_region()
        return region.slug if region else None

    def get_category_name(self, obj: Course):
        category = obj.get_effective_category()
        return category.name if category else None

    def get_category_slug(self, obj: Course):
        category = obj.get_effective_category()
        return category.slug if category else None


class CurriculumTrackSerializer(serializers.ModelSerializer):
    """Serializer for curriculum overview tracks with region, category, and course counts."""

    course_count = serializers.IntegerField(read_only=True)
    region_name = serializers.CharField(source="region.name", read_only=True, default=None)
    region_slug = serializers.SlugField(source="region.slug", read_only=True, default=None)
    category_name = serializers.CharField(source="category.name", read_only=True, default=None)
    category_slug = serializers.SlugField(source="category.slug", read_only=True, default=None)

    class Meta:
        model = CurriculumTrack
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "level",
            "region",
            "region_name",
            "region_slug",
            "category",
            "category_name",
            "category_slug",
            "resource_url",
            "display_order",
            "course_count",
            "is_published",
        ]
