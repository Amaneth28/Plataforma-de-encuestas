# Plataforma de encuestas

Proyecto Django con administración, API REST y gestión web de categorías.

## Instalación en Windows

1. Crea y activa el entorno con `python -m venv Ambiente` y `.\Ambiente\Scripts\Activate.ps1`.
2. Instala las dependencias con `python -m pip install -r requirements.txt`.
3. En MariaDB o MySQL, reemplaza el marcador de contraseña en `sql/01_crear_bd.sql` al ejecutar el script. Copia `.env.example` a `.env` e indica la contraseña, el puerto de tu servidor y una clave Django propia.
4. Para una base nueva, ejecuta `python manage.py migrate` y `python manage.py loaddata categorias`.
5. Crea un administrador con `python manage.py createsuperuser` y agrega los grupos necesarios desde `/admin/`.
6. Para una demostración local con `DEBUG=False`, inicia el servidor con `python manage.py runserver --insecure`.

Las categorías se gestionan en `/categorias/` con una cuenta de personal. La API está en `/api/`. Los recursos de categorías, encuestas, preguntas y opciones admiten lectura pública y requieren una cuenta de personal para escritura.

## Actualización de una base anterior al modelo de usuario personalizado

Con una copia de respaldo de la base, ejecuta `python manage.py adoptar_usuarios` una vez y después `python manage.py migrate`. La actualización conserva la tabla de usuarios y sus relaciones. Las instalaciones nuevas ejecutan `migrate` directamente.

## Recuperación de contraseña

En local, el enlace se imprime en la consola del servidor. Para enviar correos, configura `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` y `DEFAULT_FROM_EMAIL` en `.env`.
