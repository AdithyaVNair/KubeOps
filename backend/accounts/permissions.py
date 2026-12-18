from rest_framework import permissions


class IsAdministrator(permissions.BasePermission):
    """Allows access only to Administrator users."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_admin()
        )


class IsDevOpsOrAdmin(permissions.BasePermission):
    """Allows infrastructure-changing operations only to DevOps Engineers or Administrators."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.can_mutate_infrastructure()
        )


class IsViewerOrAbove(permissions.BasePermission):
    """Allows read-only access to any authenticated KubeOps user."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)
