from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, Permission
from django.db import transaction

from .acceso import ADMINISTRADORES, CREADORES, PARTICIPANTES

from .models import (Categoria, Encuesta, Invitacion, Opcion, Participacion,
                     PerfilUsuario, Pregunta, Respuesta, RespuestaOpcion)


GRUPOS_DE_ROL = {ADMINISTRADORES.casefold(), CREADORES.casefold(), PARTICIPANTES.casefold()}


def codigo_permiso(permiso):
    return f"{permiso.content_type.app_label}.{permiso.codename}"


def puede_administrar_grupo(actor, grupo):
    if actor.is_superuser:
        return True
    return grupo.name.casefold() not in GRUPOS_DE_ROL and actor.has_perms(
        codigo_permiso(permiso) for permiso in grupo.permissions.all()
    )


class FormularioGrupo(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        label="Permisos", queryset=Permission.objects.none(), required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    usuarios = forms.ModelMultipleChoiceField(
        queryset=get_user_model().objects.order_by("username"), required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Group
        fields = ("name", "permissions")
        labels = {"name": "Nombre"}

    def __init__(self, *args, actor, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor = actor
        permisos = Permission.objects.select_related("content_type")
        if not actor.is_superuser:
            propios = actor.get_all_permissions()
            permisos = permisos.filter(pk__in=[
                permiso.pk for permiso in permisos if codigo_permiso(permiso) in propios
            ])
        self.fields["permissions"].queryset = permisos
        if self.instance.pk:
            self.fields["usuarios"].initial = self.instance.user_set.all()

    def clean_name(self):
        nombre = self.cleaned_data["name"]
        if not self.actor.is_superuser and nombre.casefold() in GRUPOS_DE_ROL:
            raise forms.ValidationError("Este nombre está reservado para un rol de la plataforma.")
        return nombre

    def _save_m2m(self):
        super()._save_m2m()
        self.instance.user_set.set(self.cleaned_data["usuarios"])

    @transaction.atomic
    def save(self, commit=True):
        return super().save(commit=commit)


class FormularioCategoria(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ("nombre", "descripcion")
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }


class FormularioEstadoCategoria(forms.ModelForm):
    activa = forms.TypedChoiceField(
        choices=(("1", "Activa"), ("0", "Inactiva")),
        coerce=lambda valor: valor == "1",
    )

    class Meta:
        model = Categoria
        fields = ("activa",)


class FormularioRegistro(UserCreationForm):
    email = forms.EmailField(label="Correo electrónico")

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "email")

    telefono = forms.CharField(label="Teléfono", max_length=20, required=False)

    field_order = ("username", "email", "telefono", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs["class"] = "form-control"
        self.fields["username"].label = "Usuario"
        self.fields["password1"].label = "Contraseña"
        self.fields["password2"].label = "Confirmar contraseña"


class FormularioGestion(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            widget = campo.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            else:
                widget.attrs["class"] = "form-control"


class FormularioEncuesta(FormularioGestion):
    class Meta:
        model = Encuesta
        fields = ("creador", "categoria", "titulo", "descripcion", "estado",
                  "privacidad", "anonima", "fecha_inicio", "fecha_cierre")
        widgets = {
            "titulo": forms.TextInput(attrs={"placeholder": "Título de la encuesta"}),
            "descripcion": forms.Textarea(attrs={"rows": 4}),
            "fecha_inicio": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M:%S", attrs={"type": "datetime-local", "step": 1}
            ),
            "fecha_cierre": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M:%S", attrs={"type": "datetime-local", "step": 1}
            ),
        }

    def clean(self):
        datos = super().clean()
        inicio = datos.get("fecha_inicio")
        cierre = datos.get("fecha_cierre")
        if inicio and cierre and cierre < inicio:
            self.add_error("fecha_cierre", "La fecha de cierre debe ser posterior al inicio.")
        return datos


class FormularioPregunta(FormularioGestion):
    class Meta:
        model = Pregunta
        fields = ("encuesta", "texto", "tipo", "obligatoria", "orden")
        widgets = {"texto": forms.TextInput(attrs={"placeholder": "Escribe la pregunta"})}

    def clean(self):
        datos = super().clean()
        encuesta = datos.get("encuesta")
        if self.instance.pk and encuesta and self.instance.respuestas.exclude(
            participacion__encuesta=encuesta
        ).exists():
            self.add_error("encuesta", "La pregunta tiene respuestas de otra encuesta.")
        return datos


class FormularioOpcion(FormularioGestion):
    class Meta:
        model = Opcion
        fields = ("pregunta", "texto", "valor", "orden")
        widgets = {"texto": forms.TextInput(attrs={"placeholder": "Texto de la opción"})}

    def clean(self):
        datos = super().clean()
        pregunta = datos.get("pregunta")
        if self.instance.pk and pregunta and self.instance.respuestas_seleccionadas.exclude(
            respuesta__pregunta=pregunta
        ).exists():
            self.add_error("pregunta", "Esta opción aparece en respuestas de otra pregunta.")
        return datos


class FormularioPerfil(FormularioGestion):
    class Meta:
        model = PerfilUsuario
        fields = ("usuario", "rol", "telefono")
        widgets = {"telefono": forms.TextInput(attrs={"type": "tel"})}


class FormularioParticipacion(FormularioGestion):
    class Meta:
        model = Participacion
        fields = ("encuesta", "usuario", "fecha_fin", "estado")
        widgets = {"fecha_fin": forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M:%S", attrs={"type": "datetime-local", "step": 1}
        )}

    def clean(self):
        datos = super().clean()
        encuesta = datos.get("encuesta")
        if self.instance.pk and encuesta and self.instance.respuestas.exclude(
            pregunta__encuesta=encuesta
        ).exists():
            self.add_error("encuesta", "La participación tiene respuestas de otra encuesta.")
        return datos

    def save(self, commit=True):
        registro = super().save(commit=False)
        registro.completada = registro.estado == Participacion.Estado.COMPLETADA
        if commit:
            registro.save()
            self.save_m2m()
        return registro


class FormularioRespuesta(FormularioGestion):
    class Meta:
        model = Respuesta
        fields = ("participacion", "pregunta", "respuesta_texto",
                  "respuesta_numero", "respuesta_booleano")
        widgets = {"respuesta_texto": forms.Textarea(attrs={"rows": 4})}

    def clean(self):
        datos = super().clean()
        participacion = datos.get("participacion")
        pregunta = datos.get("pregunta")
        if participacion and pregunta and participacion.encuesta_id != pregunta.encuesta_id:
            self.add_error("pregunta", "Elige una pregunta de la encuesta de la participación.")
        if self.instance.pk and pregunta and self.instance.opciones_seleccionadas.exclude(
            opcion__pregunta=pregunta
        ).exists():
            self.add_error("pregunta", "Quita las opciones seleccionadas antes de cambiar la pregunta.")
        return datos


class FormularioRespuestaOpcion(FormularioGestion):
    class Meta:
        model = RespuestaOpcion
        fields = ("respuesta", "opcion")

    def clean(self):
        datos = super().clean()
        respuesta = datos.get("respuesta")
        opcion = datos.get("opcion")
        if respuesta and opcion and respuesta.pregunta_id != opcion.pregunta_id:
            self.add_error("opcion", "Elige una opción que pertenezca a la pregunta de la respuesta.")
        return datos


class FormularioInvitacion(FormularioGestion):
    class Meta:
        model = Invitacion
        fields = ("encuesta", "usuario", "estado", "fecha_uso")
        widgets = {"fecha_uso": forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M:%S", attrs={"type": "datetime-local", "step": 1}
        )}
