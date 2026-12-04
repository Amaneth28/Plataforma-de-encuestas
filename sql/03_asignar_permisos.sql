-- Permisos para las migraciones de Django y el uso de la aplicación.
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES
ON plataforma_encuestas.*
TO 'encuestas_revision'@'127.0.0.1';
