# TrendsIA P1 — Análise de Viabilidade, Risco e Arquitetura Híbrida (LGPD by Design)

**Autor:** Márcio Costa (Residência TrendsIA / SOFTEX)  
**Contexto:** Atendimento Estudantil em Instituição de Ensino  
**Memorando Técnico (11 seções):** [`MEMORANDO_TECNICO.md`](./MEMORANDO_TECNICO.md)  
**Vídeo de Apresentação (< 5 min):** `[Cole aqui o link não listado do YouTube]`

---

## Visão Geral

Este projeto apresenta uma análise de viabilidade e um protótipo offline de **arquitetura híbrida em 3 Zonas (LGPD by Design)** para atendimento estudantil:

* **Zona 1 (Código determinístico):** sanitização de PII (CPF, e-mail, telefone e cartão), bloqueio de *prompt injection* e consultas objetivas por número de protocolo.
* **Zona 2 (IA Copiloto com revisão humana):** apoio à triagem e rascunho de respostas para dúvidas gerais (prazos, trancamento, documentos) após sanitização LGPD.
* **Zona 3 (Handoff humano obrigatório):** decisões de alto impacto sobre direitos do estudante (revisão de nota, concessão de bolsas, sanções disciplinares e demandas de Ouvidoria/MEC/ação judicial).

---

## Resultados do Benchmark Offline

Dataset sintético (`data/casos_teste.json`) executado com `python -m experiments.benchmark_router` e `pytest`:

| Métrica | Resultado |
| :--- | :--- |
| **Acurácia de Roteamento (3 Zonas)** | **8/8 (100%)** |
| **Acurácia de Detecção de PII** | **8/8 (100%)** |
| **Testes Automatizados (`pytest`)** | **5/5 passando (0.06s)** |
| **Custo de API / Dependência externa** | **Zero (100% offline)** |

---

## Como Executar Localmente

```bash
# 1. Ativar o ambiente virtual (Windows)
.venv\Scripts\activate.bat

# 2. Executar o benchmark offline
python -m experiments.benchmark_router

# 3. Executar os testes automatizados
pytest