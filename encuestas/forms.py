from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Categoria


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
