from django.test import TestCase
from django.urls import reverse

from .models import Course, CurriculumTrack


class CurriculumTests(TestCase):
    def setUp(self):
        self.track = CurriculumTrack.objects.create(
            title="Foundations",
            slug="foundations",
            summary="Core CS fundamentals.",
            level="beginner",
            display_order=1,
            is_published=True,
        )
        self.course = Course.objects.create(
            track=self.track,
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

    def test_curriculum_overview_page_renders_tracks(self):
        response = self.client.get(reverse("curriculum:overview"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Foundations")
        self.assertNotContains(response, "Draft Course")

    def test_course_list_and_detail_pages_render_published_courses(self):
        list_resp = self.client.get(
            reverse("curriculum:course_list"),
            {"track": "foundations", "level": "beginner"},
        )
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, "CS101")
        self.assertContains(list_resp, "Introduction to Computer Science")
        self.assertNotContains(list_resp, "Draft Course")

        detail_resp = self.client.get(
            reverse("curriculum:course_detail", kwargs={"slug": self.course.slug})
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "CS101")
        self.assertContains(detail_resp, "Introduction to Computer Science")

    def test_curriculum_overview_api(self):
        response = self.client.get(reverse("curriculum:api_overview"))
        self.assertEqual(response.status_code, 200)
        results = response.json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["slug"], "foundations")
        self.assertEqual(results[0]["course_count"], 1)

    def test_course_list_api_only_returns_published_courses(self):
        response = self.client.get(reverse("curriculum:api_course_list"))
        self.assertEqual(response.status_code, 200)
        results = response.json()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["code"], "CS101")

    def test_course_detail_api(self):
        response = self.client.get(
            reverse("curriculum:api_course_detail", kwargs={"slug": self.course.slug})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["title"], "Introduction to Computer Science")
