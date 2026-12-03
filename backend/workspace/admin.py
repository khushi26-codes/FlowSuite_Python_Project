from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Organization, Membership, Plan, Subscription, Project, Task, Customer, AuditLog
admin.site.register(User, UserAdmin)
for model in [Organization, Membership, Plan, Subscription, Project, Task, Customer, AuditLog]:
    admin.site.register(model)
