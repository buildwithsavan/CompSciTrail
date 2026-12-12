from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PublicSiteTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username="trailstudent",
            email="student@example.com",
            password="StrongTestPassword123!",
        )

    def test_homepage_renders_successfully(self):
        response = self.client.get(reverse("public_site:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CompSciTrail")

    def test_public_overview_api_returns_summary(self):
        response = self.client.get(reverse("public_site:api_overview"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["site_name"], "CompSciTrail")
        self.assertEqual(response.json()["status"], "ok")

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
