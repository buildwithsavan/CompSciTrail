from django.urls import path

from .views import (
    CategoryListAPIView,
    CourseDetailAPIView,
    CourseDetailPageView,
    CourseListAPIView,
    CourseListPageView,
    CurriculumOverviewAPIView,
    CurriculumOverviewPageView,
)

app_name = "curriculum"

urlpatterns = [
    path("curriculum/", CurriculumOverviewPageView.as_view(), name="overview"),
    path("curriculum/courses/", CourseListPageView.as_view(), name="course_list"),
    path(
        "curriculum/courses/<slug:slug>/",
        CourseDetailPageView.as_view(),
        name="course_detail",
    ),
    path(
        "api/curriculum/categories/",
        CategoryListAPIView.as_view(),
        name="api_categories",
    ),
    path(
        "api/curriculum/overview/",
        CurriculumOverviewAPIView.as_view(),
        name="api_overview",
    ),
    path(
        "api/curriculum/courses/",
        CourseListAPIView.as_view(),
        name="api_course_list",
    ),
    path(
        "api/curriculum/courses/<slug:slug>/",
        CourseDetailAPIView.as_view(),
        name="api_course_detail",
    ),
]
