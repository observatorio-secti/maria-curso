# Passo 05: catálogo de dados com seed e sync

**Objetivo:** montar o catálogo que descreve os bancos de origem ao modelo, sem que seed ou sync apaguem decisões de pessoas.

**Contexto:** o catálogo veio antes das consultas (commit `79578ee`). O YAML é só seed. Dados técnicos vêm da origem e dados editoriais vêm de pessoas.

## Tarefas
- [ ] Implemente `_merge_columns` em `catalog/sync.py`, atualizando só campos técnicos.
- [ ] Marque como `present=False` colunas removidas da origem.
- [ ] Complete `_seed_entities` em `catalog/yaml_io.py` sem sobrescrever colunas.
- [ ] Gere a migração do catálogo e rode `poetry run task seed`.

## Como saber que funcionou
`poetry run task test` → `75 passed`

`poetry run task seed` → `fonte fomento (criada); 12 entidade(s), ...`

<details><summary>Dica 1</summary>Leia as docstrings de <code>test_resync_preserves_editorial_config</code> e <code>test_first_sync_adds_everything_hidden</code>.</details>
<details><summary>Dica 2</summary>Não defina <code>visible</code> no sync: o padrão já é oculto.</details>

**Gabarito:** `solution/`
