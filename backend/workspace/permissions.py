from rest_framework.permissions import BasePermission
class RolePermission(BasePermission):
    allowed_roles = ()
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated: return False
        if not hasattr(request.user, "membership"): return False
        allowed = getattr(view, "allowed_roles", self.allowed_roles)
        return not allowed or request.user.membership.role in allowed
