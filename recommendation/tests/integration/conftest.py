import os

import pytest

pytest.importorskip("testcontainers")

from testcontainers.postgres import PostgresContainer


def _docker_available() -> bool:
    try:
        import docker

        docker.from_env().ping()
        return True
    except Exception:
        return False


@pytest.fixture(scope="session")
def postgres_container():
    if not _docker_available():
        pytest.skip("Docker no está disponible para Testcontainers")
    with PostgresContainer("postgres:17-alpine") as postgres:
        yield postgres


@pytest.fixture(scope="session")
def configure_database(postgres_container):
    os.environ["DB_USER"] = postgres_container.username
    os.environ["DB_PASSWORD"] = postgres_container.password
    os.environ["DB_HOST"] = postgres_container.get_container_host_ip()
    os.environ["DB_PORT"] = str(postgres_container.get_exposed_port(5432))
    os.environ["DB_NAME"] = postgres_container.dbname

    from infrastructure.adapter.out.persistence.recommendation_sqlalchemy_repository import (
        reset_engine_for_tests,
    )

    reset_engine_for_tests()
    yield
    reset_engine_for_tests()


@pytest.fixture(autouse=True)
def clean_recommendations_table(configure_database):
    from sqlalchemy import text
    from sqlalchemy.orm import Session

    from infrastructure.adapter.out.persistence.recommendation_sqlalchemy_repository import (
        get_engine,
    )

    with Session(get_engine()) as session:
        session.execute(text("TRUNCATE TABLE recommendations"))
        session.commit()
