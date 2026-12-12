from django.contrib import admin

from .models import (
    ContactMessage,
    FeaturedContent,
    Feedback,
    HomepageContent,
    Region,
    UserProfile,
)


@admin.register(HomepageContent)
class HomepageContentAdmin(admin.ModelAdmin):
    list_display = ("hero_title", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("hero_title", "intro_title", "cs_overview_title")


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "slug", "display_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "code", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("display_order", "name")


@admin.register(FeaturedContent)
class FeaturedContentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "badge", "display_order", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("title", "summary", "category")
    ordering = ("display_order", "title")


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone_number", "created_at")
    search_fields = ("user__username", "user__email", "phone_number")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone_number", "preferred_date", "created_at")
    list_filter = ("preferred_date",)
    search_fields = ("name", "email", "phone_number", "message")


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone_number", "rating", "created_at")
    list_filter = ("rating",)
    search_fields = ("name", "email", "message")
