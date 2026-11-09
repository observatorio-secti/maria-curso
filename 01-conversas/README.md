# Passo 01: conversas persistidas em SQLite

**Objetivo:** criar, listar, renomear e apagar conversas num SQLite assíncrono versionado pelo Alembic.

**Contexto:** a Maria nasceu assíncrona porque cada resposta espera segundos pelo modelo (commit `16d8237`). Schemas, `database.py` e testes já estão prontos.

## Tarefas
- [ ] Em `models.py`, crie a dataclass `Conversation`.
- [ ] Crie `routers/conversations.py` com criar, listar paginado, ler, renomear e apagar. Inexistente devolve 404.
- [ ] Registre o router em `app.py` e faça o `/health` executar `SELECT 1`.
- [ ] Complete os TODOs de `migrations/env.py`.
- [ ] Gere a migração com `alembic revision --autogenerate` e aplique-a.

## Como saber que funcionou
`poetry run task test` → `16 passed`

`poetry run alembic upgrade head` → `Running upgrade -> ..., cria tabela de conversas`

<details><summary>Dica 1</summary>Uma dependência <code>get_conversation</code> que levanta 404 serve às três rotas com <code>{id}</code>.</details>
<details><summary>Dica 2</summary>Leia a docstring de <code>test_rename_conversation</code>.</details>

**Gabarito:** `solution/`
