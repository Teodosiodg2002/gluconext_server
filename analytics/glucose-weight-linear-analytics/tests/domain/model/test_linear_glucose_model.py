import pytest

from application.service.linear_glucose_model import (
    LINEAR_BIAS,
    LINEAR_WEIGHTS,
    predict_linear_glucose,
)


def test_predict_linear_glucose_example_ramp():
    # Arrange
    readings = [100.0, 102.0, 105.0, 110.0, 115.0, 118.0, 120.0, 122.0]
    # Act
    result = predict_linear_glucose(readings)
    expected = round(
        sum(w * x for w, x in zip(LINEAR_WEIGHTS, readings)) + LINEAR_BIAS,
        2,
    )
    # Assert
    assert result == expected


def test_predict_linear_glucose_wrong_length():
    # Arrange
    # Assert
    with pytest.raises(ValueError, match="Expected exactly 8"):
        predict_linear_glucose([100.0, 110.0])
