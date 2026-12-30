# model-selector

Dice qué modelo de predicción le toca a cada paciente. Quien va a predecir le dice qué paciente es, y recibe el nombre del modelo y cómo se usa; el sexo del paciente no sale de aquí.

> TFM, US #7, tareas #9 y #10.

## Qué hace

1. **Al arrancar, abre la carpeta de los modelos** (`src/infrastructure/model_folder.py`) y admite solo los que se pueden usar: los que traen una ficha completa y un fichero que no ha cambiado. De los demás avisa.
2. **Cuando le preguntan, busca en CARP el sexo del paciente** (`src/infrastructure/carp_participants.py`).
3. **Elige** (`src/domain/model_selection.py`): el modelo para ese sexo; si no hay o no se sabe, el general; si tampoco hay general, ninguno.
4. **Contesta** (`src/infrastructure/model_router.py`).

Para quién es cada modelo lo dice su ficha, no el código: para añadir uno se copia su carpeta y se reinicia el programa.

## Las dos preguntas

Escucha en el puerto 6012, solo dentro de la red de GlucoNext: no publica ningún puerto, porque de su respuesta se puede deducir el sexo del paciente.

**Qué modelo le toca a un paciente:** `POST /api/model-queries`

```json
{"patientId": "11111111-1111-4111-8111-111111111111"}
```

```json
{
  "model": {
    "name": "modelo-2",
    "instructions": {
      "sha256": "3f1a9c0b…", "savedAs": "weights", "inputVariables": ["glucose"], "inputOrder": "oldest-first",
      "windowLength": 8, "intervalMinutes": 15, "normalization": "none", "horizonSteps": 4
    }
  }
}
```

- Si no hay modelo para él: `{"model": null}`.
- Si CARP no contesta: error 503. No elige el general, porque un fallo no es lo mismo que no saber el sexo; quien pregunta puede volver a intentarlo.

**El fichero de un modelo:** `GET /api/models/modelo-2/file`. Con la huella (`sha256`) se comprueba que ha llegado entero.

## De dónde sale el sexo

De la ficha del participante en CARP, si su estudio lleva la pregunta `dk.cachet.carp.input.sex` y alguien la ha contestado. Se lee de la tabla `participant_groups`, con una conexión que no puede escribir y que trae solo esa respuesta. Toca el modelo general si:

- el estudio no lo pregunta, nadie ha contestado o el paciente no está en CARP;
- la respuesta es `Intersex`, porque no hay modelo para ella;
- el paciente está en dos estudios que se contradicen;
- hay varias personas en su grupo, porque no se sabe de quién es la respuesta.

## La carpeta

```
modelos/
├── modelo-1/
│   ├── ficha.json
│   └── pesos.h5
└── modelo-2/
    ├── ficha.json
    └── pesos.h5
```

- **El nombre de la carpeta es el del modelo.** Se guarda con cada predicción, así que no se cambia ni se usa para otro.
- **Ni la carpeta ni el fichero dicen para quién es.** Eso va solo en la ficha, que no sale del selector.
- **Los modelos no se suben a GitHub** (`modelos/.gitignore`) mientras su licencia esté por definir. Sin ninguno, el programa arranca y contesta que no hay modelo.

## Qué tiene que decir la ficha

Si falta algo de esta tabla, o no se entiende, el modelo no se admite.

| Campo | Qué dice | Qué vale |
|---|---|---|
| `dateCreated` | Cuándo se hizo el modelo | `AAAA-MM-DD` |
| `gluconext.execution.file` | Cómo se llama su fichero | Un nombre, en su misma carpeta |
| `gluconext.execution.sha256` | La huella del fichero: si cambia, ya no coincide | Lo que da `sha256sum pesos.h5` |
| `gluconext.execution.savedAs` | Si el fichero trae solo los pesos o el modelo entero | `weights` o `full` |
| `gluconext.execution.inputVariables` | Qué datos entran, en su orden | Una lista, como `["glucose"]` |
| `gluconext.execution.inputOrder` | Si la primera lectura es la más antigua o la más nueva | `oldest-first` o `newest-first` |
| `gluconext.execution.windowLength` | Cuántas lecturas entran | Un número entero |
| `gluconext.execution.intervalMinutes` | Cuántos minutos hay entre dos lecturas | Un número entero |
| `gluconext.execution.normalization` | Qué se hace con las lecturas antes de dárselas | Un texto; si no se hace nada, `none` |
| `gluconext.execution.horizonSteps` | A cuántas lecturas vista predice | Un número entero |
| `gluconext.context.conditions` | Para quién es | `[]` es el general; si no, `[{"key": "sex", "op": "eq", "value": "female"}]` o `male` |

Los demás campos de la ficha (autor, licencia, métricas…) no se comprueban.

## Los siete casos

| Caso | Sexo del paciente | Modelos en la carpeta | Responde |
|---|---|---|---|
| 1 | no se sabe | general y femenino | el general |
| 2 | mujer | general y femenino | el femenino |
| 3 | hombre | general y femenino | el general |
| 4 | mujer | solo el general | el general |
| 5 | mujer | general y un femenino sin ficha | el general |
| 6 | no se sabe | solo el femenino | ninguno |
| 7 | mujer | general y dos femeninos | el femenino con la fecha más reciente en su ficha |

Con dos generales también gana el más reciente. Si dos tienen la misma fecha, va el último por nombre.

## Qué deja escrito

- **Al arrancar:** qué modelos admite, cuáles no y por qué, y si falta el general.
- **Si CARP no contesta:** un aviso, sin decir por qué paciente se preguntaba.
- **De cada pregunta, nada:** ni el paciente, ni el modelo, ni la línea por petición que escriben los demás programas. Con las horas de las lecturas se podría adivinar de quién es cada una.

## Pruebas

Desde esta carpeta, con las librerías de `requirements.txt` y `requirements-dev.txt` instaladas:

```bash
pytest
```

Solo los siete casos, uno por línea:

```bash
pytest -v --no-cov -k seven_cases
```

La consulta a CARP, contra un PostgreSQL de verdad (necesita Docker):

```bash
pytest --no-cov -m integration
```
