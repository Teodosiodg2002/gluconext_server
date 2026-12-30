# glucose-model-analytics

TFM (US #7, tarea #11). Predice la glucosa con el modelo que le toca a cada paciente. Sale de `glucose-weight-linear-analytics` y se parece a ella; aquí se explica lo que cambia.

## Qué hace

1. Recibe el aviso de que un paciente tiene una lectura nueva, por su propia cola (`analytics_glucose_model_queue`).
2. Pregunta al selector (`model-selector`) qué modelo le toca. Solo le dice qué paciente es.
3. Descarga ese modelo y lo abre. Lo hace una vez: después lo tiene guardado en memoria, hasta que cambien su fichero o su ficha.
4. Pide al Data API Composer las lecturas que necesita ese modelo y predice.
5. Guarda la predicción con el nombre del modelo y la manda a Recommendation, sin ese nombre.

## En qué se diferencia de la lineal

| | Lineal | Esta |
|---|---|---|
| El modelo | Nueve números en el código | Un fichero que da el selector |
| Cuántas lecturas usa | 8 | Las que diga el modelo |
| Si falta una lectura en medio | Predice igual | No predice |
| Se busca por | La hora que predice | La hora en que se calculó, como la media |
| Varios avisos juntos de un paciente | Varias predicciones | Una |
| Si algo falla | Lo repite | Solo lo repite si falla la base de datos |

## Cuándo no hay predicción

- El paciente no tiene modelo, o el suyo no se puede usar (se avisa una vez, con el motivo).
- El selector no contesta. No se elige otro modelo: se prueba de nuevo con la próxima lectura.
- No hay bastantes lecturas seguidas.

Los avisos no dicen qué modelo usa cada paciente, porque del nombre se puede deducir su sexo.

## Variables de entorno

Las mismas que la lineal, y estas:

| Variable | Descripción |
|---|---|
| `MODEL_SELECTOR_HOST` | Dónde está el selector |
| `MODEL_SELECTOR_PORT` | Su puerto |
| `MODEL_SELECTOR_TIMEOUT_SECONDS` | Cuánto se le espera (por defecto, `10.0`) |

## Contenedor y base de datos

- Su contenedor sale de `python:3.12-slim`, porque TensorFlow no tiene paquete para alpine, el de las demás Analytics.
- Su tabla la crea `infrastructure/deployment/postgres/init-glucose-model-analytics.sql`.
- Ni ella ni su base de datos publican ningún puerto: guardan qué modelo usa cada paciente.
- Está en `docker-compose.yml`. En Swarm (`docker-stack.yml`) no está, como el selector.
- Su volumen, `timescaledb-glucose-model-analytics-<perfil>`, tiene que existir antes de encenderla. `deployment.sh` lo crea.

## Pruebas

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

Necesita Python 3.12. Las dos pruebas con los modelos recibidos se saltan si no están en `model-selector/modelos`, y las de `tests/integration`, si no hay Docker.
