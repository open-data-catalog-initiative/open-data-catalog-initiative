#!/bin/sh
set -eu
# psql quotes password data on the server side without placing it on the process command line.
ODCI_RUNTIME_PASSWORD=$(cat /run/secrets/runtime_password)
ODCI_MIGRATION_PASSWORD=$(cat /run/secrets/migration_password)
export ODCI_RUNTIME_PASSWORD ODCI_MIGRATION_PASSWORD
psql --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" --set ON_ERROR_STOP=1 <<'SQL'
\getenv runtime_password ODCI_RUNTIME_PASSWORD
\getenv migration_password ODCI_MIGRATION_PASSWORD
CREATE ROLE odci_migration LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'migration_password';
CREATE ROLE odci_runtime LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'runtime_password';
ALTER DATABASE catalog OWNER TO odci_migration;
REVOKE CONNECT ON DATABASE catalog FROM PUBLIC;
GRANT CONNECT ON DATABASE catalog TO odci_runtime;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO odci_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE odci_migration IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO odci_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE odci_migration IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO odci_runtime;
SQL
