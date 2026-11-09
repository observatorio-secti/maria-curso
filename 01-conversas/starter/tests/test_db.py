from sqlalchemy import text

from observatorio_maria.database import get_session


async def test_database_connection(session):
    """Garante que o driver assíncrono (aiosqlite) está instalado.

    A Maria nasceu assíncrona (commit 16d8237) porque cada resposta vai
    esperar segundos pelo modelo: uma stack síncrona prenderia um worker
    por pergunta.
    """
    result = await session.scalar(text('SELECT 1'))

    assert result == 1


async def test_get_session():
    """A dependência real, sem override, também precisa abrir sessão."""
    session_generator = get_session()
    session = await anext(session_generator)

    assert session is not None
    await session_generator.aclose()
