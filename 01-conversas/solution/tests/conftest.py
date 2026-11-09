import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.pool import StaticPool

from observatorio_maria.app import app
from observatorio_maria.database import (
    SessionLocal,
    enable_sqlite_foreign_keys,
    get_session,
)
from observatorio_maria.models import table_registry


@pytest.fixture
async def engine():
    # StaticPool: um único banco em memória compartilhado pela sessão do
    # teste e pelas requisições da API.
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:', poolclass=StaticPool
    )
    enable_sqlite_foreign_keys(engine)
    async with engine.begin() as conn:
        await conn.run_sync(table_registry.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def session(engine):
    async with SessionLocal(bind=engine) as session:
        yield session


@pytest.fixture
async def client(session):
    app.dependency_overrides[get_session] = lambda: session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
async def conversation(client):
    response = await client.post('/conversations', json={'title': 'Bolsas'})
    return response.json()
