from django.db import models


class CurriculumTrack(models.Model):
    """Represents a structured computer science learning track."""

    LEVEL_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    summary = models.TextField(blank=True)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="beginner")
    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "title"]

    def __str__(self) -> str:
        return self.title


class Course(models.Model):
    """Represents a course within a curriculum track."""

    LEVEL_CHOICES = CurriculumTrack.LEVEL_CHOICES

    track = models.ForeignKey(
        CurriculumTrack,
        on_delete=models.CASCADE,
        related_name="courses",
    )
    code = models.CharField(max_length=32, unique=True)
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=210, unique=True)
    description = models.TextField(blank=True)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default="beginner")
    estimated_hours = models.PositiveIntegerField(default=10)
    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "code"]

    def __str__(self) -> str:
        return f"{self.code}: {self.title}"
