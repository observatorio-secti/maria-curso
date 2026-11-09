# Passo 02: chat testado com modelo falso

**Objetivo:** responder mensagens com um LLM via LangChain, com os testes usando um modelo falso.

**Contexto:** o modelo fica atrás de `ModelRegistry` e `BaseChatModel`, e o nível é decisão interna (commits `16d8237` e `53edfea`). O `conftest.py` troca o registro por `GenericFakeChatModel`.

## Tarefas
- [ ] Gere e aplique a migração da tabela `messages`.
- [ ] Implemente `get_history` em `services/chat.py`.
- [ ] Implemente `ChatService.send_message`, gravando as mensagens só depois da resposta.
- [ ] Crie `GET` e `POST /conversations/{id}/messages`. Falha do modelo devolve 502.

## Como saber que funcionou
`poetry run task test` → `36 passed`

<details><summary>Dica 1</summary>Leia a docstring de <code>test_model_failure_returns_502_and_keeps_history</code> antes de decidir onde fica o <code>commit</code>.</details>
<details><summary>Dica 2</summary>O prompt é <code>[SystemMessage, *histórico, HumanMessage]</code>. Use <code>to_langchain_message</code>.</details>

**Gabarito:** `solution/`
