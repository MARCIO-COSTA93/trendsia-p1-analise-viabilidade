# TrendsIA P1 — Análise de Viabilidade, Risco e Arquitetura Híbrida (LGPD by Design)

Projeto prático focado em **engenharia de software responsável para IA aplicada**: em vez de delegar qualquer entrada a uma LLM, o sistema aplica uma **arquitetura híbrida em 3 zonas** com sanitização determinística de dados pessoais (LGPD Art. 46) antes de qualquer roteamento.

## Arquitetura em 3 Zonas

1. **Zona 1 — Código Determinístico (`ZONA_1_CODIGO`)**
   * Mascaramento obrigatório de PII (`CPF`, `EMAIL`, `TELEFONE`, `CARTAO`) via `src/sanitizer.py`.
   * *Circuit breaker* contra tentativas óbvias de *prompt injection*.
   * Consultas simples de status de pedido por número (custo zero de tokens e baixa latência).
2. **Zona 2 — IA Copiloto (`ZONA_2_IA_COPILOTO`)**
   * Dúvidas gerais de política, trocas e FAQ elegíveis para uso de LLM/RAG — **sempre após sanitização LGPD**.
3. **Zona 3 — Handoff Humano (`ZONA_3_HUMANO`)**
   * Reclamações com risco jurídico ou financeiro (Procon, Justiça, advogado, estorno, reembolso, indenização) são encaminhadas diretamente para atendimento humano.

## Resultados do Benchmark Offline

Dataset sintético sem dados reais (`data/casos_teste.json`), executado via `python -m experiments.benchmark_router`:

| Métrica | Resultado |
| :--- | :--- |
| **Acurácia de Roteamento (3 Zonas)** | **8/8 (100%)** |
| **Acurácia de Detecção de PII** | **8/8 (100%)** |
| **Testes Automatizados (`pytest`)** | **5/5 passando (0.10s)** |
| **Custo de API / Dependência externa** | **Zero (100% offline)** |

## Estrutura do Projeto

```text
trendsia-p1-analise-viabilidade/
├── data/casos_teste.json               # Dataset sintético para benchmark offline
├── docs/01_matriz_viabilidade_risco.md # Matriz de risco e decisão das 3 zonas
├── experiments/benchmark_router.py     # Script de avaliação de acurácia
├── src/
│   ├── sanitizer.py                    # Gateway LGPD determinístico
│   └── router.py                       # Roteador híbrido + circuit breaker
├── tests/test_pipeline.py              # Testes automatizados offline
├── .env.example                        # Modelo de variáveis de ambiente
├── pytest.ini                          # Configuração do pytest
└── requirements.txt                    # Dependências enxutas

```

## Como Executar Localmente

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt

:: Rodar testes automatizados
pytest -v

:: Rodar benchmark offline
python -m experiments.benchmark_router
```

> **Nota de conformidade:** Nenhum dado pessoal real é utilizado nos testes ou no repositório. Chaves e segredos devem permanecer apenas no arquivo `.env` local (ignorado pelo `.gitignore`).