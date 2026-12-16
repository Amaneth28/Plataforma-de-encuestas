from rest_framework import serializers

from .acceso import administra, limitar_relacion


class SerializerGestion(serializers.ModelSerializer):
    def get_fields(self):
        campos = super().get_fields()
        vista = self.context.get("view")
        if vista is None or administra(vista.request.user, vista.grupos):
            return campos
        for nombre, campo in campos.items():
            if nombre == "creador":
                campo.read_only = True
                campo.required = False
                campo.queryset = None
            elif isinstance(campo, serializers.PrimaryKeyRelatedField) and campo.queryset is not None:
                campo.queryset = limitar_relacion(campo.queryset, vista.request.user, vista.grupos)
        if isinstance(self.instance, Encuesta) and self.instance.anonima:
            campos["anonima"].read_only = True
            campos["anonima"].required = False
        return campos

from .models import (
    PerfilUsuario,
    Categoria,
    Encuesta,
    Pregunta,
    Opcion,
    Participacion,
    Respuesta,
    RespuestaOpcion,
    Invitacion,
    Auditoria,
)


class PerfilUsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerfilUsuario
        fields = ('id', 'usuario', 'rol', 'telefono')


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ('id', 'nombre', 'descripcion', 'activa')


class EncuestaSerializer(SerializerGestion):
    class Meta:
        model = Encuesta
        fields = (
            'id', 'creador', 'categoria', 'titulo',
            'descripcion', 'estado', 'privacidad',
            'anonima', 'fecha_inicio', 'fecha_cierre'
        )


class PreguntaSerializer(SerializerGestion):
    def validate_encuesta(self, encuesta):
        if self.instance and self.instance.respuestas.exclude(participacion__encuesta=encuesta).exists():
            raise serializers.ValidationError("La pregunta tiene respuestas de otra encuesta.")
        return encuesta

    class Meta:
        model = Pregunta
        fields = (
            'id', 'encuesta', 'texto', 'tipo',
            'obligatoria', 'orden'
        )


class OpcionSerializer(SerializerGestion):
    def validate_pregunta(self, pregunta):
        if self.instance and self.instance.respuestas_seleccionadas.exclude(respuesta__pregunta=pregunta).exists():
            raise serializers.ValidationError("La opción figura en respuestas de otra pregunta.")
        return pregunta

    class Meta:
        model = Opcion
        fields = ('id', 'pregunta', 'texto', 'valor', 'orden')


class ParticipacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participacion
        fields = (
            'id', 'encuesta', 'usuario',
            'fecha_inicio', 'fecha_fin',
            'completada', 'estado'
        )


class RespuestaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Respuesta
        fields = (
            'id', 'participacion', 'pregunta',
            'respuesta_texto', 'respuesta_numero',
            'respuesta_booleano', 'fecha_respuesta'
        )


class RespuestaOpcionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RespuestaOpcion
        fields = ('id', 'respuesta', 'opcion')


class InvitacionSerializer(SerializerGestion):
    class Meta:
        model = Invitacion
        fields = (
            'id', 'encuesta', 'usuario',
            'estado', 'fecha_envio', 'fecha_uso'
        )


class AuditoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Auditoria
        fields = (
            'id', 'usuario', 'encuesta',
            'accion', 'descripcion',
            'ip_origen', 'fecha_evento'
        )
