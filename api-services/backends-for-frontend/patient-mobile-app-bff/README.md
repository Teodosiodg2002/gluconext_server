# patient-mobile-app-bff

Backend for Frontend (BFF) para la **app movil del paciente**. Expone un endpoint agregado que combina en paralelo datos de glucosa, analiticas y la ultima recomendacion, usando el `sub` del JWT como `patientId`. Autenticacion OAuth2 (Keycloak) con roles de realm.

## Que hace

1. Valida JWT Bearer (resource server OAuth2) contra el realm configurado.
2. Expone `POST /api/patient-dashboard`: en paralelo llama a Data API Composer (`/api/data-queries`), Analytics API Composer (`/api/analytics-queries`) y al microservicio de recomendaciones (`/api/recommendations-queries/latest`).
3. Construye la respuesta con claves `data`, `analytics` y `latestRecommendation`. Si no hay recomendacion (HTTP 404 en el servicio), `latestRecommendation` es `null`.
4. El `patientId` enviado a los backends se toma del **subject** del token (`sub`), no del cuerpo de la peticion.

## Conexiones y stack

| Componente | Uso |
|------------|-----|
| Data API Composer (HTTP) | Consulta de datos de glucosa agregados. |
| Analytics API Composer (HTTP) | Consulta de analiticas. |
| Microservicio de recomendaciones (HTTP) | Ultima recomendacion por estudio/paciente. |
| Keycloak | Emision de JWT; validacion issuer/JWK. |
| Spring Boot 3 WebFlux | API reactiva (`Mono`), `WebClient`. |
| Spring Security OAuth2 Resource Server | JWT y roles desde `realm_access.roles`. |

## Variables de entorno y propiedades

Los valores por defecto estan en `src/main/resources/application.properties`. Se pueden sobrescribir con variables de entorno (binding relajado de Spring Boot).

### Servidor

| Variable / propiedad | Descripcion |
|---------------------|-------------|
| `SERVER_PORT` | Puerto HTTP (default: `9091`). |

### Backends HTTP

| Variable / propiedad | Descripcion |
|---------------------|-------------|
| `DATA_API_COMPOSER_URL` / `data.api.composer.url` | URL base del Data API Composer. |
| `ANALYTICS_API_COMPOSER_URL` / `analytics.api.composer.url` | URL base del Analytics API Composer. |
| `RECOMMENDATION_MICROSERVICE_URL` / `recommendation.microservice.url` | URL base del microservicio de recomendaciones. |

### Keycloak (JWT)

| Variable / propiedad | Descripcion |
|---------------------|-------------|
| `KEYCLOAK_HOST` | Host del issuer (default: `keycloak-dev`). |
| `KEYCLOAK_PORT` | Puerto del issuer (default: `8080`). |
| `KEYCLOAK_JWK_HOST` | Host del JWK set (default: `keycloak-dev`). |
| `KEYCLOAK_JWK_PORT` | Puerto del JWK set (default: `8080`). |

Issuer y JWK por defecto apuntan al realm `Carp` (rutas `/realms/Carp` y `/realms/Carp/protocol/openid-connect/certs`).

## Ejecucion local

Requisitos: JDK 17 y Maven (o `./mvnw`).

```bash
cd api-services/backends-for-frontend/patient-mobile-app-bff

export DATA_API_COMPOSER_URL=http://localhost:5120
export ANALYTICS_API_COMPOSER_URL=http://localhost:6010
export RECOMMENDATION_MICROSERVICE_URL=http://localhost:6011
export KEYCLOAK_HOST=localhost KEYCLOAK_PORT=8080

./mvnw spring-boot:run
```

Servidor HTTP por defecto: `http://localhost:9091`.

## Docker

```bash
cd api-services/backends-for-frontend/patient-mobile-app-bff
docker build -t patient-mobile-app-bff .
docker run --rm -p 9091:9091 \
  -e DATA_API_COMPOSER_URL=http://data-api-composer:5120 \
  -e ANALYTICS_API_COMPOSER_URL=http://analytics-api-composer:6010 \
  -e RECOMMENDATION_MICROSERVICE_URL=http://recommendation:6011 \
  -e KEYCLOAK_HOST=keycloak-dev -e KEYCLOAK_PORT=8080 \
  patient-mobile-app-bff
```

## API HTTP

- `POST /api/patient-dashboard`: cuerpo JSON segun `PatientDashboardQuery` (`studyId`, `startDate`, `endDate`, `dataTypes`, `analyticsTypes`). Cabecera `Authorization: Bearer <JWT>`. Respuesta: objeto con `data`, `analytics`, `latestRecommendation`.

## Cuerpo de ejemplo (`/api/patient-dashboard`)

```json
{
  "studyId": "...",
  "startDate": "...",
  "endDate": "...",
  "dataTypes": ["glucose"],
  "analyticsTypes": ["trend"]
}
```

## Estructura del codigo

| Paquete / ubicacion | Contenido |
|---------------------|-----------|
| `.../controller` | Endpoints REST reactivos (`ApiController`). |
| `.../dto` | Records de peticion (`PatientDashboardQuery`, `RequestData`, `RequestAnalytics`). |
| `.../config` | Seguridad WebFlux, OAuth2 JWT, CORS. |
| `src/main/resources/application.properties` | Puertos, URLs de backends, Keycloak. |
