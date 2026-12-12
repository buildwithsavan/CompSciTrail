from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import TemplateView
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.curriculum.models import Course, CurriculumTrack
from .forms import ContactForm, FeedbackForm, LoginForm, RegisterForm
from .models import FeaturedContent, HomepageContent, Region
from .serializers import (
    CurrentUserSerializer,
    FeaturedContentSerializer,
    HomepageContentSerializer,
    PublicOverviewSerializer,
    RegionSerializer,
)

DEFAULT_HOMEPAGE = {
    "hero_title": "Chart Your Computer Science Trail",
    "hero_subtitle": (
        "CompSciTrail connects regional Computing Science pathways, structured "
        "curriculum tracks, and practical courses in one clear guide."
    ),
    "hero_cta_label": "Explore Curriculum",
    "hero_cta_url": "/curriculum/",
    "hero_secondary_label": "Choose Region",
    "hero_secondary_url": "#regional-choices",
    "intro_title": "Introducing CompSciTrail",
    "intro_body": (
        "CompSciTrail helps learners, teachers, and self-paced students navigate "
        "Computing Science step by step with transparent track overviews and course maps."
    ),
    "cs_overview_title": "Computing Science Overview",
    "cs_overview_body": (
        "Build strong foundations across algorithms, programming, computer systems, "
        "databases, and software design through progressive curriculum milestones."
    ),
}

DEFAULT_REGIONS = [
    {
        "id": None,
        "name": "Scotland",
        "slug": "scotland",
        "code": "SCT",
        "description": "Computing Science pathways aligned with Scottish curriculum levels.",
        "target_url": "/regions/scotland/",
        "display_order": 1,
    },
    {
        "id": None,
        "name": "England",
        "slug": "england",
        "code": "ENG",
        "description": "Key Stage, GCSE, and A-Level Computing Science learning trails.",
        "target_url": "/regions/england/",
        "display_order": 2,
    },
    {
        "id": None,
        "name": "International",
        "slug": "international",
        "code": "INTL",
        "description": "Global Computing Science foundations and open-access course tracks.",
        "target_url": "/regions/international/",
        "display_order": 3,
    },
]

DEFAULT_FEATURED_CONTENT = [
    {
        "id": None,
        "title": "Computational Thinking & Algorithms",
        "summary": "Break down problems with decomposition, pattern recognition, and algorithm design.",
        "category": "Core Computing",
        "badge": "Foundations",
        "target_url": "/curriculum/",
        "display_order": 1,
    },
    {
        "id": None,
        "title": "Programming & Data Structures",
        "summary": "Develop clean problem-solving skills with lists, trees, graphs, and modular code.",
        "category": "Software Development",
        "badge": "Track",
        "target_url": "/curriculum/courses/",
        "display_order": 2,
    },
    {
        "id": None,
        "title": "Systems, Networks & Architecture",
        "summary": "Understand how hardware, operating systems, and web protocols work together.",
        "category": "Systems",
        "badge": "Intermediate",
        "target_url": "/curriculum/courses/",
        "display_order": 3,
    },
]


DEFAULT_CS_PILLARS = [
    {
        "tag": "01",
        "title": "Computational Thinking",
        "summary": "Decompose complex problems into clear, reusable algorithmic steps.",
    },
    {
        "tag": "02",
        "title": "Programming & Data",
        "summary": "Write structured code and choose effective data representations.",
    },
    {
        "tag": "03",
        "title": "Systems & Architecture",
        "summary": "Explore processors, memory, operating systems, and logic.",
    },
    {
        "tag": "04",
        "title": "Networks & Security",
        "summary": "Understand protocols, distributed systems, and defensive engineering.",
    },
]

DEFAULT_STRIP_TOPICS = [
    "Algorithms",
    "Data Structures",
    "Systems Architecture",
    "Software Engineering",
    "Databases",
    "Networks",
]


def _get_homepage_payload() -> dict:
    active_content = HomepageContent.objects.filter(is_active=True).first()
    if active_content:
        return HomepageContentSerializer(active_content).data
    return dict(DEFAULT_HOMEPAGE)


def _get_regions_payload() -> list[dict]:
    regions = Region.objects.filter(is_active=True).order_by("display_order", "name")
    if regions.exists():
        return RegionSerializer(regions, many=True).data
    return list(DEFAULT_REGIONS)


def _get_featured_payload() -> list[dict]:
    featured = FeaturedContent.objects.filter(is_published=True).order_by(
        "display_order", "title"
    )
    if featured.exists():
        return FeaturedContentSerializer(featured, many=True).data
    return list(DEFAULT_FEATURED_CONTENT)


