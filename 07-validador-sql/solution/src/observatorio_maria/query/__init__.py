"""Pacote de validação de consultas a dados do catálogo."""

from observatorio_maria.query.errors import QueryValidationError
from observatorio_maria.query.match_text import (
    normalize_term,
    rewrite_match_text,
)
from observatorio_maria.query.validator import (
    QuerySchema,
    build_query_schema,
    validate_query,
)

__all__ = [
    'QuerySchema',
    'QueryValidationError',
    'build_query_schema',
    'normalize_term',
    'rewrite_match_text',
    'validate_query',
]
