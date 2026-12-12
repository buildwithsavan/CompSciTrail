from django.conf import settings
from django.db import models


class HomepageContent(models.Model):
    """Stores dynamically managed homepage copy and call-to-action links."""

    hero_title = models.CharField(max_length=200)
    hero_subtitle = models.TextField()
    hero_cta_label = models.CharField(max_length=80, default="Explore Curriculum")
    hero_cta_url = models.CharField(max_length=200, default="/curriculum/")
    hero_secondary_label = models.CharField(max_length=80, default="Choose Region")
    hero_secondary_url = models.CharField(max_length=200, default="#regional-choices")
    intro_title = models.CharField(max_length=200, default="What is CompSciTrail?")
    intro_body = models.TextField()
    cs_overview_title = models.CharField(
        max_length=200,
        default="Computing Science Overview",
    )
    cs_overview_body = models.TextField()
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Homepage Content"
        verbose_name_plural = "Homepage Content"
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        return self.hero_title


class Region(models.Model):
    """Stores regional pathways displayed on the homepage."""

    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    code = models.CharField(max_length=24, blank=True)
    description = models.TextField(blank=True)
    target_url = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})" if self.code else self.name

    def get_resolved_url(self) -> str:
        return self.target_url or f"/regions/{self.slug}/"


class FeaturedContent(models.Model):
    """Stores curated featured computing highlights for the homepage."""

    title = models.CharField(max_length=180)
    summary = models.TextField()
    category = models.CharField(max_length=80, default="Computing Science")
    badge = models.CharField(max_length=60, blank=True)
    target_url = models.CharField(max_length=255, default="/curriculum/")
    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Featured Content"
        verbose_name_plural = "Featured Content"
        ordering = ["display_order", "title"]

    def __str__(self) -> str:
        return self.title


class UserProfile(models.Model):
    """Stores additional validated profile details for registered users."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    phone_number = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.user.email or self.user.username} ({self.phone_number})"


class ContactMessage(models.Model):
    """Stores validated Contact Us inquiries."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone_number = models.CharField(max_length=10)
    preferred_date = models.DateField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} — {self.preferred_date}"


class Feedback(models.Model):
    """Stores validated homepage feedback submissions."""

    RATING_CHOICES = [
        (5, "5 - Excellent"),
        (4, "4 - Very Good"),
        (3, "3 - Good"),
        (2, "2 - Fair"),
        (1, "1 - Needs Improvement"),
    ]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone_number = models.CharField(max_length=10)
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=5)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Feedback"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.rating}/5)"
