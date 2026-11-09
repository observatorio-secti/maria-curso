# Passo 09: agente com ferramentas de consulta

**Objetivo:** fazer a Maria consultar o catálogo com `query_data` e mostrar o resultado com `show_chart` e `show_table`.

**Contexto:** a Maria respondia só com o que o modelo já sabia (commit `09136ca`). O laço do agente em `chat.py` está pronto, com orçamento de chamadas. Nos testes, `ScriptedToolChatModel` faz o papel do modelo.

## Tarefas
- [ ] Implemente `QueryRunner.query_data` com validação (passo 07) e execução (passo 08).
- [ ] Devolva todo erro ao modelo como `{'error': ..., 'calls_left': ...}`, sem levantar exceção.
- [ ] Respeite `max_per_call` e recuse fonte desativada.
- [ ] Implemente `show_chart` montando os dados no servidor a partir do `result_id`.

## Como saber que funcionou
`poetry run task test` → `140 passed`

<details><summary>Dica 1</summary>Leia a docstring de <code>test_server_populates_chart_and_table_blocks</code>.</details>
<details><summary>Dica 2</summary><code>show_table</code> já está pronto e serve de modelo para <code>show_chart</code>.</details>

**Gabarito:** `solution/`
