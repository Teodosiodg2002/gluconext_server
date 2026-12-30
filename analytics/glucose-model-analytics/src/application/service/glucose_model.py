# TFM (US #7, tarea #11): abre un modelo completo y predice con él.
# Aquí no está escrita ninguna red: la arquitectura y los pesos vienen en el fichero, y cómo se usa, en su ficha.
import hashlib
import math
import tempfile

import keras
import numpy as np

# GlucoNext guarda las lecturas redondeadas a cuartos de hora (glucose-rounded-processor).
READINGS_INTERVAL_MINUTES = 15
# Los modelos se entrenaron con lecturas de un decimal (predict_glucose.py, el programa que venía con ellos).
READING_DECIMALS = 1


class UnusableModel(ValueError):
    """El modelo no se puede usar. El mensaje dice por qué."""


class GlucoseModel:
    """Un modelo abierto. Recibe el fichero .h5 y las instrucciones que da el selector."""

    def __init__(self, file: bytes, instructions: dict) -> None:
        _check_instructions(instructions)
        if hashlib.sha256(file).hexdigest() != instructions["sha256"].lower():
            raise UnusableModel("el fichero no es el que describe su ficha")
        self.window_length = instructions["windowLength"]
        self.minutes_ahead = instructions["horizonSteps"] * instructions["intervalMinutes"]
        self._newest_first = instructions["inputOrder"] == "newest-first"
        self._network = _open(file)
        self._input_shape = _check_shape(self._network, self.window_length)

    def predict(self, readings: list[float]) -> float:
        """La glucosa prevista, en mg/dL. Las lecturas van de la más antigua a la más reciente."""
        if len(readings) != self.window_length:
            raise ValueError(f"El modelo necesita {self.window_length} lecturas y han llegado {len(readings)}")
        ordered = readings[::-1] if self._newest_first else readings
        values = np.round(np.asarray(ordered, dtype="float64"), READING_DECIMALS)
        prediction = self._network.predict_on_batch(values.astype("float32").reshape(self._input_shape))
        value = float(np.asarray(prediction).item())
        if not math.isfinite(value):
            raise ValueError("El modelo no ha dado un número")
        return round(value, 2)


def _check_instructions(instructions):
    """Rechaza lo que GlucoNext no sabe darle a un modelo: predeciría mal sin avisar."""
    if instructions["savedAs"] != "full":
        raise UnusableModel("solo trae los pesos: hay que guardarlo completo, con su arquitectura")
    if instructions["inputVariables"] != ["glucose"]:
        raise UnusableModel("pide otros datos además de la glucosa")
    if instructions["intervalMinutes"] != READINGS_INTERVAL_MINUTES:
        raise UnusableModel(f"no usa lecturas cada {READINGS_INTERVAL_MINUTES} minutos")
    if instructions["normalization"] != "none":
        raise UnusableModel("pide cambiar las lecturas antes de usarlas")


def _open(file):
    # Keras solo abre ficheros con nombre, y distingue el formato por la extensión.
    with tempfile.NamedTemporaryFile(suffix=".h5") as copy:
        copy.write(file)
        copy.flush()
        try:
            return keras.saving.load_model(copy.name, compile=False)
        except Exception as error:  # Keras lanza errores de muchos tipos si el fichero no vale
            raise UnusableModel(f"Keras no puede abrir el fichero ({type(error).__name__})") from error


def _check_shape(network, window_length):
    """La forma en que la red espera las lecturas de un paciente, si entran las que dice la ficha y sale un número."""
    inputs = [tuple(tensor.shape[1:]) for tensor in network.inputs]
    outputs = [tuple(tensor.shape[1:]) for tensor in network.outputs]
    if inputs not in ([(window_length,)], [(window_length, 1)]) or outputs != [(1,)]:
        raise UnusableModel(f"no recibe {window_length} lecturas o no da una sola predicción")
    return (1, *inputs[0])
