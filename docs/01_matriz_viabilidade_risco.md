# 01 — Matriz de Viabilidade e Risco (Caso: Atendimento Estudantil em Instituição de Ensino)

## 1. Contexto do Problema
Uma instituição de ensino precisa escalar o atendimento estudantil (status de protocolos, prazos de trancamento, solicitação de histórico escolar, revisão de notas, bolsas e sanções). Usar uma LLM diretamente para responder qualquer mensagem sem filtros gera três riscos críticos:
1. **Vazamento de PII (LGPD):** estudantes enviam CPF, e-mail e telefone em texto livre.
2. **Alucinação acadêmica/jurídica:** prometer aprovação de bolsas, alterações de nota ou revogação de sanções fora das normas institucionais.
3. **Custo e latência desnecessários:** usar IA generativa para tarefas que um `if/else` ou regex resolve em milissegundos.

## 2. Decomposição em 3 Zonas de Operação

| Tarefa do Atendimento | Zona | Impacto do Erro | Incerteza / Ambiguidade | Decisão Técnica | Justificativa |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Mascarar CPF, e-mail, telefone e cartão antes do envio externo | **Zona 1 (Código)** | Alto | Baixa | **Determinístico (Regex)** | LGPD Art. 46: nunca delegar privacidade a modelos probabilísticos. |
| Consultar status por número de protocolo válido | **Zona 1 (Código)** | Médio | Baixa | **API / Banco de Dados** | Custo zero de tokens, latência < 50ms e 100% de precisão factual. |
| Detectar tentativas óbvias de *prompt injection* ou abuso | **Zona 1 (Código)** | Alto | Baixa | **Filtros / Circuit Breaker** | Trava programática barata antes da chamada ao modelo. |
| Responder dúvidas de prazos, trancamento e histórico escolar com base em documentos | **Zona 2 (IA Copiloto)** | Baixo/Médio | Média | **RAG + LLM (Copiloto)** | Linguagem natural varia muito; IA resume trechos oficiais com citação. |
| Classificar intenção e resumir histórico para o atendente da secretaria | **Zona 2 (IA Copiloto)** | Baixo | Média/Alta | **LLM Estruturada (JSON)** | Acelera triagem humana sem executar ações irreversíveis. |
| Decidir sobre revisão de nota, concessão de bolsa ou sanção disciplinar | **Zona 3 (Humano)** | **Crítico** | Alta | **Handoff Obrigatório** | Decisão de alto impacto sobre direitos do estudante e LGPD Art. 20 (revisão humana). |
| Reclamações com ameaça de ouvidoria, MEC ou ação judicial | **Zona 3 (Humano)** | **Crítico** | Alta | **Handoff Obrigatório** | Risco institucional e legal. IA nunca negocia litígio ou sanções. |

## 3. Regra de Ouro do Projeto
> Se uma falha pode causar **prejuízo aos direitos do estudante, violação da LGPD ou compromisso jurídico/institucional**, ela é bloqueada por **código determinístico (Zona 1)** ou encaminhada para **decisão humana (Zona 3)** — nunca deixada na mão de um prompt.