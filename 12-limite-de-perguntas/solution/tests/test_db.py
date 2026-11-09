from sqlalchemy import select, text

from observatorio_maria.database import get_session
from observatorio_maria.models import Conversation, Message, MessageRole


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


async def test_delete_conversation_cascades_to_messages(session):
    """Motivo de enable_sqlite_foreign_keys em database.py.

    O SQLite ignora ON DELETE CASCADE sem PRAGMA foreign_keys=ON: apagar a
    conversa deixaria mensagens órfãs. Este teste quebra sem o PRAGMA.
    """
    conversation = Conversation(title='Teste')
    session.add(conversation)
    await session.flush()
    session.add(
        Message(
            conversation_id=conversation.id,
            role=MessageRole.USER,
            content=[{'type': 'text', 'text': 'Oi'}],
        )
    )
    await session.commit()

    await session.delete(conversation)
    await session.commit()

    assert (await session.scalars(select(Message))).all() == []
