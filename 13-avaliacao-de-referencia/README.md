# Passo 13: medir a Maria com perguntas de referência

**Objetivo:** conferir respostas contra `evals/reference.yaml` com critérios determinísticos.

**Contexto:** os testes usam modelos falsos e não medem se o modelo real acerta. Antes de mexer no contexto, o projeto criou uma linha de base (issue #1, `53f77b3`). O resto do avaliador já está pronto.

## Tarefas
- [ ] Implemente `parse_number` em `evaluation/checks.py`, aceitando `3.653` e `1.234,5`.
- [ ] Implemente `check_numbers`, listando na falha os valores que faltaram.
- [ ] Rode `poetry run task eval --help` e identifique as opções `--tag` e `--check-expected`.
- [ ] Opcional, com chave de API e bancos de origem: `poetry run task eval --question <id>`.

## Como saber que funcionou
`poetry run task test` → `221 passed`

<details><summary>Dica 1</summary><code>re.fullmatch(r'\d{1,3}(?:\.\d{3})+(?:,\d+)?', raw)</code> reconhece o formato brasileiro.</details>
<details><summary>Dica 2</summary>Leia a docstring de <code>test_number_inside_bigger_number_does_not_count</code>.</details>

**Gabarito:** `solution/`
