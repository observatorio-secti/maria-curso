# Passo 03: traces da resposta com OpenTelemetry

**Objetivo:** gerar um span `maria.chat` por resposta e verificá-lo nos testes com exportador em memória.

**Contexto:** instrumentar enquanto o fluxo é pequeno é barato (commit `d41e80c`). `telemetry.py`, `genai.py` e a stack em `observability/` estão prontos. Falta instrumentar o `ChatService`.

## Tarefas
- [ ] Em `send_message`, abra o span `maria.chat` (kind `chain`) dentro de `using_session(id da conversa)`.
- [ ] Registre a pergunta com `span.set_input` e a resposta com `span.set_output`.
- [ ] Passe `self.callbacks` e o nível no `config` do `ainvoke`.
- [ ] Na falha, chame `logger.exception` antes de levantar `ModelInvocationError`.

## Como saber que funcionou
`poetry run task test` → `42 passed`

<details><summary>Dica 1</summary><code>self.tracer.start_as_current_span('maria.chat', openinference_span_kind='chain')</code> devolve o span.</details>
<details><summary>Dica 2</summary>Opcional: <code>docker compose -f observability/compose.yaml up -d</code> e <code>OTEL_SDK_DISABLED=false</code> mostram o trace no Phoenix.</details>

**Gabarito:** `solution/`
