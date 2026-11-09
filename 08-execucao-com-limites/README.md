# Passo 08: executar a consulta com limites

**Objetivo:** rodar o SQL validado na origem somente leitura, com teto de linhas, timeout e aviso de corte.

**Contexto:** a origem é o banco de outra equipe. Um timeout só no cliente deixava a consulta rodando no Postgres (`add-resource-limits`). Os helpers e o dry-run com `EXPLAIN` já estão em `execution.py`.

## Tarefas
- [ ] Implemente `execute_readonly_query`, pedindo `max_rows + 1` linhas e marcando `truncated`.
- [ ] Converta timeout do cliente e do servidor (`57014`) em `QueryTimeoutError`.
- [ ] Converta os demais erros do banco em `QueryValidationError` sem vazar a URL.
- [ ] Implemente `_check_limit` no validador.

## Como saber que funcionou
`poetry run task test` → `126 passed`

<details><summary>Dica 1</summary><code>SELECT * FROM (&lt;sql&gt;) AS q LIMIT &lt;max_rows + 1&gt;</code>.</details>
<details><summary>Dica 2</summary>Leia as docstrings de <code>test_postgresql_statement_timeout_error_mapping</code> e <code>test_limit_validation</code>.</details>

**Gabarito:** `solution/`
