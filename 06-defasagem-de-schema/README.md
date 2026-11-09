# Passo 06: detectar defasagem do schema

**Objetivo:** perceber sozinho quando a origem mudou e registrar o diff sem alterar o catálogo.

**Contexto:** depois de uma migração do fomento, o catálogo podia descrever colunas que não existiam mais. Valor novo de enum era pior: contagem errada sem erro nenhum (`add-deteccao-defasagem-schema`). `diff_schema` e a impressão digital já existem.

## Tarefas
- [ ] Implemente `check_datasource` em `catalog/drift.py` com os quatro desfechos do TODO.
- [ ] Grave `last_checked_at` em todos os desfechos.
- [ ] No `lifespan` de `app.py`, inicie `start_periodic_checks` e cancele a tarefa ao desligar.

## Como saber que funcionou
`poetry run task test` → `93 passed`

<details><summary>Dica 1</summary>Compare <code>snapshot.fingerprint()</code> com <code>datasource.schema_fingerprint</code> antes de calcular o diff.</details>
<details><summary>Dica 2</summary>Origem fora do ar levanta <code>ConnectionNotConfiguredError</code> ou <code>SourceUnavailableError</code>.</details>

**Gabarito:** `solution/`
