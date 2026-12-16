from functools import cached_property

from django.contrib.auth import get_permission_codename
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from rest_framework.permissions import DjangoModelPermissions

from .acceso import grupos_usuario, puede_operar


def permiso_modelo(modelo, accion):
    meta = modelo._meta
    return f"{meta.app_label}.{get_permission_codename(accion, meta)}"


class AccesoGestionMixin(LoginRequiredMixin, PermissionRequiredMixin):
    accion_permiso = "view"

    @cached_property
    def grupos(self):
        return grupos_usuario(self.request.user)

    def get_permission_required(self):
        return (permiso_modelo(self.model, self.accion_permiso),)

    def has_permission(self):
        return super().has_permission() and puede_operar(
            self.request.user, self.grupos, self.model, self.accion_permiso,
        )


class PermisosModeloAPI(DjangoModelPermissions):
    def has_permission(self, request, view):
        if view.action == "responder":
            from .participar import puede_responder

            return request.user.is_authenticated and puede_responder(request.user)
        modelo = view.queryset.model
        if request.method in ("GET", "HEAD", "OPTIONS") and view.lectura_publica:
            return True
        accion = view.acciones.get(view.action, "view")
        return (
            request.user.is_authenticated
            and request.user.has_perm(permiso_modelo(modelo, accion))
            and puede_operar(request.user, view.grupos, modelo, accion)
        )
