from django.db.models import Count, Q
from django.views.generic import DetailView, TemplateView
from rest_framework import generics
from rest_framework.permissions import AllowAny

from apps.public_site.models import Region
from apps.public_site.views import DEFAULT_REGIONS
from .models import Category, Course, CurriculumTrack
from .serializers import (
    CategorySerializer,
    CourseSerializer,
    CurriculumTrackSerializer,
)

DEFAULT_CATEGORIES = [
    {
        "name": "Core Computing",
        "slug": "core-computing",
        "description": "Foundational computational thinking, logic, and problem solving.",
        "track_count": 0,
        "course_count": 0,
    },
    {
        "name": "Programming & Algorithms",
        "slug": "programming-algorithms",
        "description": "Structured coding, data structures, and algorithm design.",
        "track_count": 0,
        "course_count": 0,
    },
    {
        "name": "Systems & Networks",
        "slug": "systems-networks",
        "description": "Computer architecture, operating systems, databases, and networking.",
        "track_count": 0,
        "course_count": 0,
    },
]


def _get_regions_for_curriculum():
    db_regions = list(
        Region.objects.filter(is_active=True)
        .annotate(
            track_count=Count(
                "curriculum_tracks",
                filter=Q(curriculum_tracks__is_published=True),
                distinct=True,
            ),
            course_count=Count(
                "courses",
                filter=Q(courses__is_published=True),
                distinct=True,
            ),
        )
        .order_by("display_order", "name")
    )
    if db_regions:
        return [
            {
                "name": region.name,
                "slug": region.slug,
                "code": region.code,
                "description": region.description,
                "target_url": region.get_resolved_url(),
                "track_count": region.track_count,
                "course_count": region.course_count,
            }
            for region in db_regions
        ]
    return [
        {
            **item,
            "track_count": 0,
            "course_count": 0,
        }
        for item in DEFAULT_REGIONS
    ]


def _get_categories_for_curriculum():
    db_categories = list(
        Category.objects.filter(is_active=True)
        .annotate(
            track_count=Count(
                "curriculum_tracks",
                filter=Q(curriculum_tracks__is_published=True),
                distinct=True,
            ),
            course_count=Count(
                "courses",
                filter=Q(courses__is_published=True),
                distinct=True,
            ),
        )
        .order_by("display_order", "name")
    )
    if db_categories:
        return [
            {
                "name": cat.name,
                "slug": cat.slug,
                "description": cat.description,
                "track_count": cat.track_count,
                "course_count": cat.course_count,
            }
            for cat in db_categories
        ]
    return list(DEFAULT_CATEGORIES)


class CurriculumOverviewPageView(TemplateView):
    """Server-rendered Django view for the 6-section curriculum overview page."""

    template_name = "curriculum/overview.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_region = self.request.GET.get("region", "").strip()
        selected_category = self.request.GET.get("category", "").strip()

        tracks_qs = (
            CurriculumTrack.objects.select_related("region", "category")
            .filter(is_published=True)
            .annotate(
                course_count=Count(
                    "courses",
                    filter=Q(courses__is_published=True),
                )
            )
            .order_by("display_order", "title")
        )
        if selected_region:
            tracks_qs = tracks_qs.filter(region__slug=selected_region)
        if selected_category:
            tracks_qs = tracks_qs.filter(category__slug=selected_category)

        tracks = list(tracks_qs)
        regions = _get_regions_for_curriculum()
        categories = _get_categories_for_curriculum()
        additional_resources = [track for track in tracks if track.resource_url]

        context.update(
            {
                "tracks": tracks,
                "regions": regions,
                "categories": categories,
                "additional_resources": additional_resources,
                "selected_region": selected_region,
                "selected_category": selected_category,
                "total_tracks": CurriculumTrack.objects.filter(is_published=True).count(),
                "total_courses": Course.objects.filter(
                    is_published=True, track__is_published=True
                ).count(),
                "total_regions": len(regions),
                "total_categories": len(categories),
                "page_module": "frontend/pages/CurriculumPage.js",
            }
        )
        return context


