from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import FormularioGrupo, puede_administrar_grupo


class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Group

    def get_object(self, queryset=None):
        grupo = super().get_object(queryset)
        if not puede_administrar_grupo(self.request.user, grupo):
            raise PermissionDenied
        return grupo


class ListadoGrupos(GrupoBaseMixin, ListView):
    permission_required = "auth.view_group"
    template_name = "encuestas/grupos/lista.html"
    ordering = "name"

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)
        contexto["filas"] = [
            (grupo, puede_administrar_grupo(self.request.user, grupo))
            for grupo in contexto["object_list"].prefetch_related("permissions__content_type")
        ]
        return contexto


class FormularioGrupoMixin:
    form_class = FormularioGrupo
    template_name = "encuestas/grupos/formulario.html"

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "actor": self.request.user}

    def get_success_url(self):
        usuario = self.request.user
        return reverse("lista_grupos" if usuario.has_perm("auth.view_group") else "inicio")


class CrearGrupo(GrupoBaseMixin, FormularioGrupoMixin, CreateView):
    permission_required = "auth.add_group"


class EditarGrupo(GrupoBaseMixin, FormularioGrupoMixin, UpdateView):
    permission_required = "auth.change_group"


class EliminarGrupo(GrupoBaseMixin, DeleteView):
    permission_required = "auth.delete_group"
    template_name = "encuestas/grupos/eliminar.html"
    success_url = reverse_lazy("inicio")

    def get_success_url(self):
        if self.request.user.has_perm("auth.view_group"):
            return reverse("lista_grupos")
        return super().get_success_url()