class HomePageView(TemplateView):
    """Server-rendered Django homepage view with homepage-only feedback form."""

    template_name = "public_site/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        regions_payload = _get_regions_payload()
        published_tracks = list(
            CurriculumTrack.objects.filter(is_published=True)
            .annotate(
                course_count=Count(
                    "courses",
                    filter=Q(courses__is_published=True),
                )
            )
            .order_by("display_order", "title")[:6]
        )
        published_courses = list(
            Course.objects.select_related("track")
            .filter(is_published=True, track__is_published=True)
            .order_by("display_order", "code")[:4]
        )

        if published_tracks:
            strip_items = [track.title for track in published_tracks]
            cs_pillars = [
                {
                    "tag": f"{idx:02d}",
                    "title": track.title,
                    "summary": track.summary or f"{track.get_level_display()} computing pathway.",
                }
                for idx, track in enumerate(published_tracks[:4], start=1)
            ]
        else:
            strip_items = list(DEFAULT_STRIP_TOPICS)
            cs_pillars = list(DEFAULT_CS_PILLARS)

        context.update(
            {
                "homepage": _get_homepage_payload(),
                "regions": regions_payload,
                "featured_content": _get_featured_payload(),
                "tracks": published_tracks,
                "courses": published_courses,
                "strip_items": strip_items,
                "cs_pillars": cs_pillars,
                "track_count": CurriculumTrack.objects.filter(is_published=True).count(),
                "course_count": Course.objects.filter(is_published=True).count(),
                "region_count": len(regions_payload),
                "feedback_form": kwargs.get("feedback_form") or FeedbackForm(),
                "feedback_submitted": self.request.GET.get("feedback") == "submitted",
                "page_module": "frontend/pages/HomePage.js",
            }
        )
        return context

    def post(self, request, *args, **kwargs):
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(f"{reverse('public_site:home')}?feedback=submitted#feedback-section")
        context = self.get_context_data(feedback_form=form)
        return self.render_to_response(context, status=400)


class LoginPageView(TemplateView):
    """Split-card login page authenticating with Gmail address and password."""

    template_name = "public_site/login.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("public_site:home")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = kwargs.get("form") or LoginForm(request=self.request)
        context["next_url"] = self.request.GET.get("next", "") or self.request.POST.get("next", "")
        context["page_module"] = "frontend/pages/HomePage.js"
        return context

    def post(self, request, *args, **kwargs):
        form = LoginForm(request=request, data=request.POST)
        if form.is_valid():
            auth_login(request, form.get_user())
            next_url = request.POST.get("next", "")
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}
            ):
                return redirect(next_url)
            return redirect("public_site:home")
        return self.render_to_response(self.get_context_data(form=form), status=400)


class RegisterPageView(TemplateView):
    """Split-card registration page for new CompSciTrail users."""

    template_name = "public_site/register.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("public_site:home")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = kwargs.get("form") or RegisterForm()
        context["page_module"] = "frontend/pages/HomePage.js"
        return context

    def post(self, request, *args, **kwargs):
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect("public_site:home")
        return self.render_to_response(self.get_context_data(form=form), status=400)


class LogoutView(View):
    """Log out the current session user."""

    def post(self, request, *args, **kwargs):
        auth_logout(request)
        return redirect("public_site:home")


class ContactPageView(TemplateView):
    """Split-card Contact Us page with validated fields."""

    template_name = "public_site/contact.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = kwargs.get("form") or ContactForm()
        context["submitted"] = self.request.GET.get("submitted") == "1"
        context["page_module"] = "frontend/pages/HomePage.js"
        return context

    def post(self, request, *args, **kwargs):
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(f"{reverse('public_site:contact')}?submitted=1")
        return self.render_to_response(self.get_context_data(form=form), status=400)


class RegionDetailPageView(TemplateView):
    """Server-rendered regional pathway detail page."""

    template_name = "public_site/region_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        region_slug = kwargs.get("slug", "")
        region_obj = Region.objects.filter(slug=region_slug, is_active=True).first()

        if region_obj:
            region_data = RegionSerializer(region_obj).data
        else:
            region_data = next(
                (item for item in DEFAULT_REGIONS if item["slug"] == region_slug),
                None,
            )
            if not region_data:
                raise Http404("Region not found.")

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
        if region_obj:
            regional_tracks = tracks_qs.filter(region=region_obj)
            tracks = regional_tracks if regional_tracks.exists() else tracks_qs
        else:
            tracks = tracks_qs

        context.update(
            {
                "region": region_data,
                "tracks": tracks,
                "page_module": "frontend/pages/CurriculumPage.js",
            }
        )
        return context


class PublicOverviewAPIView(APIView):
    """Public API endpoint providing homepage sections, regions, featured items, and counts."""

    permission_classes = [AllowAny]

    def get(self, request):
        regions_payload = _get_regions_payload()
        payload = {
            "site_name": "CompSciTrail",
            "tagline": "Structured Computer Science curriculum, regional trails, and courses.",
            "track_count": CurriculumTrack.objects.filter(is_published=True).count(),
            "course_count": Course.objects.filter(is_published=True).count(),
            "region_count": len(regions_payload),
            "status": "ok",
            "homepage": _get_homepage_payload(),
            "regions": regions_payload,
            "featured_content": _get_featured_payload(),
        }
        serializer = PublicOverviewSerializer(payload)
        return Response(serializer.data)


class RegionListAPIView(generics.ListAPIView):
    """List active regional pathways."""

    serializer_class = RegionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Region.objects.filter(is_active=True).order_by("display_order", "name")


class FeaturedContentListAPIView(generics.ListAPIView):
    """List published featured computing highlights."""

    serializer_class = FeaturedContentSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return FeaturedContent.objects.filter(is_published=True).order_by(
            "display_order", "title"
        )


class CurrentUserAPIView(APIView):
    """Authenticated endpoint returning the current user's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = CurrentUserSerializer(request.user)
        return Response(serializer.data)
