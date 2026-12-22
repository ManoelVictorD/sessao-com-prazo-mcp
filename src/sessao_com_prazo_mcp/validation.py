"""Modelos fechados dos argumentos das ferramentas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

CHAVES_PUBLICAS = ("caso_cve", "limites_sessao", "checklist_sessao", "recusas")


class PedidoSimulacao(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tentativas: int = Field(default=500, ge=1, le=100_000)
    teto: int = Field(default=64, ge=1, le=10_000)
