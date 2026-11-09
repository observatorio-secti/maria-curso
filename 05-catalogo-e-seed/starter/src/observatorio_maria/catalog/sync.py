"""Fusão de um `SchemaSnapshot` com o catálogo de uma fonte.

Regras: a sincronização só toca campos técnicos e `present`; o que é novo
entra oculto e não consultável; o que sumiu fica ausente com a configuração
intacta. Relacionamentos manuais (declarados no YAML) nunca ficam ausentes.
"""

from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from observatorio_maria.catalog.introspection import SchemaSnapshot
from observatorio_maria.models import (
    CatalogDataSource,
    CatalogEntity,
    CatalogRelationship,
    RelationshipOrigin,
    SchemaStatus,
    utcnow,
)


@dataclass
class SyncReport:
    synced_at: datetime
    added_entities: list[str] = field(default_factory=list)
    missing_entities: list[str] = field(default_factory=list)
    added_columns: list[str] = field(default_factory=list)
    missing_columns: list[str] = field(default_factory=list)
    new_enum_values: list[str] = field(default_factory=list)
    added_relationships: int = 0
    missing_relationships: int = 0


async def load_entities(
    session: AsyncSession, datasource_id: str
) -> list[CatalogEntity]:
    entities = await session.scalars(
        select(CatalogEntity)
        .where(CatalogEntity.datasource_id == datasource_id)
        .order_by(CatalogEntity.schema_name, CatalogEntity.name)
    )
    return list(entities.all())


async def load_relationships(
    session: AsyncSession, datasource_id: str
) -> list[CatalogRelationship]:
    relationships = await session.scalars(
        select(CatalogRelationship).where(
            CatalogRelationship.datasource_id == datasource_id
        )
    )
    return list(relationships.all())


def relationship_key(relationship: CatalogRelationship):
    return (
        relationship.from_entity_id,
        tuple(relationship.from_columns),
        relationship.to_entity_id,
        tuple(relationship.to_columns),
    )


def _merge_columns(entity, snapshot, report):
    # TODO: para cada coluna do snapshot, crie a que falta (com os padrões
    # do modelo e registrada em report.added_columns) e atualize só os
    # campos técnicos: data_type, nullable, primary_key, position,
    # present e enum_values (registrando valores novos em
    # report.new_enum_values). Colunas que sumiram da origem ficam
    # present=False e vão para report.missing_columns.
    raise NotImplementedError


async def sync_datasource(
    session: AsyncSession,
    datasource: CatalogDataSource,
    snapshot: SchemaSnapshot,
) -> SyncReport:
    report = SyncReport(synced_at=utcnow())
    entities = {
        (entity.schema_name, entity.name): entity
        for entity in await load_entities(session, datasource.id)
    }

    for snap in snapshot.entities:
        entity = entities.get((snap.schema_name, snap.name))
        if entity is None:
            entity = CatalogEntity(
                datasource_id=datasource.id,
                schema_name=snap.schema_name,
                name=snap.name,
            )
            session.add(entity)
            entities[snap.schema_name, snap.name] = entity
            report.added_entities.append(entity.qualified_name)
        entity.kind = snap.kind
        entity.present = True
        _merge_columns(entity, snap, report)

    seen = {(snap.schema_name, snap.name) for snap in snapshot.entities}
    for key, entity in entities.items():
        if key not in seen and entity.present:
            entity.present = False
            report.missing_entities.append(entity.qualified_name)

    relationships = {
        relationship_key(r): r
        for r in await load_relationships(session, datasource.id)
    }
    found = set()
    for snap in snapshot.entities:
        source = entities[snap.schema_name, snap.name]
        for fk in snap.foreign_keys:
            target = entities.get((fk.referred_schema, fk.referred_entity))
            if target is None:  # referência a um schema não sincronizado
                continue
            key = (source.id, fk.columns, target.id, fk.referred_columns)
            relationship = relationships.get(key)
            if relationship is None:
                relationship = CatalogRelationship(
                    datasource_id=datasource.id,
                    from_entity_id=source.id,
                    from_columns=list(fk.columns),
                    to_entity_id=target.id,
                    to_columns=list(fk.referred_columns),
                    origin=RelationshipOrigin.FOREIGN_KEY,
                )
                session.add(relationship)
                relationships[key] = relationship
                report.added_relationships += 1
            relationship.origin = RelationshipOrigin.FOREIGN_KEY
            relationship.present = True
            found.add(key)

    for key, relationship in relationships.items():
        if (
            key not in found
            and relationship.origin == RelationshipOrigin.FOREIGN_KEY
            and relationship.present
        ):
            relationship.present = False
            report.missing_relationships += 1

    datasource.last_synced_at = report.synced_at
    datasource.schema_fingerprint = snapshot.fingerprint()
    datasource.schema_status = SchemaStatus.UP_TO_DATE
    datasource.last_checked_at = report.synced_at
    datasource.drift = None
    datasource.check_error = None
    await session.commit()
    return report
