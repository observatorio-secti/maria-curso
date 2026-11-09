# Extensão: desafios opcionais

Estes desafios não têm starter nem gabarito próprios. O gabarito é o repositório `observatorio-maria`, no commit indicado. Antes de olhar o código, leia a proposta em `openspec/changes/archive/` e escreva primeiro o teste, com docstring explicando o motivo.

| Desafio | Por que existe | Onde ver |
| :--- | :--- | :--- |
| Segunda fonte (Simcc) | Artigos e produções não estavam no fomento | `85b8dd3`, `add-fonte-simcc` |
| Conceitos entre fontes | "Projetos" tem dois sentidos; `projetos-dengue` acertava 0 de 3 | `ee052e5`, issue #2 |
| Contexto compacto | O prompt tinha 12,4 mil tokens, 4,8 mil só em listas de valores | `29688f7`, issue #3 |
| Consultas entre fontes com DuckDB | Cruzar fomento e Simcc copiando Lattes gastava até 68 mil tokens | `3644d25`, issue #4 |
| Aviso de dados cortados | Gráfico com parte dos dados parece completo | `071504b` |
| Exemplos few-shot conferidos | Um exemplo usava a coluna `ano`, que não existia | `8da501c`, `120f227` |
| Dry-run com `EXPLAIN` ligado ao agente | O `statement_timeout` só age depois que o banco já gastou | `8da501c` |
| Página `/demo` | Ver a API funcionando sem escrever cliente | `53edfea`, `c7b3cb8` |
