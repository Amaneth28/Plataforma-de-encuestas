from django import forms
from django.db import transaction
from django.utils import timezone

from .acceso import encuestas_disponibles
from .models import Encuesta, Invitacion, Participacion, Pregunta, Respuesta, RespuestaOpcion
from .permissions import permiso_modelo


def puede_responder(usuario):
    return usuario.has_perms(
        permiso_modelo(modelo, "add")
        for modelo in (Participacion, Respuesta, RespuestaOpcion)
    )


class FormularioResponder(forms.Form):
    def __init__(self, encuesta, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.preguntas = list(encuesta.preguntas.prefetch_related("opciones").order_by("orden", "pk"))
        for pregunta in self.preguntas:
            self.fields[str(pregunta.pk)] = self.campo(pregunta)

    @staticmethod
    def campo(pregunta):
        opciones = {"label": pregunta.texto, "required": pregunta.obligatoria}
        if pregunta.tipo == Pregunta.Tipo.OPCION_UNICA:
            return forms.ChoiceField(
                choices=[("", "---------"), *((str(o.pk), o.texto) for o in pregunta.opciones.all())],
                **opciones,
            )
        if pregunta.tipo == Pregunta.Tipo.OPCION_MULTIPLE:
            return forms.MultipleChoiceField(
                choices=[(str(o.pk), o.texto) for o in pregunta.opciones.all()],
                widget=forms.CheckboxSelectMultiple,
                **opciones,
            )
        if pregunta.tipo == Pregunta.Tipo.SI_NO:
            return forms.TypedChoiceField(
                choices=[("", "---------"), ("si", "Sí"), ("no", "No")],
                coerce=lambda valor: valor == "si", empty_value=None, **opciones,
            )
        if pregunta.tipo == Pregunta.Tipo.ESCALA:
            return forms.DecimalField(max_digits=10, decimal_places=2, **opciones)
        widget = forms.Textarea if pregunta.tipo == Pregunta.Tipo.TEXTO_LARGO else forms.TextInput
        return forms.CharField(widget=widget, **opciones)

    @transaction.atomic
    def guardar(self, encuesta, usuario):
        encuesta = Encuesta.objects.select_for_update().get(pk=encuesta.pk)
        ahora = timezone.now()
        if not encuestas_disponibles(usuario, ahora).filter(pk=encuesta.pk).exists():
            raise forms.ValidationError("La encuesta ya no está disponible.")
        anteriores = encuesta.participaciones.filter(usuario=usuario)
        if anteriores.filter(completada=True).exists() or anteriores.filter(
            estado=Participacion.Estado.COMPLETADA,
        ).exists():
            raise forms.ValidationError("Ya respondiste esta encuesta.")

        participacion = anteriores.filter(estado=Participacion.Estado.INICIADA).first()
        if participacion is None:
            participacion = Participacion(encuesta=encuesta, usuario=usuario)

        participacion.estado = Participacion.Estado.COMPLETADA
        participacion.completada = True
        participacion.fecha_fin = ahora
        participacion.save()
        for pregunta in self.preguntas:
            valor = self.cleaned_data[str(pregunta.pk)]
            if valor is None or valor == "" or valor == []:
                participacion.respuestas.filter(pregunta=pregunta).delete()
                continue
            texto, numero, booleano, seleccionadas = "", None, None, []
            if pregunta.tipo == Pregunta.Tipo.OPCION_UNICA:
                seleccionadas = [valor]
            elif pregunta.tipo == Pregunta.Tipo.OPCION_MULTIPLE:
                seleccionadas = valor
            elif pregunta.tipo == Pregunta.Tipo.SI_NO:
                booleano = valor
            elif pregunta.tipo == Pregunta.Tipo.ESCALA:
                numero = valor
            else:
                texto = valor
            respuesta, _ = Respuesta.objects.update_or_create(
                participacion=participacion, pregunta=pregunta,
                defaults={
                    "respuesta_texto": texto, "respuesta_numero": numero,
                    "respuesta_booleano": booleano,
                },
            )
            respuesta.opciones_seleccionadas.all().delete()
            RespuestaOpcion.objects.bulk_create([
                RespuestaOpcion(respuesta=respuesta, opcion_id=opcion) for opcion in seleccionadas
            ])

        encuesta.invitaciones.filter(
            usuario=usuario,
            estado__in=(Invitacion.Estado.PENDIENTE, Invitacion.Estado.ACEPTADA),
        ).update(estado=Invitacion.Estado.ACEPTADA, fecha_uso=ahora)
        return participacion
