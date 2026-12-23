# 01 — Matriz de Viabilidade e Risco (Caso Real: Pós-Venda de E-commerce)

## 1. Contexto do Problema
Uma operação de e-commerce precisa escalar o atendimento de pós-venda (status de pedidos, trocas, cancelamentos e dúvidas de política). Usar uma LLM diretamente para responder qualquer mensagem sem filtros gera três riscos críticos:
1. **Vazamento de PII (LGPD):** clientes enviam CPF, e-mail e telefone em texto livre.
2. **Alucinação financeira/jurídica:** prometer reembolsos ou indenizações fora da política.
3. **Custo e latência desnecessários:** usar IA generativa para tarefas que um `if/else` ou regex resolve em milissegundos.

## 2. Decomposição em 3 Zonas de Operação

| Tarefa do Atendimento | Zona | Impacto do Erro | Incerteza / Ambiguidade | Decisão Técnica | Justificativa |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mascarar CPF, e-mail, telefone e cartão antes do envio externo | **Zona 1 (Código)** | Alto | Baixa | **Determinístico (Regex)** | LGPD Art. 46: nunca delegar privacidade a modelos probabilísticos. |
| Consultar status/rastreio por número de pedido válido | **Zona 1 (Código)** | Médio | Baixa | **API / Banco de Dados** | Custo zero de tokens, latência < 50ms e 100% de precisão factual. |
| Detectar tentativas óbvias de *prompt injection* ou abuso | **Zona 1 (Código)** | Alto | Baixa | **Filtros / Circuit Breaker** | Trava programática barata antes da chamada ao modelo. |
| Responder dúvidas de política de troca/FAQ com base em documentos | **Zona 2 (IA Copiloto)** | Baixo/Médio | Média | **RAG + LLM (Copiloto)** | Linguagem natural varia muito; IA resume trechos oficiais com citação. |
| Classificar intenção e resumir histórico para o atendente | **Zona 2 (IA Copiloto)** | Baixo | Média/Alta | **LLM Estruturada (JSON)** | Acelera triagem humana sem executar ações irreversíveis. |
| Aprovar estorno, reembolso ou indenização (ex.: atraso por greve) | **Zona 3 (Humano)** | **Crítico** | Alta | **Handoff Obrigatório** | Decisão financeira/contratual e LGPD Art. 20 (revisão humana). |
| Reclamações com ameaça jurídica (Procon / Justiça / advogado) | **Zona 3 (Humano)** | **Crítico** | Alta | **Handoff Obrigatório** | Risco reputacional e legal. IA nunca negocia litígio. |

## 3. Regra de Ouro do Projeto
> Se uma falha pode causar **prejuízo financeiro direto, violação da LGPD ou compromisso jurídico**, ela é bloqueada por **código determinístico (Zona 1)** ou encaminhada para **decisão humana (Zona 3)** — nunca deixada na mão de um prompt.