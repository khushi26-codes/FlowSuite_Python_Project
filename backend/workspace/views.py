from django.db import transaction
from django.db.models import Q
from django.contrib.auth import authenticate
from rest_framework import generics, status, viewsets
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Project, Task, Customer, Plan, AuditLog, Subscription
from .serializers import RegisterSerializer, UserSerializer, ProjectSerializer, TaskSerializer, CustomerSerializer, PlanSerializer, AuditLogSerializer
from .permissions import RolePermission

class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({"user":UserSerializer(user).data,"access":str(refresh.access_token),"refresh":str(refresh)}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        email = str(request.data.get("email","")).lower()
        password = request.data.get("password","")
        user = authenticate(request, username=email, password=password)
        if not user:
            return Response({"error":{"code":"INVALID_CREDENTIALS","message":"Email or password is incorrect."}}, status=401)
        refresh = RefreshToken.for_user(user)
        return Response({"user":UserSerializer(user).data,"access":str(refresh.access_token),"refresh":str(refresh)})

class MeView(APIView):
    def get(self, request):
        m = request.user.membership
        return Response({"user":UserSerializer(request.user).data,"organization":{"id":str(m.organization_id),"name":m.organization.name},"role":m.role})

class ScopedModelViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ()
    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.membership.organization)
    def log_action(self, action, obj):
        AuditLog.objects.create(organization=self.request.user.membership.organization, actor=self.request.user,
            action=action, target_type=obj.__class__.__name__, target_id=str(obj.pk))

class ProjectViewSet(ScopedModelViewSet):
    serializer_class = ProjectSerializer
    def get_queryset(self):
        org = self.request.user.membership.organization
        qs = Project.objects.filter(organization=org)
        if self.request.user.membership.role == "MEMBER":
            qs = qs.filter(tasks__assignee=self.request.user).distinct()
        return qs.order_by("-created_at")
    def perform_create(self, serializer):
        org = self.request.user.membership.organization
        sub = org.subscription
        count = Project.objects.filter(organization=org, status="ACTIVE").count()
        if sub.plan.project_limit is not None and count >= sub.plan.project_limit:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"code":"PROJECT_LIMIT_REACHED","message":f"{sub.plan.name} plan allows {sub.plan.project_limit} projects. Upgrade your plan to add more."})
        obj = serializer.save(organization=org, created_by=self.request.user)
        self.log_action("PROJECT_CREATED", obj)
    def perform_update(self, serializer):
        obj = serializer.save(); self.log_action("PROJECT_UPDATED", obj)
    def perform_destroy(self, instance):
        instance.status = "ARCHIVED"; instance.save(update_fields=["status"]); self.log_action("PROJECT_ARCHIVED", instance)

class TaskViewSet(ScopedModelViewSet):
    serializer_class = TaskSerializer
    def get_queryset(self):
        org = self.request.user.membership.organization
        qs = Task.objects.filter(organization=org).select_related("project","assignee")
        if self.request.user.membership.role == "MEMBER": qs = qs.filter(assignee=self.request.user)
        return qs.order_by("-created_at")
    def perform_create(self, serializer):
        if self.request.user.membership.role not in ("OWNER","ADMIN","MANAGER"):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Owners, Admins, and Managers can create tasks.")
        project = serializer.validated_data["project"]
        obj = serializer.save(organization=self.request.user.membership.organization)
        self.log_action("TASK_CREATED", obj)
    def perform_update(self, serializer):
        obj = serializer.save(); self.log_action("TASK_UPDATED", obj)
    def perform_destroy(self, instance):
        self.log_action("TASK_DELETED", instance); instance.delete()

class CustomerViewSet(ScopedModelViewSet):
    serializer_class = CustomerSerializer
    def get_queryset(self):
        return Customer.objects.filter(organization=self.request.user.membership.organization).order_by("-created_at")
    def perform_create(self, serializer):
        obj = serializer.save(organization=self.request.user.membership.organization); self.log_action("CUSTOMER_CREATED", obj)
    def perform_update(self, serializer):
        obj = serializer.save(); self.log_action("CUSTOMER_UPDATED", obj)
    def perform_destroy(self, instance):
        instance.archived = True; instance.save(update_fields=["archived"]); self.log_action("CUSTOMER_ARCHIVED", instance)

class PlanListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Plan.objects.all().order_by("price_inr")
    serializer_class = PlanSerializer

class UsageView(APIView):
    def get(self, request):
        org = request.user.membership.organization
        sub = org.subscription
        seats = org.memberships.count()
        projects = Project.objects.filter(organization=org,status="ACTIVE").count()
        return Response({"organization":org.name,"plan":sub.plan.name,"subscription_status":sub.status,
            "seats":{"used":seats,"limit":sub.plan.seat_limit},
            "projects":{"used":projects,"limit":sub.plan.project_limit},
            "api_requests":{"used":0,"limit":sub.plan.api_request_limit}})

class AuditLogListView(generics.ListAPIView):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ("OWNER","ADMIN")
    def get_queryset(self):
        return AuditLog.objects.filter(organization=self.request.user.membership.organization).select_related("actor")

class UpgradePlanView(APIView):
    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ("OWNER",)
    def post(self, request):
        # Safe MVP placeholder: no plan is changed until real Stripe checkout + verified webhook are implemented.
        plan_name = request.data.get("plan")
        if plan_name not in ("Starter","Professional"):
            return Response({"error":{"code":"INVALID_PLAN","message":"Choose Starter or Professional."}}, status=400)
        if not request.data.get("checkout_completed"):
            return Response({"error":{"code":"STRIPE_CHECKOUT_REQUIRED","message":"This project requires a Stripe test-mode checkout and verified webhook before applying an upgrade."}}, status=400)
        return Response({"error":{"code":"WEBHOOK_NOT_IMPLEMENTED","message":"Do not enable plan changes until Stripe webhook signature verification is implemented."}}, status=501)
