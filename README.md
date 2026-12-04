# Plataforma de encuestas

Proyecto Django con administración, API REST y gestión web de encuestas.

## Instalación en Windows

1. Crea y activa el entorno con `python -m venv Ambiente` y `.\Ambiente\Scripts\Activate.ps1`.
2. Instala las dependencias con `python -m pip install -r requirements.txt`.
3. En MariaDB o MySQL, ejecuta `sql/01_crear_bd.sql` y luego `sql/02_crear_usuario.sql`, reemplazando el marcador de contraseña en el segundo script. Copia `.env.example` a `.env` e indica la contraseña, el puerto de tu servidor y una clave Django propia.
4. Para una base nueva, ejecuta `python manage.py migrate` y `python manage.py loaddata categorias`.
5. Crea un administrador con `python manage.py createsuperuser` y agrega los grupos necesarios desde `/admin/`.
6. Para una demostración local con `DEBUG=False`, inicia el servidor con `python manage.py runserver --insecure`.

Ingresa a `/login/` con una cuenta de personal y abre **Gestión** (`/gestion/`). La bienvenida es pública en `/`. La API está en `/api/`. Los recursos de categorías, encuestas, preguntas y opciones admiten lectura pública y requieren una cuenta de personal para escritura.

## Actualización de una base anterior al modelo de usuario personalizado

Con una copia de respaldo de la base, ejecuta `python manage.py adoptar_usuarios` una vez y después `python manage.py migrate`. La actualización conserva la tabla de usuarios y sus relaciones. Las instalaciones nuevas ejecutan `migrate` directamente.

## Recuperación de contraseña

En local, el enlace se imprime en la consola del servidor. Para enviar correos, configura `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` y `DEFAULT_FROM_EMAIL` en `.env`.


## Evaluación 3

- El panel ofrece listado, detalle, creación, edición y eliminación con confirmación para categorías, encuestas, preguntas, opciones, invitaciones, participaciones, respuestas, opciones seleccionadas y perfiles.
- Las categorías también se pueden desactivar y reactivar desde su listado. Las confirmaciones muestran cuándo se afectan registros relacionados.
- **Auditoría:** se ofrecen listado y detalle. Se omiten creación, edición y eliminación en el panel web para separar la administración cotidiana de la gestión de eventos de auditoría. El administrador de Django y los endpoints administrativos preexistentes conservan sus permisos.
- **Cuentas de autenticación:** se crean desde el registro de Django y se administran en `/admin/` mediante `UserAdmin`. El panel tiene un CRUD separado para `PerfilUsuario`. Se evita duplicar formularios para contraseñas, permisos y grupos.
- El repositorio incluye `.env.example`; el entorno real se mantiene en `.env` sin versionar.
