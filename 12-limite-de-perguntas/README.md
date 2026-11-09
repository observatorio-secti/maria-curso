# Passo 12: limitar perguntas por conversa

**Objetivo:** recusar com HTTP 429 a pergunta que passa do limite da conversa, sem chamar o modelo.

**Contexto:** com duas fontes no contexto, uma resposta passou a custar de 27 a 50 mil tokens. Um teto de tokens bloqueava a terceira pergunta, então a decisão foi limitar perguntas (`c73104d`). A contagem de tokens já está pronta.

## Tarefas
- [ ] Implemente `ChatService.check_conversation_limits`, contando as mensagens do usuário.
- [ ] Mantenha o teto de tokens opcional na mesma checagem.
- [ ] Em `check_conversation_limits` do router, converta os dois erros em 429.
- [ ] Gere a migração de `total_tokens`.

## Como saber que funcionou
`poetry run task test` → `184 passed`

<details><summary>Dica 1</summary>Leia a docstring de <code>test_send_message_rejects_when_question_limit_reached</code>.</details>
<details><summary>Dica 2</summary><code>select(func.count()).select_from(Message).where(...)</code>.</details>

**Gabarito:** `solution/`
