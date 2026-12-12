from django.urls import path

from .views import CurrentUserAPIView, HomePageView, PublicOverviewAPIView

app_name = "public_site"

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
    path("api/public/overview/", PublicOverviewAPIView.as_view(), name="api_overview"),
    path("api/auth/me/", CurrentUserAPIView.as_view(), name="api_current_user"),
]
