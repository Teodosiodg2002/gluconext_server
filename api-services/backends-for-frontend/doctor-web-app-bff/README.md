# doctor-web-app-bff

Backend for Frontend (BFF) para la **aplicacion web del medico**. Proxifica llamadas a Data API Composer, Analytics API Composer y al servicio de recomendaciones, y expone la lista de pacientes del medico autenticado. Autenticacion OAuth2 (Keycloak) con roles de realm.

## Que hace

1. Valida JWT Bearer (resource server OAuth2) contra el realm configurado.
2. `POST /api/data-queries` y `POST /api/analytics-queries`: reenvian el cuerpo a los compositores correspondientes.
3. `POST /api/recommendations-queries`: reenvia al servicio de recomendaciones (compositor).
4. `GET /api/my-patients`: obtiene el `sub` del JWT como `doctorId` y llama a `GET {patientDoctorUrl}/api/doctors/{doctorId}/patients`.

## Conexiones y stack

| Componente | Uso |
|------------|-----|
| Data API Composer (HTTP) | Consulta de datos agregados. |
| Analytics API Composer (HTTP) | Consulta de analiticas. |
| Servicio recomendaciones / compositor (HTTP) | Consultas de recomendaciones. |
| Servicio patient-doctor (HTTP) | Listado de pacientes por medico. |
| Keycloak | Emision de JWT; validacion issuer/JWK. |
| Spring Boot 3 WebFlux | API reactiva (`Mono`), `WebClient`. |
| Spring Security OAuth2 Resource Server | JWT y roles desde `realm_access.roles`. |

## Variables de entorno y propiedades

Los valores por defecto estan en `src/main/resources/application.properties`. Se pueden sobrescribir con variables de entorno (binding relajado de Spring Boot).

### Servidor

| Variable / propiedad | Descripcion |
|---------------------|-------------|
| `SERVER_PORT` | Puerto HTTP (default: `9090`). |

### Backends HTTP

| Variable / propiedad | Descripcion |
|---------------------|-------------|
| `DATA_API_COMPOSER_URL` / `data.api.composer.url` | URL base del Data API Composer. |
| `ANALYTICS_API_COMPOSER_URL` / `analytics.api.composer.url` | URL base del Analytics API Composer. |
| `RECOMMENDATION_API_COMPOSER_URL` / `recommendation.api.composer.url` | URL base del compositor de recomendaciones. |
| `PATIENT_DOCTOR_URL` / `patient.doctor.url` | URL base del servicio patient-doctor (pacientes por medico). |

### Keycloak (JWT)

| Variable / propiedad | Descripcion |
|---------------------|-------------|
| `KEYCLOAK_HOST` | Host para issuer y JWK set (default: `keycloak-dev`). |
| `KEYCLOAK_PORT` | Puerto (default: `8080`). |

Issuer y JWK por defecto apuntan al realm `Carp`.

## Ejecucion local

Requisitos: JDK 17 y Maven (o `./mvnw`).

```bash
cd api-services/backends-for-frontend/doctor-web-app-bff

export DATA_API_COMPOSER_URL=http://localhost:5120
export ANALYTICS_API_COMPOSER_URL=http://localhost:6010
export RECOMMENDATION_API_COMPOSER_URL=http://localhost:6011
export PATIENT_DOCTOR_URL=http://localhost:6012
export KEYCLOAK_HOST=localhost KEYCLOAK_PORT=8080

./mvnw spring-boot:run
```

Servidor HTTP por defecto: `http://localhost:9090`.

## Docker

```bash
cd api-services/backends-for-frontend/doctor-web-app-bff
docker build -t doctor-web-app-bff .
docker run --rm -p 9090:9090 \
  -e DATA_API_COMPOSER_URL=http://data-api-composer:5120 \
  -e ANALYTICS_API_COMPOSER_URL=http://analytics-api-composer:6010 \
  -e RECOMMENDATION_API_COMPOSER_URL=http://recommendation:6011 \
  -e PATIENT_DOCTOR_URL=http://patient-doctor:6011 \
  -e KEYCLOAK_HOST=keycloak-dev -e KEYCLOAK_PORT=8080 \
  doctor-web-app-bff
```

## API HTTP

| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| `POST` | `/api/data-queries` | Cuerpo `RequestData` (`patientId`, `studyId`, `startDate`, `endDate`, `dataTypes`). |
| `POST` | `/api/analytics-queries` | Cuerpo `RequestAnalytics` (`patientId`, `studyId`, `startDate`, `endDate`, `analyticsTypes`). |
| `POST` | `/api/recommendations-queries` | Cuerpo `RequestRecommendation` (`patientId`, `studyId`, `startDate`, `endDate`). |
| `GET` | `/api/my-patients` | Sin cuerpo; usa el `sub` del JWT como id de medico. |

Cabecera `Authorization: Bearer <JWT>` en todas las rutas protegidas.

## Estructura del codigo

| Paquete / ubicacion | Contenido |
|---------------------|-----------|
| `.../controller` | Endpoints REST reactivos (`ApiController`). |
| `.../dto` | Records de peticion (`RequestData`, `RequestAnalytics`, `RequestRecommendation`). |
| `.../config` | Seguridad WebFlux, OAuth2 JWT, CORS. |
| `src/main/resources/application.properties` | Puertos, URLs de backends, Keycloak. |
