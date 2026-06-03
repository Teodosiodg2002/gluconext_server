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
    os.environ["RABBIT_HOST"] = "localhost"
    os.environ["RABBIT_PORT"] = "5672"
    os.environ["RABBIT_USER"] = "guest"
    os.environ["RABBIT_PASSWORD"] = "guest"

    from sqlalchemy import text
    from sqlalchemy.orm import Session

    from infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository import (
        get_engine,
        reset_engine_for_tests,
    )

    reset_engine_for_tests()
    with Session(get_engine()) as session:
        session.execute(
            text(
                """
                DO $$ BEGIN
                    ALTER TABLE processed_glucose_rounded
                    ADD CONSTRAINT uq_processed_glucose_patient_study_rounded
                    UNIQUE (patient_id, study_id, measured_at_rounded);
                EXCEPTION
                    WHEN duplicate_object THEN NULL;
                END $$;
                """
            )
        )
        session.commit()
    yield
    reset_engine_for_tests()


@pytest.fixture(autouse=True)
def clean_processed_glucose_rounded_table(configure_database):
    from sqlalchemy import text
    from sqlalchemy.orm import Session

    from infrastructure.adapter.out.persistence.glucose_sqlalchemy_repository import (
        get_engine,
    )

    with Session(get_engine()) as session:
        session.execute(text("TRUNCATE TABLE processed_glucose_rounded"))
        session.commit()
