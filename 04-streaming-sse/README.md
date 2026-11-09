# Passo 04: resposta em streaming (SSE)

**Objetivo:** enviar a resposta da Maria em eventos SSE enquanto o modelo gera o texto.

**Contexto:** a resposta levava segundos para aparecer (commit `1afd2c6`). `stream_message` já gera os eventos e cuida do span. Há um só fluxo de geração: a rota antiga também passa a consumir o stream.

## Tarefas
- [ ] Reescreva `ChatService.send_message` consumindo `stream_message`.
- [ ] Crie `POST /conversations/{id}/messages/stream` com `EventSourceResponse`.
- [ ] Converta cada evento com `to_server_sent_event`.
- [ ] Transforme `ModelInvocationError` num evento `error` com `StreamError`.

## Como saber que funcionou
`poetry run task test` → `48 passed`

`curl -N -X POST localhost:8000/conversations/<id>/messages/stream -H 'Content-Type: application/json' -d '{"content":"Oi"}'` → linhas `event: content.delta`

<details><summary>Dica 1</summary>Use <code>match event:</code> com <code>case UserMessageCreated(message=message):</code>.</details>
<details><summary>Dica 2</summary>A rota é um gerador assíncrono. O <code>try</code> envolve o <code>async for</code>.</details>

**Gabarito:** `solution/`
