# TFM (US #7, tarea #11): tests de abrir un modelo y predecir. Todas las lecturas son inventadas.
import hashlib
from pathlib import Path

import keras
import numpy as np
import pytest
from keras import layers

from application.service.glucose_model import GlucoseModel, UnusableModel

RISING = [112, 118, 127, 139, 152, 166, 179, 190]
WEIGHTS = [0.01, 0.02, 0.03, 0.04, 0.05, 0.1, 0.25, 0.5]


def save(network, folder):
    path = folder / "modelo.h5"
    network.save(path)
    return path.read_bytes()


def instructions(file, **changes):
    """Las instrucciones que da el selector. Los argumentos cambian alguna."""
    return {
        "sha256": hashlib.sha256(file).hexdigest(),
        "savedAs": "full",
        "inputVariables": ["glucose"],
        "inputOrder": "oldest-first",
        "windowLength": 8,
        "intervalMinutes": 15,
        "normalization": "none",
        "horizonSteps": 4,
    } | changes


@pytest.fixture
def weighted_sum(tmp_path):
    """Un modelo cuya cuenta se puede hacer a mano: cada lectura por su peso, y sumar 5."""
    network = keras.Sequential([keras.Input((8,)), layers.Dense(1)])
    network.set_weights([np.array(WEIGHTS)[:, None], np.array([5.0])])
    return save(network, tmp_path)


def by_hand(readings):
    return round(sum(weight * reading for weight, reading in zip(WEIGHTS, readings)) + 5, 2)


def test_prediction_is_the_sum_done_by_hand(weighted_sum):
    model = GlucoseModel(weighted_sum, instructions(weighted_sum))
    assert model.predict(RISING) == by_hand(RISING)
    assert (model.window_length, model.minutes_ahead) == (8, 60)


def test_readings_are_turned_around_if_the_model_wants_the_newest_first(weighted_sum):
    model = GlucoseModel(weighted_sum, instructions(weighted_sum, inputOrder="newest-first"))
    assert model.predict(RISING) == by_hand(RISING[::-1]) != by_hand(RISING)


def test_readings_are_rounded_to_one_decimal_as_in_training(weighted_sum):
    model = GlucoseModel(weighted_sum, instructions(weighted_sum))
    exact, rounded = [r + 0.34 for r in RISING], [r + 0.3 for r in RISING]
    assert model.predict(exact) == by_hand(rounded) != by_hand(exact)


# Las tres arquitecturas del programa que venía con los modelos y una que no está en él.
ARCHITECTURES = {
    "lstm": (8, lambda: [keras.Input((8, 1)), layers.LSTM(16, dropout=0.1), layers.Dense(1)]),
    "lineal": (8, lambda: [keras.Input((8,)), layers.Dense(1)]),
    "convolucional": (8, lambda: [
        keras.Input((8, 1)), layers.Conv1D(16, 2, activation="relu", padding="same"),
        layers.MaxPooling1D(2, padding="same"), layers.Flatten(), layers.Dense(1),
    ]),
    "dos GRU con 12 lecturas": (12, lambda: [
        keras.Input((12, 1)), layers.GRU(8, return_sequences=True), layers.GRU(4), layers.Dense(1),
    ]),
}


@pytest.mark.parametrize("name", ARCHITECTURES)
def test_any_architecture_is_opened_without_changing_the_code(name, tmp_path):
    window, build = ARCHITECTURES[name]
    network = keras.Sequential(build())
    file = save(network, tmp_path)
    readings = [100 + 5 * i for i in range(window)]
    expected = network(np.reshape(readings, (1, *network.input_shape[1:])).astype("float32"), training=False)
    model = GlucoseModel(file, instructions(file, windowLength=window))
    assert model.predict(readings) == pytest.approx(float(expected[0, 0]), abs=0.01)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"savedAs": "weights"}, "solo trae los pesos"),
        ({"inputVariables": ["glucose", "insulin"]}, "otros datos"),
        ({"intervalMinutes": 5}, "cada 15 minutos"),
        ({"normalization": "min-max"}, "cambiar las lecturas"),
        ({"sha256": "0" * 64}, "no es el que describe"),
        ({"windowLength": 12}, "no recibe 12 lecturas"),
    ],
)
def test_model_gluconext_cannot_feed_is_rejected(weighted_sum, change, reason):
    with pytest.raises(UnusableModel, match=reason):
        GlucoseModel(weighted_sum, instructions(weighted_sum, **change))


def test_damaged_file_is_rejected():
    file = b"esto no es un modelo"
    with pytest.raises(UnusableModel, match="Keras no puede abrir"):
        GlucoseModel(file, instructions(file))


def test_file_with_only_the_weights_is_rejected_even_if_the_card_says_full(tmp_path):
    network = keras.Sequential([keras.Input((8, 1)), layers.LSTM(4), layers.Dense(1)])
    path = tmp_path / "modelo.weights.h5"
    network.save_weights(path)
    file = path.read_bytes()
    with pytest.raises(UnusableModel, match="Keras no puede abrir"):
        GlucoseModel(file, instructions(file))


def test_file_with_its_own_python_code_is_rejected(tmp_path):
    file = save(keras.Sequential([keras.Input((8,)), layers.Lambda(lambda x: x[:, :1])]), tmp_path)
    with pytest.raises(UnusableModel, match="Keras no puede abrir"):
        GlucoseModel(file, instructions(file))


def test_model_with_two_predictions_is_rejected(tmp_path):
    file = save(keras.Sequential([keras.Input((8,)), layers.Dense(2)]), tmp_path)
    with pytest.raises(UnusableModel, match="una sola predicción"):
        GlucoseModel(file, instructions(file))


@pytest.mark.parametrize("readings", [RISING[1:], RISING + [195], []])
def test_other_number_of_readings_is_an_error(weighted_sum, readings):
    with pytest.raises(ValueError, match="necesita 8 lecturas"):
        GlucoseModel(weighted_sum, instructions(weighted_sum)).predict(readings)


def test_prediction_that_is_not_a_number_is_an_error(weighted_sum):
    with pytest.raises(ValueError, match="no ha dado un número"):
        GlucoseModel(weighted_sum, instructions(weighted_sum)).predict(RISING[:7] + [float("nan")])


# Los modelos recibidos no están en GitHub: allí estas dos pruebas se saltan.
MODELS = Path(__file__).parents[5] / "model-selector" / "modelos"


@pytest.mark.parametrize(("name", "expected"), [("modelo-1", [153.5, 109.2]), ("modelo-2", [153.2, 106.8])])
def test_received_models_predict_the_same_as_the_program_that_came_with_them(name, expected):
    """Los dos ejemplos de predict_glucose.py y lo que contesta ese programa, con un decimal."""
    path = MODELS / name / "modelo.h5"
    if not path.exists():
        pytest.skip("los modelos recibidos no están en este ordenador")
    file = path.read_bytes()
    model = GlucoseModel(file, instructions(file))
    examples = [[110, 115, 121, 128, 136, 143, 149, 154], [180, 172, 163, 151, 140, 128, 117, 105]]
    assert [round(model.predict(example), 1) for example in examples] == expected
