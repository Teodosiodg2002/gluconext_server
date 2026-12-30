# TFM (US #7, tarea #11): tests de las órdenes que se mandan a la base de datos, sin base de datos.
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import OperationalError

from domain.exceptions import AnalyticsStoreUnavailable
from domain.model.analytic_record import AnalyticRecord
from domain.model.criteria import Criteria
from infrastructure.adapter.out.persistence import analytics_sqlalchemy_repository as repository

ROW = SimpleNamespace(
    id=UUID("550e8400-e29b-41d4-a716-446655440000"), study_id="estudio", patient_id="marta", predicted_value=153.2,
    model_name="modelo-2", predicted_at=datetime(2026, 12, 30, 13),
)


@pytest.fixture
def session():
    with patch.object(repository, "get_engine"), patch.object(repository, "Session") as session_class:
        session = MagicMock()
        session_class.return_value.__enter__.return_value = session
        session.execute.return_value.all.return_value = [ROW]
        session.execute.return_value.scalars.return_value.all.return_value = [ROW]
        yield session


def sql(session):
    return session.execute.call_args.args[0].compile(dialect=postgresql.dialect())


def as_dict(record):
    return vars(record)


def test_prediction_is_saved_with_the_name_of_its_model(session):
    record = AnalyticRecord("estudio", "marta", 153.2, "modelo-2", datetime(2026, 12, 30, 13))
    [saved] = repository.AnalyticsSqlAlchemyRepository().save_batch([record])
    statement = sql(session)
    assert str(statement).startswith("INSERT INTO glucose_model_analytics")
    assert "ON CONFLICT ON CONSTRAINT uq_glucose_model_analytics DO NOTHING" in str(statement)
    assert statement.params["model_name_m0"] == "modelo-2"
    assert as_dict(saved) == vars(ROW)
    session.commit.assert_called_once()


def test_search_is_by_the_time_it_was_calculated(session):
    """Por la hora que predice, no saldría en la web hasta una hora después."""
    start, end = datetime(2026, 12, 30, 11), datetime(2026, 12, 30, 12)
    [found] = repository.AnalyticsSqlAlchemyRepository().fetch(Criteria("marta", "estudio", start, end))
    where = str(sql(session)).split("WHERE")[1]
    assert "created_at >=" in where and "created_at <=" in where and "predicted_at" not in where
    assert set(sql(session).params.values()) == {"marta", "estudio", start, end}
    assert as_dict(found) == vars(ROW)


def test_search_without_criteria_has_no_conditions(session):
    repository.AnalyticsSqlAlchemyRepository().fetch(Criteria())
    assert "WHERE" not in str(sql(session))


def test_nothing_to_save(session):
    assert repository.AnalyticsSqlAlchemyRepository().save_batch([]) == []
    session.execute.assert_not_called()


@pytest.mark.parametrize("action", ["save_batch", "fetch"])
def test_database_that_does_not_answer(session, action):
    session.execute.side_effect = OperationalError("", {}, Exception())
    argument = [AnalyticRecord("e", "p", 1, "modelo-1")] if action == "save_batch" else Criteria()
    with pytest.raises(AnalyticsStoreUnavailable):
        getattr(repository.AnalyticsSqlAlchemyRepository(), action)(argument)
