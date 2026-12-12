from django.contrib import admin

from .models import Category, Course, CurriculumTrack


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("display_order", "name")


@admin.register(CurriculumTrack)
class CurriculumTrackAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "region",
        "category",
        "level",
        "display_order",
        "is_published",
        "updated_at",
    )
    list_filter = ("region", "category", "level", "is_published")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("display_order", "title")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "title",
        "track",
        "region",
        "category",
        "level",
        "estimated_hours",
        "display_order",
        "is_published",
    )
    list_filter = ("track", "region", "category", "level", "is_published")
    search_fields = ("code", "title", "description")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("display_order", "code")
