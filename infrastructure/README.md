# Infraestructura (Docker Compose)

Orquestación del ecosistema GlucoNext/CARP del monorepo: servicios Spring, Python, TimescaleDB, RabbitMQ, Keycloak, BFFs, webapps y monitorización.

## Estructura (relativa a `infrastructure/`)

```
infrastructure/
├── docker-compose.yml   # Servicios y perfiles Compose
├── deployment.sh        # Crea red/volúmenes, opcional -r, y hace `docker compose up`
├── .env                  # Variables (no commitear; copiar desde .env.example)
├── .env.example          # Plantilla de variables
├── deployment/           # init SQL, RabbitMQ, Keycloak import, Prometheus/Grafana
└── README.md
```

**Contextos de build** (rutas en `docker-compose.yml`): `../carp-services/`, `../api-services/`, `../processors/`, `../analytics/`, `../recommendation/`, `../webapps/`, etc. El repositorio debe cloning el monorepo completo o alinear esas carpetas con el `context` de cada servicio.

## Requisitos

- Docker y plugin Compose v2
- Red y volúmenes: el script `deployment.sh` crea la red `carp-${PROFILE}` y volúmenes externos con sufijo `-${PROFILE}` (ver sección *Perfil*).
- Fichero `.env` en este directorio (ver `.env.example`).

## Puesta en marcha

```bash
cd infrastructure
cp .env.example .env
# Editar .env: KC_URL, credenciales, host/puertos según tu máquina
./deployment.sh
```

Reconstruir imágenes y levantar de cero (también elimina contenedores/imágenes listados en el script si usas `-r`):

```bash
./deployment.sh -r
./deployment.sh
```

## Perfil `PROFILE` (en `.env`)

- **`deployment.sh` hace `source .env` y exige `PROFILE`**: se usa para nombres de **red** (`carp-${PROFILE}`), **volúmenes** (`postgres-${PROFILE}`, `rabbitmq-${PROFILE}`, …) y **proyecto** de Compose (`-p gluconext-${PROFILE}`).
- **Perfiles de servicios** de Compose (no confundir con la variable): en el YAML, servicios usan `profiles: [local, production]` o `base` (Keycloak). El comando del script es `docker compose --profile "${PROFILE}"`, así que **`PROFILE` en `.env` debe ser un perfil que exista en el compose** (p. ej. `local` o `production`).

Recomendación: `PROFILE=local` en desarrollo; en otro entorno, otro valor **solo si** has creado la red/volúmenes y usas el mismo `PROFILE` al desplegar.

## Variables importantes (`.env`)

| Grupo | Ejemplos | Uso |
|--------|----------|-----|
| Identidad / admin | `ADMIN_USER`, `ADMIN_PASSWORD` | Postgres, Rabbit, Grafana, etc. |
| Keycloak / JWT | `KC_URL`, `KC_PORT`, `KC_REALM`, `KEYCLOAK_ADMIN_*` | Issuer de los BFF, admin API en patient-doctor |
| RabbitMQ | `RABBIT_HOST`, `RABBIT_PORT` | Encajan con `docker-compose` (`rabbitmq` / `5672` en red Docker) |
| Compositores | `DATA_API_COMPOSER_HOST`, `DATA_API_COMPOSER_PORT`, `ANALYTICS_API_COMPOSER_*` | URLs que montan los BFF (`http://host:puerto`) |
| Microservicios | `RECOMMENDATION_HOST`, `RECOMMENDATION_PORT`, `PATIENT_DOCTOR_*` | BFF doctor/patient y compose |
| CORS | `CORS_ALLOWED_ORIGIN_PATTERNS` | patient-doctor (lista separada por comas) |
| Puertos **host** | `CAWS_PORT`, `DOCTOR_WEB_APP_BFF_PORT`, `PORTAL_PORT`, `MAILHOG_*`, … | Publicación `host:contenedor` |

Lista orientativa completa: copia `.env.example` y ajusta; no dupliques secretos en documentación.

## Acceso rápido (puertos por defecto en `.env.example`)

Los valores reales dependen de tu `.env`:

- **CARP WebServices**: `CAWS_URL` / puerto `CAWS_PORT` (p. ej. 8087).
- **Keycloak**: URL pública `KC_URL` (debe coincidir con el **issuer** que ven los clientes y los JWT).
- **Mailhog UI**: `MAILHOG_UI_PORT` (p. ej. 8025).
- **RabbitMQ management**: `RABBIT_MANAGEMENT_PORT` (p. ej. 15672).
- **Postgres CARP (host)**: `CARP_POSTGRES_PUBLIC_PORT` → contenedor escucha en `POSTGRES_PORT` (5432).
- **Doctor BFF**: `DOCTOR_WEB_APP_BFF_PORT` → contenedor `9090`.
- **Portal**: `PORTAL_PORT` → suele mapear al 3000 del contenedor.

Prometheus/Grafana están en el perfil `production` del compose.

## Red y volúmenes

- Red externa: `name: carp-${PROFILE}` (la crea `deployment.sh` si no existe).
- Volúmenes externos con nombre `*-{PROFILE}`: creados en bucle en `deployment.sh` antes del `up`.

Para inspeccionar:

```bash
docker network ls | grep carp
docker volume ls | grep -E 'postgres-|rabbitmq-'
```

## Logs y depuración

Proyecto Compose usado por el script: `-p gluconext-${PROFILE}`.

```bash
docker compose -p "gluconext-${PROFILE}" logs -f <servicio>
```

Sustituye `<servicio>` por el nombre del servicio en `docker-compose.yml` (p. ej. `doctor-web-app-bff`, `data-api-composer`).

## Base de datos (referencia)

- Usuario/contraseña: los definidos en `.env` (`ADMIN_USER` / `ADMIN_PASSWORD`) salvo init scripts específicos.
- Bases creadas por scripts en `deployment/postgres/` (carp, keycloak, patientsdoctor, recommendation, mirroring, etc.).
- Desde el host, el puerto de Postgres CARP es el **mapeado** (`CARP_POSTGRES_PUBLIC_PORT`), no siempre 5432.

## Documentación por componente

- BFF doctor: `api-services/backends-for-frontend/doctor-web-app-bff/README.md`
- BFF paciente móvil: `api-services/backends-for-frontend/patient-mobile-app-bff/README.md`
- Compositores: `api-services/api-composers/*/README.md`
