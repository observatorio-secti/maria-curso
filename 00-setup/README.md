# Passo 00: API no ar com o primeiro teste verde

**Objetivo:** criar o projeto com Poetry e deixar `GET /` e `GET /health` respondendo.

**Contexto:** a Maria começou assim (commit `8bbc655`). Os testes em `starter/tests/` já existem. A docstring de cada um diz por que ele existe.

## Tarefas
- [ ] Em `00-setup/`, rode `poetry new observatorio-maria` e copie `starter/tests/` para o projeto.
- [ ] Adicione `fastapi[standard]` e, no grupo dev, `pytest`, `httpx`, `ruff` e `taskipy`.
- [ ] Crie `app.py` com `GET /` devolvendo `{"message": "Olá Mundo!"}`.
- [ ] Crie `routers/health.py` com `GET /health` devolvendo `{"status": "ok"}`.
- [ ] Configure as tarefas `test` e `run` do taskipy.

## Como saber que funcionou
`poetry run task test` → `2 passed`

<details><summary>Dica 1</summary><code>ModuleNotFoundError</code> no conftest: rode <code>poetry install</code>.</details>
<details><summary>Dica 2</summary>Use <code>APIRouter(prefix='/health')</code> e <code>app.include_router</code>.</details>

**Gabarito:** `solution/`
