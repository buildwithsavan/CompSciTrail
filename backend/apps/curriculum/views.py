from django.db.models import Count, Q
from django.views.generic import DetailView, TemplateView
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Course, CurriculumTrack
from .serializers import CourseSerializer, CurriculumTrackSerializer


class CurriculumOverviewPageView(TemplateView):
    """Server-rendered Django view for the curriculum overview page."""

    template_name = "curriculum/overview.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["tracks"] = (
            CurriculumTrack.objects.filter(is_published=True)
            .annotate(
                course_count=Count(
                    "courses",
                    filter=Q(courses__is_published=True),
                )
            )
            .order_by("display_order", "title")
        )
        context["page_module"] = "frontend/pages/CurriculumPage.js"
        return context


class CourseListPageView(TemplateView):
    """Server-rendered Django view for the filterable course listing page."""

    template_name = "curriculum/course_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_track = self.request.GET.get("track", "").strip()
        selected_level = self.request.GET.get("level", "").strip()

        courses = (
            Course.objects.select_related("track")
            .filter(is_published=True, track__is_published=True)
            .order_by("display_order", "code")
        )
        if selected_track:
            courses = courses.filter(track__slug=selected_track)
        if selected_level:
            courses = courses.filter(level=selected_level)

        context.update(
            {
                "courses": courses,
                "tracks": CurriculumTrack.objects.filter(is_published=True).order_by(
                    "display_order", "title"
                ),
                "level_choices": Course.LEVEL_CHOICES,
                "selected_track": selected_track,
                "selected_level": selected_level,
                "page_module": "frontend/pages/CurriculumPage.js",
            }
        )
        return context


class CourseDetailPageView(DetailView):
    """Server-rendered Django view for a single published course."""

    template_name = "curriculum/course_detail.html"
    context_object_name = "course"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Course.objects.select_related("track").filter(
            is_published=True,
            track__is_published=True,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_module"] = "frontend/pages/CurriculumPage.js"
        return context


class CurriculumOverviewAPIView(generics.ListAPIView):
    """List published curriculum tracks with published course counts."""

    serializer_class = CurriculumTrackSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            CurriculumTrack.objects.filter(is_published=True)
            .annotate(
                course_count=Count(
                    "courses",
                    filter=Q(courses__is_published=True),
                )
            )
            .order_by("display_order", "title")
        )


class CourseListAPIView(generics.ListAPIView):
    """List published courses with optional track and level filters."""

    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            Course.objects.select_related("track")
            .filter(is_published=True, track__is_published=True)
            .order_by("display_order", "code")
        )
        track_slug = self.request.query_params.get("track")
        level = self.request.query_params.get("level")
        if track_slug:
            queryset = queryset.filter(track__slug=track_slug)
        if level:
            queryset = queryset.filter(level=level)
        return queryset


class CourseDetailAPIView(generics.RetrieveAPIView):
    """Retrieve a single published course by slug."""

    serializer_class = CourseSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return Course.objects.select_related("track").filter(
            is_published=True,
            track__is_published=True,
        )
