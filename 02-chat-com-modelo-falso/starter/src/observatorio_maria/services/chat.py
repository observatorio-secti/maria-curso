import json
from typing import Annotated

from fastapi import Depends
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
)
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from observatorio_maria.database import get_session
from observatorio_maria.llm.prompts import MARIA_SYSTEM_PROMPT
from observatorio_maria.llm.registry import (
    ModelRegistry,
    ModelTier,
    get_model_registry,
)
from observatorio_maria.models import (
    Conversation,
    Message,
    MessageRole,
)
from observatorio_maria.schemas import TextBlock

AUTO_TITLE_MAX_LENGTH = 60

# Nível usado nas respostas do chat. Decisão interna: não é exposta nem
# configurável por clientes da API.
CHAT_MODEL_TIER = ModelTier.MEDIUM


class ModelInvocationError(Exception):
    """O modelo de linguagem falhou ao gerar a resposta."""


def blocks_to_text(blocks: list[dict]) -> str:
    """Converte blocos persistidos no texto enviado ao modelo."""
    parts = [
        block['text'] if block.get('type') == 'text' else json.dumps(block)
        for block in blocks
    ]
    return '\n\n'.join(parts)


def to_langchain_message(message: Message) -> BaseMessage:
    text = blocks_to_text(message.content)
    if message.role == MessageRole.USER:
        return HumanMessage(text)
    return AIMessage(text)


def auto_title(content: str) -> str:
    title = ' '.join(content.split())
    if len(title) <= AUTO_TITLE_MAX_LENGTH:
        return title
    return title[: AUTO_TITLE_MAX_LENGTH - 1].rstrip() + '…'


async def get_history(
    session: AsyncSession, conversation: Conversation
) -> list[Message]:
    """Mensagens da conversa em ordem cronológica (não usa o modelo)."""
    # TODO: selecione as mensagens da conversa ordenadas por created_at.
    raise NotImplementedError


class ChatService:
    def __init__(self, session: AsyncSession, registry: ModelRegistry):
        self.session = session
        self.registry = registry

    async def send_message(
        self, conversation: Conversation, content: str
    ) -> tuple[Message, Message]:
        # TODO: monte o prompt (sistema + histórico + pergunta), chame o
        # modelo do nível CHAT_MODEL_TIER e grave as duas mensagens só
        # depois da resposta. Falha do modelo vira ModelInvocationError.
        # Na primeira mensagem, defina o título com auto_title.
        raise NotImplementedError


def get_chat_service(
    session: Annotated[AsyncSession, Depends(get_session)],
    registry: Annotated[ModelRegistry, Depends(get_model_registry)],
) -> ChatService:
    return ChatService(session, registry)
