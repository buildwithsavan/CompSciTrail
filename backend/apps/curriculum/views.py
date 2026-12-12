from django.db.models import Count, Q
from django.views.generic import TemplateView
from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Course, CurriculumTrack
from .serializers import CourseSerializer, CurriculumTrackSerializer


class CurriculumOverviewPageView(TemplateView):
    """Render the curriculum overview page shell."""

    template_name = "index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Curriculum Overview — CompSciTrail"
        context["page_module"] = "frontend/pages/CurriculumPage.js"
        return context


class CourseListPageView(TemplateView):
    """Render the course listing page shell."""

    template_name = "index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Courses — CompSciTrail"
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
