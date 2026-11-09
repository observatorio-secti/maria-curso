# Passo 11: valores reais da origem no catálogo

**Objetivo:** ler da origem os valores das colunas categóricas e avisar o modelo quando um filtro não trouxer dados.

**Contexto:** "Quantas bolsas de doutorado?" voltou NULL porque o YAML dizia `Doutorado` e a origem tinha `Doutorado - Cotas` (`120f227`). A leitura (`_read_columns`) já existe.

## Tarefas
- [ ] Rode `pytest -k wrong_text_filter` e leia a docstring do teste.
- [ ] Implemente `is_eligible` em `catalog/observed.py`.
- [ ] Implemente `is_empty_result` em `query/tool.py`.
- [ ] Acrescente o `hint` à resposta de `query_data` quando o resultado for vazio.
- [ ] Gere a migração de `observed_values` e rode `task seed`.

## Como saber que funcionou
`poetry run task test` → `173 passed`

<details><summary>Dica 1</summary>Leia a docstring de <code>test_aggregate_column_is_not_read</code>: ela explica uma das condições.</details>
<details><summary>Dica 2</summary><code>SUM</code> sem linhas devolve <code>[[None]]</code>, não <code>[]</code>.</details>

**Gabarito:** `solution/`
