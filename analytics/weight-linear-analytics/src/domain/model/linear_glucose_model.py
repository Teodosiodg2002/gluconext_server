"""Parámetros del modelo lineal (Keras) y predicción sobre 8 lecturas (x1 antigua → x8 reciente)."""

# Pesos y sesgo extraídos del modelo entrenado
LINEAR_WEIGHTS: tuple[float, ...] = (
    0.043323018,
    -0.042692296,
    -0.06836648,
    0.29572073,
    -0.87264186,
    1.5070925,
    -2.7938073,
    2.8550856,
)
LINEAR_BIAS: float = 6.68784761428833
REQUIRED_READINGS = len(LINEAR_WEIGHTS)


def predict_linear_glucose(historical_readings: list[float]) -> float:
    if len(historical_readings) != REQUIRED_READINGS:
        raise ValueError(
            f"Se esperaban exactamente {REQUIRED_READINGS} lecturas, "
            f"pero se recibieron {len(historical_readings)}."
        )
    raw = sum(w * x for w, x in zip(LINEAR_WEIGHTS, historical_readings)) + LINEAR_BIAS
    return round(raw, 2)
