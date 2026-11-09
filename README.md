# Trilha: como a Maria foi construída

A Maria é o agente de IA do Observatório CT&I Bahia: uma API FastAPI que conversa em português e responde com gráficos e tabelas consultando bancos externos em modo somente leitura. Esta trilha refaz o caminho do repositório `observatorio-maria` em 14 passos. Cada passo traz uma ideia nova, tirada de um commit real.

Nenhuma decisão do projeto surgiu do nada. Cada uma veio de um teste que falhou, de uma medição ou de um trace. Por isso cada teste da trilha tem uma docstring que diz **por que** ele existe: o bug que evita, o commit que o motivou ou o número que levou à decisão. Leia as docstrings antes do código.

## Pré-requisitos

- Python 3.12 a 3.14 e [Poetry](https://python-poetry.org/) 2.x
- Conhecimento básico de Python, HTTP e SQL
- Opcional: Docker (stack de observabilidade no passo 03) e uma chave de API de LLM (passo 13)

Nenhum passo exige LLM real nem os bancos do Observatório: os testes usam modelos falsos e bancos SQLite temporários.

## Como usar

Cada pasta `NN-nome/` tem:

- `README.md`: o enunciado, com objetivo, tarefas e o comando de verificação
- `starter/`: o ponto de partida, igual ao gabarito do passo anterior com uma lacuna marcada por `TODO` ou por testes vermelhos
- `solution/`: o gabarito, que passa em todos os testes

O ciclo de cada passo:

1. **Tente.** Leia o enunciado, entre em `starter/`, rode `poetry install` e complete os `TODO`.
2. **Teste.** Rode `poetry run task test` até ficar tudo verde. Os testes que falham dizem o que falta.
3. **Compare.** Só depois abra `solution/` e compare com a sua versão.

Se travar num passo, copie o `solution/` dele e siga para o próximo.

## Passos

- [ ] [00 — API no ar com o primeiro teste verde](00-setup/README.md)
- [ ] [01 — Conversas persistidas em SQLite](01-conversas/README.md)
- [ ] [02 — Chat testado com modelo falso](02-chat-com-modelo-falso/README.md)
- [ ] [03 — Traces da resposta com OpenTelemetry](03-observabilidade/README.md)
- [ ] [04 — Resposta em streaming (SSE)](04-streaming-sse/README.md)
- [ ] [05 — Catálogo de dados com seed e sync](05-catalogo-e-seed/README.md)
- [ ] [06 — Detectar defasagem do schema](06-defasagem-de-schema/README.md)
- [ ] [07 — Corrigir o validador de SQL guiado por testes](07-validador-sql/README.md)
- [ ] [08 — Executar a consulta com limites](08-execucao-com-limites/README.md)
- [ ] [09 — Agente com ferramentas de consulta](09-agente-com-ferramentas/README.md)
- [ ] [10 — Tratar dados da origem como não confiáveis](10-dados-nao-confiaveis/README.md)
- [ ] [11 — Valores reais da origem no catálogo](11-valores-observados/README.md)
- [ ] [12 — Limitar perguntas por conversa](12-limite-de-perguntas/README.md)
- [ ] [13 — Medir a Maria com perguntas de referência](13-avaliacao-de-referencia/README.md)
- [ ] [Extensão — desafios opcionais](extensao/README.md)

## Regras que valem em todos os passos

- Bancos externos são somente leitura, inclusive nos testes.
- Nenhum teste chama um LLM real.
- Credenciais e URLs de banco nunca aparecem em respostas, erros ou relatórios.
- Todo teste novo ganha uma docstring com o motivo.
