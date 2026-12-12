from django.contrib import admin

from .models import Course, CurriculumTrack


@admin.register(CurriculumTrack)
class CurriculumTrackAdmin(admin.ModelAdmin):
    list_display = ("title", "level", "display_order", "is_published", "updated_at")
    list_filter = ("level", "is_published")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("display_order", "title")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "title",
        "track",
        "level",
        "estimated_hours",
        "display_order",
        "is_published",
    )
    list_filter = ("track", "level", "is_published")
    search_fields = ("code", "title", "description")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("display_order", "code")
