from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import DEFAULT_DB_ALIAS, connections
from django.db.migrations.recorder import MigrationRecorder


class Command(BaseCommand):
    help = "Registra la migración de cuentas en una base existente con las tablas originales de Django."
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument("--database", default=DEFAULT_DB_ALIAS)

    def handle(self, *args, **options):
        connection = connections[options["database"]]
        recorder = MigrationRecorder(connection)
        applied = recorder.applied_migrations()
        migration = ("cuentas", "0001_initial")
        if migration in applied:
            self.stdout.write("La migración de cuentas ya está registrada.")
            return
        if ("auth", "0012_alter_user_first_name_max_length") not in applied:
            raise CommandError("Para una base nueva usa migrate directamente.")

        user = get_user_model()
        models = (user, *(field.remote_field.through for field in user._meta.local_many_to_many))
        with connection.cursor() as cursor:
            tables = set(connection.introspection.table_names(cursor))
            for model in models:
                table = model._meta.db_table
                if table not in tables:
                    raise CommandError(f"No se encontró la tabla original {table}.")
                columns = {
                    field.name for field in connection.introspection.get_table_description(cursor, table)
                }
                if columns != {field.column for field in model._meta.local_fields}:
                    raise CommandError(f"La estructura de {table} requiere revisión antes de continuar.")

        recorder.record_applied(*migration)
        self.stdout.write(self.style.SUCCESS("Tablas de usuarios existentes adoptadas. Ahora ejecuta migrate."))
