# data-api-composer

Servicio Spring Boot que agrega datos provenientes de distintos processors y responde en un unico payload.

## Stack

- Java 17
- Spring Boot 4
- Maven Wrapper (`./mvnw`)

## Endpoint principal

- Metodo: `POST`
- Path: `/api/data-queries`
- Puerto local por defecto: `5120`

### Request

```json
{
  "patientId": "patient-001",
  "studyId": "study-001",
  "startDate": "2026-04-01T00:00:00",
  "endDate": "2026-04-02T00:00:00",
  "dataTypes": ["glucose", "step"]
}
```

Campos:

- `patientId`: identificador del paciente.
- `studyId`: identificador del estudio.
- `startDate` y `endDate`: rango temporal (ISO-8601).
- `dataTypes`: tipos de datos a consultar. Puede incluir `all`.

Tipos configurados por defecto:

- `glucose`
- `step`
- `glucose_rounded`

### Response

```json
{
  "data": [
    {
      "type": "glucose",
      "timestamp": "2026-04-01T08:15:00",
      "value": 132
    },
    {
      "type": "step",
      "timestamp": "2026-04-01T08:15:00",
      "value": 24
    }
  ]
}
```

`data` contiene la concatenacion de respuestas de los processors llamados.

## Configuracion de processors

Archivo: `src/main/resources/application.properties`

Propiedades base:

- `apidata.processors[n].datatype`
- `apidata.processors[n].baseurl`
- `apidata.processors[n].datapath`

Ejemplo:

```properties
apidata.processors[0].datatype=glucose
apidata.processors[0].baseurl=http://glucose-processor:6010
apidata.processors[0].datapath=/api/data
```

## Ejecucion local

```bash
./mvnw spring-boot:run
```

## Tests

```bash
./mvnw test
```

## Uso con Docker Compose del monorepo

Desde `infrastructure/`:

```bash
docker compose --profile local up -d data-api-composer
```
