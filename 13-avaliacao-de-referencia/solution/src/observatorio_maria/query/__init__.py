"""Pacote de validação e execução de consultas a dados do catálogo."""

from observatorio_maria.query.errors import QueryValidationError
from observatorio_maria.query.execution import (
    QueryResult,
    ResultStore,
    execute_readonly_query,
    infer_column_types,
    sanitize_purpose,
    serialize_value,
)
from observatorio_maria.query.match_text import (
    normalize_term,
    rewrite_match_text,
)
from observatorio_maria.query.sanitization import (
    format_untrusted_data_xml,
    mask_value,
    sanitize_untrusted_text,
)
from observatorio_maria.query.tool import QueryRunner
from observatorio_maria.query.validator import (
    QuerySchema,
    build_query_schema,
    validate_query,
)

__all__ = [
    'QueryResult',
    'QueryRunner',
    'ResultStore',
    'execute_readonly_query',
    'format_untrusted_data_xml',
    'mask_value',
    'infer_column_types',
    'sanitize_purpose',
    'sanitize_untrusted_text',
    'serialize_value',
    'QuerySchema',
    'QueryValidationError',
    'build_query_schema',
    'normalize_term',
    'rewrite_match_text',
    'validate_query',
]
