import sys
import sysconfig
import typing

import fastapi
import modern_di
import pytest
from starlette.testclient import TestClient

import modern_di_fastapi
from tests.dependencies import Dependencies


@pytest.fixture
async def app() -> fastapi.FastAPI:
    app_ = fastapi.FastAPI()
    container = modern_di.Container(groups=[Dependencies])
    modern_di_fastapi.setup_di(app_, container=container)
    return app_


@pytest.fixture
def client(app: fastapi.FastAPI) -> typing.Iterator[TestClient]:
    with TestClient(app=app) as test_client:
        yield test_client


@pytest.fixture(scope="session", autouse=True)
def _check_gil_after_tests() -> typing.Iterator[None]:
    yield
    assert (
        sys.version_info < (3, 13) or not sysconfig.get_config_var("Py_GIL_DISABLED") or not sys._is_gil_enabled()  # noqa: SLF001
    ), "GIL was enabled during the test session"
