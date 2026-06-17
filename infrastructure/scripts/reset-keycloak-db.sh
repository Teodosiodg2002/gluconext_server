#!/usr/bin/env bash
# Recrea la BD keycloak (hostname persistido, clientes manuales, etc.).
# El realm Carp se reimporta al arrancar keycloak-dev (--import-realm).
set -euo pipefail

source "$(dirname "$0")/../.env"

PG_CONTAINER=$(docker ps -q -f name=gluconext-local_carp-postgres | head -1)
if [[ -z "$PG_CONTAINER" ]]; then
  PG_CONTAINER=$(docker ps -q -f name=carp-postgres | head -1)
fi
if [[ -z "$PG_CONTAINER" ]]; then
  echo "No se encontró el contenedor de carp-postgres" >&2
  exit 1
fi

echo "Recreando base de datos keycloak..."
docker exec "$PG_CONTAINER" psql -U "$ADMIN_USER" -d postgres -v ON_ERROR_STOP=1 <<SQL
SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'keycloak' AND pid <> pg_backend_pid();
DROP DATABASE IF EXISTS keycloak;
CREATE DATABASE keycloak OWNER ${ADMIN_USER};
SQL

echo "Reiniciando Keycloak..."
docker service update --force "gluconext-${PROFILE}_keycloak-dev" >/dev/null
echo "Listo. Espera ~30s y usa http://localhost:82/login"
