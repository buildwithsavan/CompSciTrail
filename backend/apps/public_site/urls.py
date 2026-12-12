from django.urls import path

from .views import (
    ContactPageView,
    CurrentUserAPIView,
    FeaturedContentListAPIView,
    HomePageView,
    LoginPageView,
    LogoutView,
    PublicOverviewAPIView,
    RegionDetailPageView,
    RegionListAPIView,
    RegisterPageView,
)

app_name = "public_site"

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
    path("login/", LoginPageView.as_view(), name="login"),
    path("register/", RegisterPageView.as_view(), name="register"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("contact/", ContactPageView.as_view(), name="contact"),
    path("regions/<slug:slug>/", RegionDetailPageView.as_view(), name="region_detail"),
    path("api/public/overview/", PublicOverviewAPIView.as_view(), name="api_overview"),
    path("api/public/regions/", RegionListAPIView.as_view(), name="api_regions"),
    path(
        "api/public/featured/",
        FeaturedContentListAPIView.as_view(),
        name="api_featured",
    ),
    path("api/auth/me/", CurrentUserAPIView.as_view(), name="api_current_user"),
]
