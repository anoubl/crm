from functools import wraps

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from .models import Role


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Refuse l'accès (403) si le rôle connecté n'est pas autorisé.

    Un visiteur anonyme est renvoyé vers l'écran de connexion.
    """

    allowed_roles = ()
    permission_denied_message = "Vous n'êtes pas autorisé à accéder à cette fonctionnalité."

    def test_func(self):
        user = self.request.user
        return user.is_authenticated and user.is_active and user.role in self.allowed_roles

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied(self.get_permission_denied_message())
        return super().handle_no_permission()


class CommercialRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Role.COMMERCIAL,)


class CommercialOrResponsableMixin(RoleRequiredMixin):
    allowed_roles = (Role.COMMERCIAL, Role.RESPONSABLE)


class AdminRequiredMixin(RoleRequiredMixin):
    allowed_roles = (Role.ADMIN,)


def role_required(*roles):
    """Décorateur fonctionnel équivalent aux mixins, pour les vues non class-based."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not request.user.is_active or request.user.role not in roles:
                raise PermissionDenied("Vous n'êtes pas autorisé à accéder à cette fonctionnalité.")
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
