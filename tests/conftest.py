import os
from pathlib import Path
import subprocess
import sys

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(scope="session")
def postgres_url():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url or make_url(url).drivername != "postgresql+asyncpg":
        pytest.fail("Set TEST_DATABASE_URL to a dedicated PostgreSQL database.", pytrace=False)

    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setenv("DATABASE_URL", url)
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=Path(__file__).resolve().parents[1],
            check=True,
        )
        yield url


@pytest.fixture
async def client(postgres_url):
    from main import app

    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as test_client:
            yield test_client


@pytest.fixture
async def postgres_engine(postgres_url):
    engine = create_async_engine(postgres_url)
    try:
        yield engine
    finally:
        await engine.dispose()
