from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, LoginView, MeView, ProjectViewSet, TaskViewSet, CustomerViewSet, PlanListView, UsageView, AuditLogListView, UpgradePlanView
router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")
router.register("tasks", TaskViewSet, basename="task")
router.register("customers", CustomerViewSet, basename="customer")
urlpatterns = [
 path("auth/register/", RegisterView.as_view()),
 path("auth/login/", LoginView.as_view()),
 path("auth/refresh/", TokenRefreshView.as_view()),
 path("me/", MeView.as_view()),
 path("plans/", PlanListView.as_view()),
 path("usage/", UsageView.as_view()),
 path("audit-logs/", AuditLogListView.as_view()),
 path("billing/upgrade/", UpgradePlanView.as_view()),
 path("", include(router.urls)),
]
