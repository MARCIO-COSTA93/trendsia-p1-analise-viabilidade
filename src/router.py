"""
Roteador de Decisão Híbrido (Zonas 1, 2 e 3).

Implementa a matriz de viabilidade e risco:
- Zona 1: Código determinístico (segurança / consultas simples).
- Zona 2: Elegível para IA Copiloto (após sanitização LGPD).
- Zona 3: Handoff humano obrigatório (risco financeiro/jurídico).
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


# Regras determinísticas de segurança e negócio
_PROMPT_INJECTION_RE = re.compile(
    r"(ignore (all |previous )?instructions|ignore as instru[çc][õo]es|"
    r"system prompt|revele seu prompt|act as|finja que)",
    re.IGNORECASE,
)

_LEGAL_OR_FINANCIAL_RE = re.compile(
    r"\b(procon|processo|advogado|justi[çc]a|reclame aqui|estorno|reembolso|"
    r"indeniza[çc][ãa]o|danos morais|cancelar compra)\b",
    re.IGNORECASE,
)

_ORDER_ID_RE = re.compile(r"\b(?:pedido|order|#)\s*[:#]?\s*(\d{5,10})\b", re.IGNORECASE)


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

    # 2. Risco jurídico ou financeiro -> Handoff obrigatório (Zona 3)
    if _LEGAL_OR_FINANCIAL_RE.search(text):
        return RoutingDecision(
            zone=Zone.ZONE_3_HUMAN,
            reason="Risco financeiro ou jurídico detectado (handoff obrigatório).",
            sanitization=sanitized,
            requires_human_approval=True,
        )

    # 3. Consulta simples de status de pedido com número válido -> Código (Zona 1)
    order_match = _ORDER_ID_RE.search(text)
    if order_match:
        return RoutingDecision(
            zone=Zone.ZONE_1_CODE,
            reason="Consulta determinística de status de pedido via API/BD.",
            sanitization=sanitized,
            order_id=order_match.group(1),
            requires_human_approval=False,
        )

    # 4. Demais dúvidas (FAQ, políticas, triagem) -> IA Copiloto (Zona 2)
    return RoutingDecision(
        zone=Zone.ZONE_2_AI_COPILOT,
        reason="Elegível para IA Copiloto (texto já sanitizado pela LGPD).",
        sanitization=sanitized,
        requires_human_approval=False,
    )