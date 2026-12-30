# TFM (US #7, tarea #11): tests de pedir las lecturas al Data API Composer, que aquí es de mentira.
import json
from datetime import datetime

import httpx
import pytest

from domain.model.data_search_query import DataSearchQuery
from infrastructure.adapter.out.config.http_config import HttpApiConfig
from infrastructure.adapter.out.http.data_source_http_repository import DataSourceHttpRepository

READINGS = {"data": [{"glucoseValue": 110.0, "measuredAtRounded": 1798628400000}]}


def query(patient, limit=8):
    return DataSearchQuery("estudio", patient, datetime(2026, 12, 30, 10), datetime(2026, 12, 30, 12), limit)


@pytest.fixture
def composer():
    asked = []

    def answer(request):
        body = json.loads(request.content)
        asked.append((request.url.path, body))
        if request.url.path.endswith("/batch"):
            return httpx.Response(200, json={"results": [READINGS] * len(body["queries"])})
        return httpx.Response(200, json=READINGS)

    repository = DataSourceHttpRepository(HttpApiConfig(data_api_composer_host="composer", data_api_composer_port=80))
    repository._client = httpx.Client(transport=httpx.MockTransport(answer), base_url="http://composer")
    return repository, asked


def test_one_patient_asks_for_as_many_readings_as_the_model_needs(composer):
    repository, asked = composer
    [response] = repository.search_data_batch([query("luis", limit=12)])
    assert response.data[0].glucose_value == 110
    [(path, body)] = asked
    assert path == "/api/data-queries"
    assert body == {
        "patientId": "luis", "studyId": "estudio", "dataTypes": ["glucose_rounded"], "limit": 12,
        "startDate": "2026-12-30T10:00:00", "endDate": "2026-12-30T12:00:00",
    }


def test_several_patients_go_in_groups_and_each_keeps_its_limit(composer):
    repository, asked = composer
    queries = [query(f"paciente-{i}", limit=i + 1) for i in range(30)]
    assert len(repository.search_data_batch(queries)) == 30
    assert [path for path, _ in asked] == ["/api/data-queries/batch"] * 2
    sent = [q for _, body in asked for q in body["queries"]]
    assert [(q["patientId"], q["limit"]) for q in sent] == [(f"paciente-{i}", i + 1) for i in range(30)]


def test_nothing_to_ask(composer):
    repository, asked = composer
    assert repository.search_data_batch([]) == asked == []


@pytest.mark.parametrize("patients", [1, 2])
@pytest.mark.parametrize("failure", [500, httpx.ConnectError("no hay nadie")])
def test_errors_are_passed_on(composer, patients, failure):
    repository, _ = composer

    def fail(request):
        if isinstance(failure, Exception):
            raise failure
        return httpx.Response(failure)

    repository._client = httpx.Client(transport=httpx.MockTransport(fail), base_url="http://composer")
    with pytest.raises(httpx.HTTPError):
        repository.search_data_batch([query("luis")] * patients)


def test_client_is_opened_when_needed_and_closed():
    repository = DataSourceHttpRepository(HttpApiConfig(data_api_composer_host="composer", data_api_composer_port=80))
    client = repository._get_client()
    assert repository._get_client() is client
    repository.close()
    assert client.is_closed
