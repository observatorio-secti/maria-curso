# Passo 07: corrigir o validador de SQL guiado por testes

**Objetivo:** fazer o validador aceitar `AND`, `OR` e `EXISTS` sem liberar funções proibidas.

**Contexto:** a Maria respondia "a consulta falhou" para "Existe fomento sobre dengue?". A correção (`c20906e`) começou pelos testes de regressão.

## Tarefas
- [ ] Rode `pytest tests/test_query_validation.py` e leia as docstrings dos dois testes vermelhos.
- [ ] Permita `exp.Connector` e `exp.Exists` em `ALLOWED_FUNC_CLASSES`.
- [ ] Aceite `*` dentro de `EXISTS` em `_check_stars`.
- [ ] Troque `build_scope` por `traverse_scope` para resolver aliases de subconsultas.
- [ ] Escreva um teste com docstring provando que `pg_sleep` dentro de `OR` continua recusado.

## Como saber que funcionou
`poetry run task test` → `111 passed`

<details><summary>Dica 1</summary>Junte o <code>sources</code> de cada escopo de <code>traverse_scope</code> num dicionário.</details>
<details><summary>Dica 2</summary>Use <code>star.find_ancestor(exp.Exists)</code>.</details>

**Gabarito:** `solution/`
