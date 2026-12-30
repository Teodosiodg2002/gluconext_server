# TFM (US #7, tarea #9): abre la carpeta de los modelos y admite solo los que traen una ficha completa.
# Cada modelo va en su propia carpeta, con su fichero y su ficha.json. El nombre de esa carpeta es el del modelo.
import hashlib
import json
import logging
from datetime import date
from pathlib import Path

from domain.model_selection import Model

logger = logging.getLogger(__name__)

CARD = "ficha.json"
SEXES = ("female", "male")


def _is_text(value):
    return isinstance(value, str) and value.strip() != ""


def _is_count(value):
    return type(value) is int and value > 0


# Cómo se usa el modelo: lo que tiene que decir la ficha en gluconext.execution y qué se da por bueno.
# Con otras lecturas, o en otro orden, el modelo predeciría mal sin avisar.
EXECUTION = {
    "file": _is_text,
    "sha256": _is_text,
    "savedAs": lambda value: value in ("weights", "full"),
    "inputVariables": lambda value: isinstance(value, list) and value != [],
    "inputOrder": lambda value: value in ("oldest-first", "newest-first"),
    "windowLength": _is_count,
    "intervalMinutes": _is_count,
    "normalization": _is_text,
    "horizonSteps": _is_count,
}


class InvalidModel(ValueError):
    """El modelo no se puede admitir. El mensaje dice por qué."""


def open_folder(folder: Path) -> list[Model]:
    """Los modelos que se admiten. De los demás escribe por qué no, y avisa si falta el general."""
    models = []
    for model_folder in sorted(path for path in folder.iterdir() if path.is_dir()):
        try:
            models.append(_read_model(model_folder))
            logger.info("%s se admite", model_folder.name)
        except InvalidModel as reason:
            logger.warning("%s no se admite: %s", model_folder.name, reason)
    if not any(model.sex is None for model in models):
        logger.warning("falta el modelo general: quien no tenga uno para su sexo se queda sin predicción nueva")
    return models


def _read_model(model_folder):
    card = _read_card(model_folder)
    gluconext = _block(card, "gluconext")
    execution = _block(gluconext, "execution")
    wrong = [field for field, is_valid in EXECUTION.items() if not is_valid(execution.get(field))]
    if wrong:
        raise InvalidModel(f"en su ficha falta o no vale {', '.join(wrong)}")
    return Model(
        name=model_folder.name,
        file=_check_file(model_folder, execution),
        # Ni el nombre del fichero ni lo que se escriba de más: podrían decir para quién es.
        instructions={field: execution[field] for field in EXECUTION if field != "file"},
        created=_read_date(card),
        sex=_read_sex(_block(gluconext, "context").get("conditions")),
    )


def _read_card(model_folder):
    try:
        return json.loads((model_folder / CARD).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise InvalidModel(f"no tiene ficha ({CARD})") from None
    except (OSError, ValueError):
        raise InvalidModel(f"su ficha ({CARD}) no se puede leer") from None


def _block(parent, name):
    """El bloque de la ficha con ese nombre, o uno vacío si no está o no es un bloque."""
    block = parent.get(name) if isinstance(parent, dict) else None
    return block if isinstance(block, dict) else {}


def _check_file(model_folder, execution):
    """El fichero del modelo, si está en su carpeta y es el mismo que describe la ficha."""
    file = model_folder / execution["file"]
    if file.parent != model_folder:
        raise InvalidModel("su fichero tiene que estar en su misma carpeta")
    try:
        fingerprint = hashlib.sha256(file.read_bytes()).hexdigest()
    except (OSError, ValueError):
        raise InvalidModel(f"no está su fichero ({file.name}) o no se puede leer") from None
    if fingerprint != execution["sha256"].lower():
        raise InvalidModel(f"su fichero ({file.name}) no es el que describe la ficha")
    return file


def _read_date(card):
    try:
        return date.fromisoformat(card.get("dateCreated"))
    except (TypeError, ValueError):
        raise InvalidModel("en su ficha falta o no vale dateCreated (AAAA-MM-DD)") from None


def _read_sex(conditions):
    """Para quién es el modelo. Una lista vacía es el general; hoy solo se entiende el sexo (D-005)."""
    if conditions == []:
        return None
    for sex in SEXES:
        if conditions == [{"key": "sex", "op": "eq", "value": sex}]:
            return sex
    raise InvalidModel("no se entiende para quién es (gluconext.context.conditions)")
