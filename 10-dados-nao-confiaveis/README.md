# Passo 10: tratar dados da origem como não confiáveis

**Objetivo:** entregar ao modelo os resultados em quarentena, com CPF e e-mail mascarados também nos blocos gravados.

**Contexto:** resumos de projetos são escritos por terceiros e podem conter ordens ou CPFs (`protect-untrusted-data`). Depois descobriu-se que os blocos gravavam o CPF sem máscara (`9b94402`).

## Tarefas
- [ ] Implemente `sanitize_untrusted_text` em `query/sanitization.py`.
- [ ] Implemente `mask_value`, sem cortar nem escapar o texto.
- [ ] Em `query_data`, devolva as linhas sanitizadas e o campo `untrusted_data`.
- [ ] Mascare os blocos em `show_chart` e `show_table` antes de guardá-los.

## Como saber que funcionou
`poetry run task test` → `151 passed`

<details><summary>Dica 1</summary>Leia as docstrings de <code>test_indirect_prompt_injection_and_pii_quarantine</code> e <code>test_blocks_are_masked_in_every_output</code>.</details>
<details><summary>Dica 2</summary>A ordem importa: mascarar, escapar e depois truncar.</details>

**Gabarito:** `solution/`
