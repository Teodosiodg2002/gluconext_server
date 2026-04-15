"""Linear model parameters (Keras) and prediction over 8 readings (x1 oldest -> x8 latest)."""

# Weights and bias extracted from the trained model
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
            f"Expected exactly {REQUIRED_READINGS} readings, "
            f"but received {len(historical_readings)}."
        )
    raw = sum(w * x for w, x in zip(LINEAR_WEIGHTS, historical_readings)) + LINEAR_BIAS
    return round(raw, 2)
