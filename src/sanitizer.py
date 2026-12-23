"""
Gateway LGPD determinístico (Zona 1).

Responsável por identificar e mascarar dados pessoais sensíveis (PII)
antes que qualquer texto seja enviado para modelos de IA ou gravado em logs.
Referência: LGPD Art. 6º (minimização), Art. 18 (direitos) e Art. 46 (segurança).
"""

from dataclasses import dataclass, field
import re
from typing import Pattern


@dataclass(frozen=True)
class SanitizationResult:
    """Resultado imutável e auditável da sanitização (sem armazenar PII bruto)."""

    sanitized_text: str
    redacted_counts: dict[str, int] = field(default_factory=dict)

    @property
    def had_pii(self) -> bool:
        return sum(self.redacted_counts.values()) > 0


# Padrões compilados (melhor performance e fácil manutenção)
_PII_PATTERNS: dict[str, Pattern[str]] = {
    "CPF": re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"),
    "EMAIL": re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"),
    "TELEFONE": re.compile(
        r"(?:\+?55\s?)?(?:\(?\d{2}\)?\s?)(?:9\d{4}|\d{4})-?\d{4}\b"
    ),
    "CARTAO": re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b"),
}


def sanitize_text(text: str) -> SanitizationResult:
    """
    Remove/mascara dados pessoais de um texto livre.

    Args:
        text: Mensagem original enviada pelo usuário.

    Returns:
        SanitizationResult com o texto mascarado e a contagem por tipo de PII.
    """
    if not text:
        return SanitizationResult(sanitized_text="")

    sanitized = text
    counts: dict[str, int] = {}

    for label, pattern in _PII_PATTERNS.items():
        sanitized, num_subs = pattern.subn(f"[{label}_REMOVIDO]", sanitized)
        if num_subs > 0:
            counts[label] = num_subs

    return SanitizationResult(sanitized_text=sanitized, redacted_counts=counts)


if __name__ == "__main__":
    exemplo = (
        "Olá, meu CPF é 123.456.789-00, meu e-mail é aluno@exemplo.edu.br "
        "e meu telefone é (21) 99999-8888. Quero saber do meu protocolo."
    )
    resultado = sanitize_text(exemplo)
    print("Texto sanitizado:", resultado.sanitized_text)
    print("PII detectado:", resultado.had_pii, "| Contagem:", resultado.redacted_counts)