from django.views.generic import TemplateView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.curriculum.models import Course, CurriculumTrack
from .serializers import CurrentUserSerializer, PublicOverviewSerializer


class HomePageView(TemplateView):
    """Render the public homepage shell."""

    template_name = "index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "CompSciTrail — Computer Science Learning Trail"
        context["page_module"] = "frontend/pages/HomePage.js"
        return context


class PublicOverviewAPIView(APIView):
    """Public API endpoint providing homepage metadata and summary counts."""

    permission_classes = [AllowAny]

    def get(self, request):
        payload = {
            "site_name": "CompSciTrail",
            "tagline": "Structured Computer Science curriculum, tracks, and courses.",
            "track_count": CurriculumTrack.objects.filter(is_published=True).count(),
            "course_count": Course.objects.filter(is_published=True).count(),
            "status": "ok",
        }
        serializer = PublicOverviewSerializer(payload)
        return Response(serializer.data)


class CurrentUserAPIView(APIView):
    """Authenticated endpoint returning the current user's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = CurrentUserSerializer(request.user)
        return Response(serializer.data)
