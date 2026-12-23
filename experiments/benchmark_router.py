"""
Benchmark offline do roteador híbrido e do gateway LGPD.

Mede acurácia de roteamento por zona e taxa de detecção de PII
sem chamadas externas ou custo de API.
"""

import json
from pathlib import Path

from src.router import route_message


DATASET_PATH = Path("data/casos_teste.json")


def run_benchmark() -> None:
    casos = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    total = len(casos)
    acertos_zona = 0
    acertos_pii = 0

    print("=" * 65)
    print("BENCHMARK OFFLINE - ROTEADOR HÍBRIDO & GATEWAY LGPD")
    print("=" * 65)

    for caso in casos:
        decisao = route_message(caso["mensagem"])
        zona_ok = decisao.zone.value == caso["zona_esperada"]
        pii_ok = decisao.sanitization.had_pii == caso["tem_pii"]

        acertos_zona += int(zona_ok)
        acertos_pii += int(pii_ok)

        status = "OK" if (zona_ok and pii_ok) else "FALHA"
        print(
            f"[{status}] Caso {caso['id']:02d} | "
            f"Zona: {decisao.zone.value:<18} (esp: {caso['zona_esperada']}) | "
            f"PII: {str(decisao.sanitization.had_pii):<5} (esp: {str(caso['tem_pii'])})"
        )

    print("-" * 65)
    print(f"Acurácia de Roteamento : {acertos_zona}/{total} ({acertos_zona / total:.0%})")
    print(f"Acurácia de Detecção PII: {acertos_pii}/{total} ({acertos_pii / total:.0%})")
    print("=" * 65)


if __name__ == "__main__":
    run_benchmark()