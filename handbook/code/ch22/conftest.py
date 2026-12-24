import psycopg
import pytest

from pgtools import server


@pytest.fixture(scope="session")
def pg():
    with server() as dsn, psycopg.connect(dsn, autocommit=True) as conn:
        yield conn
