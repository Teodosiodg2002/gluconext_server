# TFM (US #7, tarea #9): las reglas que dicen qué modelo le toca a cada paciente.
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Model:
    """Un modelo admitido. Su nombre es neutro: no dice para quién es."""

    name: str
    file: Path
    instructions: dict  # cómo se usa; tampoco dicen para quién es
    created: date
    sex: str | None  # para quién es; sin sexo es el general, que vale para todos


def select_model(models: list[Model], sex: str | None) -> Model | None:
    """El modelo para el sexo del paciente; si no hay o no se sabe, el general; si tampoco, ninguno."""
    own = [model for model in models if model.sex and model.sex == sex]
    general = [model for model in models if model.sex is None]
    # Si valen varios, el de la fecha más reciente en su ficha; con la misma fecha, el último por nombre.
    return max(own or general, key=lambda model: (model.created, model.name), default=None)
