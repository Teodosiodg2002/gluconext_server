# TFM (US #7, tarea #11): tests del arranque, con todo lo de fuera imitado.
import logging
from unittest.mock import patch

from fastapi.testclient import TestClient

import app_factory
import main


def test_app_starts_the_consumer_and_closes_everything_at_the_end(monkeypatch):
    for name in ("RABBIT_HOST", "RABBIT_USER", "RABBIT_PASSWORD"):
        monkeypatch.setenv(name, "x")
    monkeypatch.setenv("RABBIT_PORT", "5672")
    with (
        patch.object(app_factory, "ModelSelectorHttp") as selector,
        patch.object(app_factory, "DataSourceHttpRepository") as source,
        patch.object(app_factory, "AnalyticsSqlAlchemyRepository") as store,
        patch.object(app_factory, "RabbitChannelProvider") as rabbit,
        patch.object(app_factory, "run_analytics_scheduler") as scheduler,
    ):
        store.return_value.fetch.return_value = []
        with TestClient(app_factory.build_app()) as client:
            assert client.post("/api/analytics-queries", json={}).json() == []
            [service] = scheduler.call_args.args
            assert service.model_selector is selector.return_value
            assert service.data_source_repository is source.return_value
        for resource in (selector, source, rabbit):
            resource.return_value.close.assert_called_once()


def test_addresses_visited_are_not_logged():
    """En la dirección del fichero va el nombre del modelo."""
    with patch.object(main, "build_app"), patch.object(main.uvicorn, "run") as run:
        main.main()
    assert run.call_args.kwargs["port"] == 6010
    assert not logging.getLogger("httpx").isEnabledFor(logging.INFO)
