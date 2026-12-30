# TFM (US #7, tarea #11): la tabla se escribe dos veces, en el .sql que la crea y en el código. Aquí se comparan.
import re
from pathlib import Path

from sqlalchemy import UniqueConstraint

from infrastructure.adapter.out.entity.analytic_entity import AnalyticEntity

SQL = Path(__file__).parents[3] / "infrastructure/deployment/postgres/init-glucose-model-analytics.sql"
CREATE = re.search(r"CREATE TABLE IF NOT EXISTS (\w+) \((.*?)\n\);", SQL.read_text(encoding="utf-8"), re.S)
TABLE = AnalyticEntity.__table__


def names(text):
    return [name.strip() for name in text.split(",")]


def test_both_tables_have_the_same_name_and_columns():
    columns = re.findall(r"^    (?!CONSTRAINT)(\w+) ", CREATE[2], re.M)
    assert CREATE[1] == TABLE.name
    assert sorted(columns) == sorted(column.name for column in TABLE.columns)


def test_every_prediction_has_the_name_of_its_model():
    assert "    model_name TEXT NOT NULL,\n" in CREATE[2]
    assert not TABLE.columns["model_name"].nullable


def test_repeated_predictions_are_recognised_by_the_same_rule():
    [rule] = [c for c in TABLE.constraints if isinstance(c, UniqueConstraint)]
    [(name, columns)] = re.findall(r"CONSTRAINT (\w+) UNIQUE \((.*?)\)", CREATE[2])
    assert (rule.name, [column.name for column in rule.columns]) == (name, names(columns))
