from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column, registry

table_registry = registry()


def utcnow() -> datetime:
    # Timestamps gerados na aplicação têm precisão de microssegundos,
    # o que garante ordenação estável mesmo no SQLite.
    return datetime.now(UTC)


class UTCDateTime(TypeDecorator):
    """DateTime sempre com fuso UTC, inclusive no SQLite (que o descarta)."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_result_value(self, value, dialect):  # noqa: PLR6301
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


# TODO: modele a tabela "conversations" como dataclass mapeada, com id
# (UUID), title (opcional, até 200 caracteres), created_at e updated_at.
# Use utcnow e UTCDateTime; updated_at muda a cada atualização.
