import sqlite3

import pytest

from observatorio_maria.catalog.drift import check_datasource
from observatorio_maria.catalog.introspection import introspect
from observatorio_maria.catalog.observed import (
    is_text_type,
    refresh_observed_values,
)
from observatorio_maria.catalog.sync import load_entities, sync_datasource
from observatorio_maria.models import (
    CatalogColumn,
    ColumnAccess,
    SchemaStatus,
)

DATA = """
INSERT INTO instituicoes VALUES (1, 'Universidade A', 'UA'),
                                (2, 'Universidade B', NULL);
INSERT INTO pesquisadores VALUES (1, 'Ana', NULL), (2, 'Bia', NULL),
                                 (3, 'Caio', NULL), (4, 'Duda', NULL);
INSERT INTO bolsas VALUES (1, 'REGULAR', 1, 1), (2, 'REGULAR', 2, 1),
                          (3, 'DESCARTADA', 3, 2), (4, 'RESOLVIDA', 4, 2);
"""


def run_on_source(source_db, script):
    with sqlite3.connect(source_db) as conn:
        conn.executescript(script)


@pytest.fixture
async def catalog(session, datasource, source_db):
    """Fonte sincronizada com tudo visível e consultável."""
    run_on_source(source_db, DATA)
    url = f'sqlite+aiosqlite:///{source_db}'
    await sync_datasource(
        session, datasource, await introspect(url, datasource.schemas)
    )
    for entity in await load_entities(session, datasource.id):
        entity.visible = entity.queryable = True
        for column in entity.columns:
            column.visible = True
    await session.commit()
    return datasource


async def column(session, entity_name, column_name) -> CatalogColumn:
    entities = await load_entities(session, 'origem')
    entity = next(e for e in entities if e.name == entity_name)
    return next(c for c in entity.columns if c.name == column_name)


def test_text_types():
    """Só colunas de texto têm valores lidos da origem."""
    assert is_text_type('VARCHAR(20)')
    assert is_text_type('text')
    assert is_text_type('CHARACTER VARYING')
    assert not is_text_type('INTEGER')
    assert not is_text_type('TIMESTAMP')
    assert not is_text_type(None)


async def test_categorical_column_is_read(session, catalog):
    """Valores reais da origem substituem a suposição do YAML.

    Motivo (add-valores-observados-no-catalogo): 'Quantas bolsas de
    doutorado?' gerou `modalidade = 'Doutorado'` e voltou NULL. O valor
    real era 'Doutorado - Cotas'. O modelo seguiu o catálogo, e o
    catálogo estava errado.
    """
    report = await refresh_observed_values(session, catalog)

    status = await column(session, 'bolsas', 'status')
    assert status.observed_values == ['DESCARTADA', 'REGULAR', 'RESOLVIDA']
    assert 'main.bolsas.status' in report.read_columns
    # Números nunca são lidos.
    assert (await column(session, 'bolsas', 'id')).observed_values is None


async def test_nulls_are_excluded(session, catalog):
    await refresh_observed_values(session, catalog)

    sigla = await column(session, 'instituicoes', 'sigla')
    assert sigla.observed_values == ['UA']


async def test_hidden_column_is_not_read(session, catalog):
    """Coluna oculta não é lida: o que ninguém revisou não sai da origem."""
    status = await column(session, 'bolsas', 'status')
    status.observed_values = ['ANTIGO']
    status.visible = False
    await session.commit()

    report = await refresh_observed_values(session, catalog)

    assert status.observed_values is None
    assert 'main.bolsas.status' not in report.read_columns


async def test_non_queryable_entity_is_not_read(session, catalog):
    for entity in await load_entities(session, 'origem'):
        if entity.name == 'bolsas':
            entity.queryable = False
    await session.commit()

    report = await refresh_observed_values(session, catalog)

    assert (await column(session, 'bolsas', 'status')).observed_values is None
    assert 'main.bolsas.status' not in report.read_columns