class CourseListPageView(TemplateView):
    """Server-rendered Django view for the filterable course listing page."""

    template_name = "curriculum/course_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_region = self.request.GET.get("region", "").strip()
        selected_track = self.request.GET.get("track", "").strip()
        selected_category = self.request.GET.get("category", "").strip()
        selected_level = self.request.GET.get("level", "").strip()
        search_query = self.request.GET.get("q", "").strip()

        courses = (
            Course.objects.select_related(
                "track",
                "region",
                "category",
                "track__region",
                "track__category",
            )
            .filter(is_published=True, track__is_published=True)
            .order_by("display_order", "code")
        )
        if selected_region:
            courses = courses.filter(
                Q(region__slug=selected_region)
                | Q(region__isnull=True, track__region__slug=selected_region)
            )
        if selected_track:
            courses = courses.filter(track__slug=selected_track)
        if selected_category:
            courses = courses.filter(
                Q(category__slug=selected_category)
                | Q(category__isnull=True, track__category__slug=selected_category)
            )
        if selected_level:
            courses = courses.filter(level=selected_level)
        if search_query:
            courses = courses.filter(
                Q(code__icontains=search_query)
                | Q(title__icontains=search_query)
                | Q(description__icontains=search_query)
            )

        context.update(
            {
                "courses": courses,
                "regions": Region.objects.filter(is_active=True).order_by("display_order", "name"),
                "tracks": CurriculumTrack.objects.filter(is_published=True).order_by(
                    "display_order", "title"
                ),
                "categories": Category.objects.filter(is_active=True).order_by(
                    "display_order", "name"
                ),
                "level_choices": Course.LEVEL_CHOICES,
                "selected_region": selected_region,
                "selected_track": selected_track,
                "selected_category": selected_category,
                "selected_level": selected_level,
                "search_query": search_query,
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
        return Course.objects.select_related(
            "track",
            "region",
            "category",
            "track__region",
            "track__category",
        ).filter(
            is_published=True,
            track__is_published=True,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_module"] = "frontend/pages/CurriculumPage.js"
        return context


class CategoryListAPIView(generics.ListAPIView):
    """List active curriculum/course categories."""

    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Category.objects.filter(is_active=True).order_by("display_order", "name")


class CurriculumOverviewAPIView(generics.ListAPIView):
    """List published curriculum tracks with published course counts."""

    serializer_class = CurriculumTrackSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            CurriculumTrack.objects.select_related("region", "category")
            .filter(is_published=True)
            .annotate(
                course_count=Count(
                    "courses",
                    filter=Q(courses__is_published=True),
                )
            )
            .order_by("display_order", "title")
        )
        region_slug = self.request.query_params.get("region")
        category_slug = self.request.query_params.get("category")
        if region_slug:
            queryset = queryset.filter(region__slug=region_slug)
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset


class CourseListAPIView(generics.ListAPIView):
    """List published courses with optional region, track, category, and level filters."""

    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            Course.objects.select_related(
                "track",
                "region",
                "category",
                "track__region",
                "track__category",
            )
            .filter(is_published=True, track__is_published=True)
            .order_by("display_order", "code")
        )
        region_slug = self.request.query_params.get("region")
        track_slug = self.request.query_params.get("track")
        category_slug = self.request.query_params.get("category")
        level = self.request.query_params.get("level")

        if region_slug:
            queryset = queryset.filter(
                Q(region__slug=region_slug)
                | Q(region__isnull=True, track__region__slug=region_slug)
            )
        if track_slug:
            queryset = queryset.filter(track__slug=track_slug)
        if category_slug:
            queryset = queryset.filter(
                Q(category__slug=category_slug)
                | Q(category__isnull=True, track__category__slug=category_slug)
            )
        if level:
            queryset = queryset.filter(level=level)
        return queryset


class CourseDetailAPIView(generics.RetrieveAPIView):
    """Retrieve a single published course by slug."""

    serializer_class = CourseSerializer
    permission_classes = [AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        return Course.objects.select_related(
            "track",
            "region",
            "category",
            "track__region",
            "track__category",
        ).filter(
            is_published=True,
            track__is_published=True,
        )
