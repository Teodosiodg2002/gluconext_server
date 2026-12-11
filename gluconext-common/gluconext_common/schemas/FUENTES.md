# Esquemas oficiales copiados sin cambios (TFM, US #2, tarea #3)

Descargados el 2026-12-10 desde sus URI canónicas (`w3id.org`), siguiendo en cascada todos los `$ref` de
`blood-glucose-4.0.json`. No se ha modificado ningún fichero: la suma sha256 debe coincidir.

| Fichero | URI con la que se pide (`$ref`) | Descargado de | sha256 |
|---|---|---|---|
| `omh/blood-glucose-4.0.json` | `https://w3id.org/openmhealth/schemas/omh/blood-glucose-4.0.json` | `https://raw.githubusercontent.com/openmhealth/schemas/main/schema/omh/blood-glucose-4.0.json` | `16826a90aad31aee2d3b79c56adf63d9a669c3a88c02f58a16da353bbb27d9c1` |
| `omh/specimen-source-2.x.json` | `https://w3id.org/openmhealth/schemas/omh/specimen-source-2.x.json` | `https://raw.githubusercontent.com/openmhealth/schemas/main/schema/omh/specimen-source-2.1.json` | `b87833533bd552e3d736eac44a63675aaac1f5cf30a4e96f6e706d4ec831c568` |
| `omh/temporal-relationship-to-meal-1.x.json` | `https://w3id.org/openmhealth/schemas/omh/temporal-relationship-to-meal-1.x.json` | `https://raw.githubusercontent.com/openmhealth/schemas/main/schema/omh/temporal-relationship-to-meal-1.2.json` | `4a68af9e1f4b1662ab060cfe2456f180a4ac9791bd33a94c94b0d8546f5890dc` |
| `omh/temporal-relationship-to-sleep-1.x.json` | `https://w3id.org/openmhealth/schemas/omh/temporal-relationship-to-sleep-1.x.json` | `https://raw.githubusercontent.com/openmhealth/schemas/main/schema/omh/temporal-relationship-to-sleep-1.0.json` | `b0bc284a7882411850683b9270d553f69748b38d66346dd3ced23d1c9b22afa0` |
| `ieee/unit-value-1.0.json` | `https://w3id.org/ieee/ieee-1752-schema/unit-value-1.0.json` | `https://opensource.ieee.org/omh/1752/-/raw/main/schemas/utility/unit-value-1.0.json` | `cc552c632750267b5b40918d11847c8e37b4788783f9196f6b6e3e83f66df97f` |
| `ieee/time-frame-1.0.json` | `https://w3id.org/ieee/ieee-1752-schema/time-frame-1.0.json` | `https://opensource.ieee.org/omh/1752/-/raw/main/schemas/utility/time-frame-1.0.json` | `2cbf866870bb2df8a42dec1fb89e0efecf45bd4c4f44f7c3e3fddc4ee0a68141` |
| `ieee/date-time-1.0.json` | `https://w3id.org/ieee/ieee-1752-schema/date-time-1.0.json` | `https://opensource.ieee.org/omh/1752/-/raw/main/schemas/utility/date-time-1.0.json` | `e87b48d286227424b36e53194e76c28c60c7b803b46548b4a5b2eef0f476b6ca` |
| `ieee/time-interval-1.0.json` | `https://w3id.org/ieee/ieee-1752-schema/time-interval-1.0.json` | `https://opensource.ieee.org/omh/1752/-/raw/main/schemas/utility/time-interval-1.0.json` | `e80026d3cc51a61c6f653467c1390a73d01c370e81e931cab3983dd86c4c9961` |
| `ieee/duration-unit-value-1.0.json` | `https://w3id.org/ieee/ieee-1752-schema/duration-unit-value-1.0.json` | `https://opensource.ieee.org/omh/1752/-/raw/main/schemas/utility/duration-unit-value-1.0.json` | `45c1c776141fdc8de4782d340d782638b06ebe990ae3fee3429fff16011b5cfb` |
| `ieee/descriptive-statistic-1.0.json` | `https://w3id.org/ieee/ieee-1752-schema/descriptive-statistic-1.0.json` | `https://opensource.ieee.org/omh/1752/-/raw/main/schemas/utility/descriptive-statistic-1.0.json` | `24f0083c3d048f02ee9913efaee15fbd97326849efb9b6b6ef5f77ac6711d16e` |

## Particularidades de los ficheros oficiales
- Los `*.x.json` de `openmhealth/schemas` son enlaces simbólicos de git: se guarda el contenido de la versión a la que apuntan, con el nombre `x` que usan los `$ref`.
- Los `$id` de IEEE 1752 no llevan versión (p. ej., `.../unit-value.json`), aunque los `$ref` piden `unit-value-1.0.json`.
- El `$id` oficial de `temporal-relationship-to-sleep-1.0.json` tiene una errata (`penmhealth` en vez de `openmhealth`).
- Por esas tres razones, `validator.py` registra cada esquema por la URI de su ruta y, además, por su `$id`.
