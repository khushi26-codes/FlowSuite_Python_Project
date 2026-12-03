from django.test import TestCase
from rest_framework.test import APIClient
from .models import User, Organization, Membership, Plan, Subscription, Project

class AuthAndTenantTests(TestCase):
    def setUp(self):
        self.client = APIClient()
    def register(self, email, org):
        return self.client.post("/api/auth/register/", {"name":"Test User","email":email,
            "password":"VerySafePass123!","organization_name":org}, format="json")
    def test_registration_creates_owner_org_and_tokens(self):
        response = self.register("one@example.com","Org One")
        self.assertEqual(response.status_code,201)
        user = User.objects.get(email="one@example.com")
        self.assertEqual(user.membership.role,"OWNER")
        self.assertTrue(response.data.get("access"))
    def test_users_cannot_read_other_organization_projects(self):
        self.register("one@example.com","Org One")
        token1 = self.client.post("/api/auth/login/", {"email":"one@example.com","password":"VerySafePass123!"}, format="json").data["access"]
        org1 = User.objects.get(email="one@example.com").membership.organization
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token1}")
        self.client.post("/api/projects/", {"name":"Private project"}, format="json")
        self.client.credentials()
        self.register("two@example.com","Org Two")
        token2 = self.client.post("/api/auth/login/", {"email":"two@example.com","password":"VerySafePass123!"}, format="json").data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token2}")
        response = self.client.get("/api/projects/")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.data["count"],0)
