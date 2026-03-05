# Cómo obtener los IDs de los usuarios (participantes) generados

## Flujo actual

1. **generateAnonymousAccounts** no devuelve la lista de IDs. Crea un **trabajo de export** asíncrono y devuelve un objeto `Export` (`id`, `status`, `file_name`, …).
2. El backend genera las cuentas anónimas y las escribe en un **CSV** del export con:  
   `username`, `study_deployment_id`, `access_link`, `expiry_date`.
3. El **identificador del usuario generado** es el **`username`** (un UUID). También tienes `study_deployment_id` por participante.

## Dónde están los IDs

| Dónde | Qué usar como ID |
|-------|-------------------|
| **CSV del export** (descarga cuando status = AVAILABLE) | Columna `username` (UUID). Opcional: `study_deployment_id`. |
| **getParticipantAccounts(studyId)** | Cada `ParticipantAccount` tiene `username` (UUID en anónimos) y `id` (Keycloak cuando está registrado). Para anónimos recién generados usa **`username`**. |

## Opción 1: Desde la lista de participantes (recomendada en código)

Cuando el export de “anonymous participants” ha terminado (status `AVAILABLE`), los participantes ya están en el estudio. Puedes leer sus IDs con la query de cuentas:

```ts
import { useParticipantsAccounts } from '@Utils/queries/participants';

// En un componente bajo el estudio
const { data: participantsAccounts } = useParticipantsAccounts(studyId);

// Cuentas anónimas: tienen username (UUID) y normalmente no tienen email
const anonymousIds = (participantsAccounts ?? [])
  .filter((p) => p.username && !p.email)
  .map((p) => p.username);
```

- **ID del usuario generado**: `p.username` (UUID).

## Opción 2: Usar la respuesta de generateAnonymousAccounts

La mutación devuelve el `Export` creado. Puedes guardar su `id`, hacer poll a la lista de exports hasta que ese export tenga `status === 'AVAILABLE'` y entonces:

- **A)** Llamar a **getParticipantAccounts(studyId)** y usar la lógica de Opción 1 para obtener los IDs (`username`), o  
- **B)** Descargar el CSV (igual que el botón de Export) y parsearlo para leer `username` y `study_deployment_id`.

Para asociar con tu microservicio paciente–doctor, el identificador de participante a enviar es el **username** (UUID) de cada cuenta anónima.
