from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import User, Organization, Membership, Plan, Subscription, Project, Task, Customer, AuditLog

class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    organization_name = serializers.CharField(max_length=180)
    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists(): raise serializers.ValidationError("Email is already registered.")
        return value.lower()
    def create(self, validated_data):
        from .models import AuditLog
        from django.db import transaction
        with transaction.atomic():
            email = validated_data["email"]
            user = User.objects.create_user(username=email, email=email, name=validated_data["name"], password=validated_data["password"])
            org = Organization.objects.create(name=validated_data["organization_name"])
            Membership.objects.create(user=user, organization=org, role="OWNER")
            plan, _ = Plan.objects.get_or_create(name="Free", defaults={"price_inr":0,"seat_limit":3,"project_limit":2,"api_request_limit":1000})
            Subscription.objects.create(organization=org, plan=plan)
            AuditLog.objects.create(organization=org, actor=user, action="ORGANIZATION_CREATED", target_type="Organization", target_id=str(org.id))
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id","name","email"]

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id","name","description","status","created_at"]
        read_only_fields = ["id","created_at"]
    def validate(self, attrs):
        request = self.context["request"]
        membership = request.user.membership
        if self.instance is None and membership.role not in ("OWNER","ADMIN","MANAGER"):
            raise serializers.ValidationError("Your role cannot create projects.")
        return attrs

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["id","project","title","description","assignee","status","due_date","created_at"]
        read_only_fields = ["id","created_at"]
    def validate(self, attrs):
        request = self.context["request"]
        org = request.user.membership.organization
        project = attrs.get("project", getattr(self.instance, "project", None))
        if project and project.organization_id != org.id:
            raise serializers.ValidationError("Project does not belong to your organization.")
        assignee = attrs.get("assignee", getattr(self.instance, "assignee", None))
        if assignee and not Membership.objects.filter(user=assignee, organization=org).exists():
            raise serializers.ValidationError("Assignee must be a member of your organization.")
        if request.user.membership.role == "MEMBER" and self.instance and self.instance.assignee_id != request.user.id:
            raise serializers.ValidationError("Members can only update tasks assigned to them.")
        return attrs

class CustomerSerializer(serializers.ModelSerializer):
    def validate(self, attrs):
        if self.context["request"].user.membership.role not in ("OWNER", "ADMIN", "MANAGER"):
            raise serializers.ValidationError("Your role cannot manage customers.")
        return attrs
    class Meta:
        model = Customer
        fields = ["id","name","email","company","notes","archived","created_at"]
        read_only_fields = ["id","created_at"]

class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id","name","price_inr","seat_limit","project_limit","api_request_limit","entitlements"]

class AuditLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source="actor.name", read_only=True, default=None)
    class Meta:
        model = AuditLog
        fields = ["id","actor_name","action","target_type","target_id","metadata","created_at"]
