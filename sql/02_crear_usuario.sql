-- Usuario de la aplicación y permisos sobre la base de datos.

CREATE USER IF NOT EXISTS 'encuestas_user'@'%'
IDENTIFIED BY 'REEMPLAZAR_ANTES_DE_EJECUTAR';

-- 3. ASIGNAR PERMISOS

GRANT ALL PRIVILEGES
ON plataforma_encuestas.*
TO 'encuestas_user'@'%';

-- 4. APLICAR PERMISOS

FLUSH PRIVILEGES;