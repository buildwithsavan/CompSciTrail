from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (
    ContactMessage,
    FeaturedContent,
    Feedback,
    HomepageContent,
    Region,
)


class PublicSiteTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username="trailstudent",
            email="student@example.com",
            password="StrongTestPassword123!",
        )

    def test_homepage_renders_all_server_side_sections(self):
        response = self.client.get(reverse("public_site:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CompSciTrail")
        self.assertNotContains(response, "cst-menu-toggle")
        self.assertContains(response, "cst-drawer-open")
        self.assertContains(response, "cst-mobile-drawer")
        self.assertContains(response, "cst-drawer-theme-toggle")
        self.assertContains(response, 'href="/login/"')
        self.assertContains(response, "Sign Up")
        self.assertContains(response, "Regional Choices")
        self.assertContains(response, "Featured Computing Content")
        self.assertContains(response, "Curriculum Overview")
        self.assertContains(response, "frontend/pages/HomePage.js")

    def test_unknown_region_returns_404(self):
        response = self.client.get(
            reverse("public_site:region_detail", kwargs={"slug": "nonexistent-region"})
        )
        self.assertEqual(response.status_code, 404)

    def test_public_overview_api_uses_fallback_when_tables_empty(self):
        response = self.client.get(reverse("public_site:api_overview"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["site_name"], "CompSciTrail")
        self.assertEqual(data["status"], "ok")
        self.assertIn("hero_title", data["homepage"])
        self.assertGreaterEqual(len(data["regions"]), 1)
        self.assertGreaterEqual(len(data["featured_content"]), 1)

    def test_public_overview_api_reads_dynamic_database_records(self):
        HomepageContent.objects.create(
            hero_title="Custom Hero Title",
            hero_subtitle="Custom Subtitle",
            intro_body="Custom intro copy.",
            cs_overview_body="Custom CS overview.",
            is_active=True,
        )
        Region.objects.create(
            name="Scotland",
            slug="scotland",
            code="SCT",
            description="Scottish CS curriculum",
            display_order=1,
            is_active=True,
        )
        FeaturedContent.objects.create(
            title="Algorithms Trail",
            summary="Learn sorting and searching.",
            category="Algorithms",
            badge="Featured",
            target_url="/curriculum/",
            is_published=True,
        )

        overview_resp = self.client.get(reverse("public_site:api_overview"))
        self.assertEqual(overview_resp.status_code, 200)
        payload = overview_resp.json()
        self.assertEqual(payload["homepage"]["hero_title"], "Custom Hero Title")
        self.assertEqual(len(payload["regions"]), 1)
        self.assertEqual(payload["regions"][0]["slug"], "scotland")
        self.assertEqual(payload["featured_content"][0]["title"], "Algorithms Trail")

        regions_resp = self.client.get(reverse("public_site:api_regions"))
        self.assertEqual(regions_resp.status_code, 200)
        self.assertEqual(len(regions_resp.json()["results"]), 1)

        featured_resp = self.client.get(reverse("public_site:api_featured"))
        self.assertEqual(featured_resp.status_code, 200)
        self.assertEqual(len(featured_resp.json()["results"]), 1)

        region_page = self.client.get(
            reverse("public_site:region_detail", kwargs={"slug": "scotland"})
        )
        self.assertEqual(region_page.status_code, 200)
        self.assertContains(region_page, "Scotland")

    def test_current_user_requires_authentication(self):
        response = self.client.get(reverse("public_site:api_current_user"))
        self.assertEqual(response.status_code, 401)

    def test_jwt_login_refresh_and_me_flow(self):
        token_resp = self.client.post(
            reverse("token_obtain_pair"),
            {"username": "trailstudent", "password": "StrongTestPassword123!"},
            content_type="application/json",
        )
        self.assertEqual(token_resp.status_code, 200)
        tokens = token_resp.json()
        self.assertIn("access", tokens)
        self.assertIn("refresh", tokens)

        me_resp = self.client.get(
            reverse("public_site:api_current_user"),
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}",
        )
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.json()["username"], "trailstudent")

        refresh_resp = self.client.post(
            reverse("token_refresh"),
            {"refresh": tokens["refresh"]},
            content_type="application/json",
        )
        self.assertEqual(refresh_resp.status_code, 200)
        self.assertIn("access", refresh_resp.json())

    def test_register_validators_and_success_flow(self):
        invalid_resp = self.client.post(
            reverse("public_site:register"),
            {
                "name": "Alice123!",
                "email": "alice@yahoo.com",
                "phone_number": "12345",
                "password": "StrongPassword123!",
                "confirm_password": "MismatchPassword!",
            },
        )
        self.assertEqual(invalid_resp.status_code, 400)
        self.assertContains(invalid_resp, "Name may contain letters and spaces only", status_code=400)
        self.assertContains(invalid_resp, "Email address must end with @gmail.com.", status_code=400)
        self.assertContains(invalid_resp, "Phone number must be exactly 10 digits.", status_code=400)
        self.assertContains(invalid_resp, "Passwords do not match.", status_code=400)

        valid_resp = self.client.post(
            reverse("public_site:register"),
            {
                "name": "Alice Walker",
                "email": "alice.walker@gmail.com",
                "phone_number": "9876543210",
                "password": "StrongPassword123!",
                "confirm_password": "StrongPassword123!",
            },
        )
        self.assertRedirects(valid_resp, reverse("public_site:home"))
        User = get_user_model()
        user = User.objects.get(email="alice.walker@gmail.com")
        self.assertEqual(user.profile.phone_number, "9876543210")

    def test_login_page_gmail_validation_eye_toggle_and_register_link(self):
        get_resp = self.client.get(reverse("public_site:login"))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, "cst-auth-card__banner")
        self.assertContains(get_resp, 'data-password-eye="id_password"')
        self.assertContains(get_resp, reverse("public_site:register"))
        self.assertNotContains(get_resp, "feedback-section")

        reg_resp = self.client.get(reverse("public_site:register"))
        self.assertEqual(reg_resp.status_code, 200)
        self.assertContains(reg_resp, "cst-auth-card__banner")
        self.assertContains(reg_resp, 'data-password-eye="id_password"')
        self.assertContains(reg_resp, 'data-password-eye="id_confirm_password"')

        User = get_user_model()
        User.objects.create_user(
            username="gmailstudent",
            email="student@gmail.com",
            password="StrongTestPassword123!",
        )

        bad_email_resp = self.client.post(
            reverse("public_site:login"),
            {"email": "student@outlook.com", "password": "StrongTestPassword123!"},
        )
        self.assertEqual(bad_email_resp.status_code, 400)
        self.assertContains(bad_email_resp, "Email address must end with @gmail.com.", status_code=400)

        ok_resp = self.client.post(
            reverse("public_site:login"),
            {"email": "student@gmail.com", "password": "StrongTestPassword123!"},
        )
        self.assertRedirects(ok_resp, reverse("public_site:home"))

    def test_contact_form_rejects_past_date_and_saves_valid_submission(self):
        get_resp = self.client.get(reverse("public_site:contact"))
        self.assertEqual(get_resp.status_code, 200)
        self.assertContains(get_resp, "cst-auth-card__banner")

        yesterday = (timezone.localdate() - timedelta(days=1)).isoformat()
        today = timezone.localdate().isoformat()

        bad_resp = self.client.post(
            reverse("public_site:contact"),
            {
                "name": "Bob99",
                "email": "bob@example.com",
                "phone_number": "12345678901",
                "preferred_date": yesterday,
                "message": "Need help",
            },
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertContains(bad_resp, "Preferred date cannot be in the past.", status_code=400)
        self.assertContains(bad_resp, "Phone number must be exactly 10 digits.", status_code=400)

        ok_resp = self.client.post(
            reverse("public_site:contact"),
            {
                "name": "Bob Builder",
                "email": "bob@gmail.com",
                "phone_number": "9123456780",
                "preferred_date": today,
                "message": "Interested in Scotland CS tracks.",
            },
        )
        self.assertRedirects(ok_resp, f"{reverse('public_site:contact')}?submitted=1")
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_feedback_form_appears_only_on_homepage_and_validates(self):
        home_resp = self.client.get(reverse("public_site:home"))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, "feedback-section")
        self.assertContains(home_resp, "Submit Feedback")

        for url_name in ("public_site:contact", "public_site:login", "public_site:register"):
            other_resp = self.client.get(reverse(url_name))
            self.assertNotContains(other_resp, "feedback-section")

        curriculum_resp = self.client.get(reverse("curriculum:overview"))
        self.assertNotContains(curriculum_resp, "feedback-section")

        bad_feedback = self.client.post(
            reverse("public_site:home"),
            {
                "name": "User_1",
                "email": "user@hotmail.com",
                "phone_number": "999",
                "rating": "5",
                "message": "Great site",
            },
        )
        self.assertEqual(bad_feedback.status_code, 400)
        self.assertContains(bad_feedback, "Email address must end with @gmail.com.", status_code=400)

        ok_feedback = self.client.post(
            reverse("public_site:home"),
            {
                "name": "Jane Doe",
                "email": "janedoe@gmail.com",
                "phone_number": "9876501234",
                "rating": "5",
                "message": "Very clear curriculum roadmap.",
            },
        )
        self.assertRedirects(
            ok_feedback,
            f"{reverse('public_site:home')}?feedback=submitted#feedback-section",
        )
        self.assertEqual(Feedback.objects.count(), 1)
