from django.apps import AppConfig


class EncuestasConfig(AppConfig):
    name = 'encuestas'

    def ready(self):
        from django.contrib.auth.signals import user_logged_in

        user_logged_in.connect(guardar_bienvenida)


def guardar_bienvenida(sender, request, user, **kwargs):
    if request is not None:
        request.session['mensaje_bienvenida'] = f'¡Bienvenido, {user.get_username()}!'
