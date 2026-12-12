from django.test import TestCase
from django.urls import reverse

from apps.public_site.models import Region
from .models import Category, Course, CurriculumTrack


class CurriculumTests(TestCase):
    def setUp(self):
        self.region = Region.objects.create(
            name="Scotland",
            slug="scotland",
            code="SCT",
            description="Scottish Computing Science pathways.",
            display_order=1,
            is_active=True,
        )
        self.category = Category.objects.create(
            name="Core Computing",
            slug="core-computing",
            description="Foundational algorithms and logic.",
            display_order=1,
            is_active=True,
        )
        self.track = CurriculumTrack.objects.create(
            title="Foundations",
            slug="foundations",
            summary="Core CS fundamentals.",
            region=self.region,
            category=self.category,
            level="beginner",
            resource_url="https://example.org/foundations-guide",
            display_order=1,
            is_published=True,
        )
        self.course = Course.objects.create(
            track=self.track,
            region=self.region,
            category=self.category,
            code="CS101",
            title="Introduction to Computer Science",
            slug="intro-to-cs",
            description="Algorithms, data representation, and problem solving.",
            level="beginner",
            estimated_hours=20,
            display_order=1,
            is_published=True,
        )
        Course.objects.create(
            track=self.track,
            code="CS999",
            title="Draft Course",
            slug="draft-course",
            is_published=False,
        )

    def test_curriculum_overview_page_renders_all_sections(self):
        response = self.client.get(reverse("curriculum:overview"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Computing Science Curriculum Overview")
        self.assertContains(response, "Regional Curriculum Information")
        self.assertContains(response, "Available Curriculum Categories")
        self.assertContains(response, "Scotland")
        self.assertContains(response, "Core Computing")
        self.assertContains(response, "Foundations")
        self.assertContains(response, "Additional Curriculum Information")
        self.assertContains(response, "https://example.org/foundations-guide")
        self.assertNotContains(response, "Draft Course")

    def test_course_list_filters_and_detail_page_render_all_fields(self):
        list_resp = self.client.get(
            reverse("curriculum:course_list"),
            {
                "region": "scotland",
                "category": "core-computing",
                "track": "foundations",
                "level": "beginner",
                "q": "CS101",
            },
        )
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, "CS101")
        self.assertContains(list_resp, "Introduction to Computer Science")
        self.assertContains(list_resp, "Scotland")
        self.assertContains(list_resp, "Foundations")
        self.assertContains(list_resp, "Core Computing")
        self.assertNotContains(list_resp, "Draft Course")

        empty_resp = self.client.get(
            reverse("curriculum:course_list"),
            {"level": "advanced"},
        )
        self.assertEqual(empty_resp.status_code, 200)
        self.assertContains(empty_resp, "No courses match the current filters.")

        detail_resp = self.client.get(
            reverse("curriculum:course_detail", kwargs={"slug": self.course.slug})
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "CS101")
        self.assertContains(detail_resp, "Introduction to Computer Science")
        self.assertContains(detail_resp, "Scotland")
        self.assertContains(detail_resp, "Core Computing")

    def test_curriculum_and_category_apis(self):
        cat_resp = self.client.get(reverse("curriculum:api_categories"))
        self.assertEqual(cat_resp.status_code, 200)
        self.assertEqual(cat_resp.json()["results"][0]["slug"], "core-computing")

        response = self.client.get(
            reverse("curriculum:api_overview"),
            {"region": "scotland", "category": "core-computing"},
        )
        self.assertEqual(response.status_code, 200)
        results = response.json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["slug"], "foundations")
        self.assertEqual(results[0]["region_slug"], "scotland")
        self.assertEqual(results[0]["category_slug"], "core-computing")
        self.assertEqual(results[0]["course_count"], 1)

    def test_course_list_api_only_returns_published_courses(self):
        response = self.client.get(
            reverse("curriculum:api_course_list"),
            {"region": "scotland", "category": "core-computing"},
        )
        self.assertEqual(response.status_code, 200)
        results = response.json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["code"], "CS101")
        self.assertEqual(results[0]["region_name"], "Scotland")
        self.assertEqual(results[0]["category_name"], "Core Computing")

    def test_course_detail_api(self):
        response = self.client.get(
            reverse("curriculum:api_course_detail", kwargs={"slug": self.course.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Introduction to Computer Science")