async def test_aggregate_column_is_not_read(session, catalog):
    """Coluna `aggregate` (LGPD) nunca tem valores individuais listados."""
    nome = await column(session, 'pesquisadores', 'nome')
    nome.access = ColumnAccess.AGGREGATE
    await session.commit()

    report = await refresh_observed_values(session, catalog)

    assert nome.observed_values is None
    assert 'main.pesquisadores.nome' not in report.read_columns


async def test_column_above_limit_is_free_text(session, catalog):
    """Muitos valores distintos: é texto livre, não categoria.

    Sem esse teto, nomes e títulos encheriam o prompt de tokens.
    """
    await refresh_observed_values(session, catalog, max_values=3)

    nome = await column(session, 'pesquisadores', 'nome')
    status = await column(session, 'bolsas', 'status')
    assert nome.observed_values is None  # 4 nomes distintos
    assert status.observed_values == ['DESCARTADA', 'REGULAR', 'RESOLVIDA']


async def test_limit_comes_from_settings(session, catalog, monkeypatch):
    monkeypatch.setenv('CATALOG_OBSERVED_VALUES_MAX', '2')

    await refresh_observed_values(session, catalog)

    assert (await column(session, 'bolsas', 'status')).observed_values is None
    sigla = await column(session, 'instituicoes', 'sigla')
    assert sigla.observed_values == ['UA']


async def test_failed_column_keeps_previous_values(
    session, catalog, source_db
):
    """Falha numa leitura não apaga o que já se sabia."""
    await refresh_observed_values(session, catalog)
    # A tabela some da origem: a leitura dela falha, as outras seguem.
    run_on_source(
        source_db,
        'DROP VIEW bolsas_por_status; ALTER TABLE bolsas RENAME TO b2;',
    )
    run_on_source(source_db, "UPDATE instituicoes SET sigla = 'UB' WHERE id=2")

    report = await refresh_observed_values(session, catalog)

    status = await column(session, 'bolsas', 'status')
    assert status.observed_values == ['DESCARTADA', 'REGULAR', 'RESOLVIDA']
    assert 'main.bolsas.status' in report.failed_columns
    sigla = await column(session, 'instituicoes', 'sigla')
    assert sigla.observed_values == ['UA', 'UB']


async def test_missing_connection_keeps_values(session, catalog, monkeypatch):
    await refresh_observed_values(session, catalog)
    monkeypatch.delenv('SOURCE_DATABASE_URL')

    report = await refresh_observed_values(session, catalog)

    assert 'SOURCE_DATABASE_URL' in report.error
    status = await column(session, 'bolsas', 'status')
    assert status.observed_values == ['DESCARTADA', 'REGULAR', 'RESOLVIDA']


async def test_check_updates_values_without_drift(session, catalog, source_db):
    """Dado novo não é defasagem: os valores mudam sem mudar o schema."""
    run_on_source(source_db, "INSERT INTO bolsas VALUES (5, 'SUSPENSA', 1, 1)")

    result = await check_datasource(session, catalog, introspect)

    assert result.status == SchemaStatus.UP_TO_DATE
    status = await column(session, 'bolsas', 'status')
    assert 'SUSPENSA' in status.observed_values


async def test_observed_values_are_undescribed_and_obsolete(session, catalog):
    status = await column(session, 'bolsas', 'status')
    status.values = [
        {'value': 'REGULAR', 'description': 'Bolsa válida'},
        {'value': 'Doutorado'},
    ]
    await session.commit()

    await refresh_observed_values(session, catalog)

    assert status.source_values == ['DESCARTADA', 'REGULAR', 'RESOLVIDA']
    assert status.undescribed_values == ['DESCARTADA', 'RESOLVIDA']
    assert status.obsolete_values == ['Doutorado']


async def test_enum_takes_precedence_over_observed():
    """Enum nativo é a fonte mais confiável e vence os valores lidos."""
    column = CatalogColumn(
        entity_id=None,
        name='status',
        enum_values=['A', 'B'],
        observed_values=['A'],
    )

    assert column.source_values == ['A', 'B']
