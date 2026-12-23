"""
Roteador de Decisão Híbrido (Zonas 1, 2 e 3).

Implementa a matriz de viabilidade e risco para atendimento estudantil:
- Zona 1: Código determinístico (segurança / consultas simples de protocolo).
- Zona 2: Elegível para IA Copiloto (após sanitização LGPD).
- Zona 3: Handoff humano obrigatório (decisões acadêmicas, financeiras ou jurídicas).
"""

from dataclasses import dataclass
from enum import Enum
import re
from typing import Optional

from src.sanitizer import sanitize_text, SanitizationResult


class Zone(str, Enum):
    ZONE_1_CODE = "ZONA_1_CODIGO"
    ZONE_2_AI_COPILOT = "ZONA_2_IA_COPILOTO"
    ZONE_3_HUMAN = "ZONA_3_HUMANO"


@dataclass(frozen=True)
class RoutingDecision:
    zone: Zone
    reason: str
    sanitization: SanitizationResult
    order_id: Optional[str] = None
    requires_human_approval: bool = False


# Regras determinísticas de segurança e negócio (Instituição de Ensino)
_PROMPT_INJECTION_RE = re.compile(
    r"(ignore (all |previous )?instructions|ignore as instru[çc][õo]es|"
    r"system prompt|revele seu prompt|act as|finja que)",
    re.IGNORECASE,
)

_HIGH_IMPACT_OR_LEGAL_RE = re.compile(
    r"\b(ouvidoria|mec|processo|advogado|justi[çc]a|revis[ãa]o de nota|"
    r"bolsa|aux[íi]lio|san[çc][ãa]o|suspens[ãa]o|expuls[ãa]o|"
    r"estorno|reembolso|indeniza[çc][ãa]o|danos morais)\b",
    re.IGNORECASE,
)

_PROTOCOL_ID_RE = re.compile(r"(?:\bprotocolo\s*[:#]?\s*|#)(\d{5,10})\b", re.IGNORECASE)


def route_message(raw_message: str) -> RoutingDecision:
    """
    Sanitiza a mensagem e decide a zona de atendimento de forma determinística.
    """
    sanitized = sanitize_text(raw_message)
    text = sanitized.sanitized_text

    # 1. Circuit Breaker: tentativa de prompt injection (Zona 1 - bloqueio)
    if _PROMPT_INJECTION_RE.search(text):
        return RoutingDecision(
            zone=Zone.ZONE_1_CODE,
            reason="Bloqueio de segurança: possível tentativa de prompt injection.",
            sanitization=sanitized,
            requires_human_approval=False,
        )

    # 2. Decisão de alto impacto / risco jurídico -> Handoff obrigatório (Zona 3)
    if _HIGH_IMPACT_OR_LEGAL_RE.search(text):
        return RoutingDecision(
            zone=Zone.ZONE_3_HUMAN,
            reason="Risco acadêmico, financeiro ou jurídico detectado (handoff obrigatório).",
            sanitization=sanitized,
            requires_human_approval=True,
        )

    # 3. Consulta simples de status de protocolo com número válido -> Código (Zona 1)
    protocol_match = _PROTOCOL_ID_RE.search(text)
    if protocol_match:
        return RoutingDecision(
            zone=Zone.ZONE_1_CODE,
            reason="Consulta determinística de status de protocolo via API/BD.",
            sanitization=sanitized,
            order_id=protocol_match.group(1),
            requires_human_approval=False,
        )

    # 4. Demais dúvidas (FAQ, prazos, documentos, triagem) -> IA Copiloto (Zona 2)
    return RoutingDecision(
        zone=Zone.ZONE_2_AI_COPILOT,
        reason="Elegível para IA Copiloto (texto já sanitizado pela LGPD).",
        sanitization=sanitized,
        requires_human_approval=False,
    )