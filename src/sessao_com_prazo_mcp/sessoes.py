"""Governador de sessões MCP: teto, ociosidade, vida máxima e despejo auditado.

O defeito do caso CVE-2026-59490 era sessão sem teto e sem expiração,
retida até reiniciar a aplicação. Aqui nenhuma sessão nasce sem prazo:
teto global e por cliente, expiração por ociosidade, vida máxima
absoluta e, quando o teto aperta, recusa ou despejo da sessão mais
ociosa, sempre com evento de auditoria sem o identificador em claro.
"""

from __future__ import annotations

import hashlib
import secrets
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Literal

Politica = Literal["recusar", "despejar_ociosa"]


class TetoAtingido(RuntimeError):
    """Teto de sessões atingido e nenhuma sessão despejável."""


class SessaoInvalida(RuntimeError):
    """Sessão desconhecida, expirada ou encerrada, sem detalhe que vaze."""


@dataclass(frozen=True)
class Configuracao:
    teto: int = 64
    teto_por_cliente: int = 8
    ocioso_segundos: float = 300.0
    vida_maxima_segundos: float = 3600.0
    politica: Politica = "recusar"
    despejo_apos_ocioso_segundos: float = 60.0

    def __post_init__(self) -> None:
        if isinstance(self.teto, bool) or not 1 <= self.teto <= 10_000:
            raise ValueError("teto deve ficar entre 1 e 10000")
        if isinstance(self.teto_por_cliente, bool) or not 1 <= self.teto_por_cliente <= self.teto:
            raise ValueError("teto por cliente deve ficar entre 1 e o teto global")
        if not 1.0 <= self.ocioso_segundos <= 86_400.0:
            raise ValueError("ociosidade deve ficar entre 1 e 86400 segundos")
        if not self.ocioso_segundos <= self.vida_maxima_segundos <= 604_800.0:
            raise ValueError("vida máxima deve ser maior ou igual à ociosidade e até 7 dias")
        if self.politica not in ("recusar", "despejar_ociosa"):
            raise ValueError("política deve ser recusar ou despejar_ociosa")
        if not 0.0 <= self.despejo_apos_ocioso_segundos <= self.ocioso_segundos:
            raise ValueError("despejo só após ociosidade entre 0 e o prazo de ociosidade")


@dataclass
class _Sessao:
    criada_em: float
    tocada_em: float
    cliente_hash: str
    chamadas: int = 0


@dataclass
class GovernadorSessoes:
    configuracao: Configuracao = field(default_factory=Configuracao)
    _sessoes: dict[str, _Sessao] = field(default_factory=dict)
    _eventos: deque[dict[str, object]] = field(default_factory=lambda: deque(maxlen=500))
    _trava: threading.Lock = field(default_factory=threading.Lock)
    _criadas: int = 0
    _expiradas: int = 0
    _despejadas: int = 0
    _recusadas: int = 0
    _encerradas: int = 0
    _pico: int = 0

    @staticmethod
    def _hash(valor: str) -> str:
        return hashlib.sha256(valor.encode("utf-8")).hexdigest()[:16]

    def _evento(self, tipo: str, sessao_id: str, motivo: str, agora: float) -> None:
        self._eventos.append(
            {"quando": int(agora), "tipo": tipo, "sessao_hash": self._hash(sessao_id), "motivo": motivo}
        )

    def _expirar(self, agora: float) -> int:
        vencidas = [
            sid
            for sid, s in self._sessoes.items()
            if agora - s.tocada_em >= self.configuracao.ocioso_segundos
            or agora - s.criada_em >= self.configuracao.vida_maxima_segundos
        ]
        for sid in vencidas:
            s = self._sessoes.pop(sid)
            motivo = (
                "vida máxima atingida"
                if agora - s.criada_em >= self.configuracao.vida_maxima_segundos
                else "ociosidade atingida"
            )
            self._expiradas += 1
            self._evento("expirada", sid, motivo, agora)
        return len(vencidas)

    def abrir(self, cliente: str, agora: float | None = None) -> str:
        instante = time.monotonic() if agora is None else agora
        cliente_hash = self._hash(cliente or "anonimo")
        with self._trava:
            self._expirar(instante)
            do_cliente = sum(1 for s in self._sessoes.values() if s.cliente_hash == cliente_hash)
            if do_cliente >= self.configuracao.teto_por_cliente:
                self._recusadas += 1
                self._evento("recusada", cliente_hash, "teto por cliente atingido", instante)
                raise TetoAtingido("teto de sessões por cliente atingido")
            if len(self._sessoes) >= self.configuracao.teto:
                despejada = self._despejar(instante) if self.configuracao.politica == "despejar_ociosa" else False
                if not despejada:
                    self._recusadas += 1
                    self._evento("recusada", cliente_hash, "teto global atingido", instante)
                    raise TetoAtingido("teto global de sessões atingido")
            sessao_id = secrets.token_urlsafe(32)
            while sessao_id in self._sessoes:
                sessao_id = secrets.token_urlsafe(32)
            self._sessoes[sessao_id] = _Sessao(instante, instante, cliente_hash)
            self._criadas += 1
            self._pico = max(self._pico, len(self._sessoes))
            self._evento("criada", sessao_id, "sessão criada dentro do teto", instante)
            return sessao_id

    def _despejar(self, agora: float) -> bool:
        candidatas = [
            (s.tocada_em, sid)
            for sid, s in self._sessoes.items()
            if agora - s.tocada_em >= self.configuracao.despejo_apos_ocioso_segundos
        ]
        if not candidatas:
            return False
        _, sid = min(candidatas)
        self._sessoes.pop(sid)
        self._despejadas += 1
        self._evento("despejada", sid, "despejo auditado da sessão mais ociosa sob pressão do teto", agora)
        return True

    def tocar(self, sessao_id: str, agora: float | None = None) -> dict[str, object]:
        instante = time.monotonic() if agora is None else agora
        if not isinstance(sessao_id, str) or not 16 <= len(sessao_id) <= 128:
            raise SessaoInvalida("sessão inválida ou expirada")
        with self._trava:
            self._expirar(instante)
            sessao = self._sessoes.get(sessao_id)
            if sessao is None:
                raise SessaoInvalida("sessão inválida ou expirada")
            sessao.tocada_em = instante
            sessao.chamadas += 1
            return {
                "chamadas": sessao.chamadas,
                "idade_segundos": round(instante - sessao.criada_em, 3),
                "expira_ociosa_em_segundos": self.configuracao.ocioso_segundos,
                "vida_maxima_segundos": self.configuracao.vida_maxima_segundos,
            }

    def fechar(self, sessao_id: str, agora: float | None = None) -> bool:
        instante = time.monotonic() if agora is None else agora
        with self._trava:
            self._expirar(instante)
            if self._sessoes.pop(sessao_id, None) is None:
                return False
            self._encerradas += 1
            self._evento("encerrada", sessao_id, "encerramento pedido pelo cliente", instante)
            return True

    def varrer(self, agora: float | None = None) -> int:
        instante = time.monotonic() if agora is None else agora
        with self._trava:
            return self._expirar(instante)

    def metricas(self, agora: float | None = None) -> dict[str, object]:
        instante = time.monotonic() if agora is None else agora
        with self._trava:
            self._expirar(instante)
            ativas = len(self._sessoes)
            return {
                "sessoes_ativas": ativas,
                "teto": self.configuracao.teto,
                "teto_por_cliente": self.configuracao.teto_por_cliente,
                "ocupacao_percentual": round(100.0 * ativas / self.configuracao.teto, 2),
                "ocioso_segundos": self.configuracao.ocioso_segundos,
                "vida_maxima_segundos": self.configuracao.vida_maxima_segundos,
                "politica": self.configuracao.politica,
                "criadas": self._criadas,
                "expiradas": self._expiradas,
                "despejadas": self._despejadas,
                "recusadas": self._recusadas,
                "encerradas": self._encerradas,
                "pico_ativas": self._pico,
            }

    def eventos(self, limite: int = 20) -> list[dict[str, object]]:
        if isinstance(limite, bool) or not isinstance(limite, int) or not 1 <= limite <= 200:
            raise ValueError("limite deve ficar entre 1 e 200")
        with self._trava:
            return list(self._eventos)[-limite:]


def simular_carga(tentativas: int, teto: int, ocioso_segundos: float = 300.0) -> dict[str, object]:
    """Prova determinística, sem rede, de que o teto segura sob carga."""
    if isinstance(tentativas, bool) or not 1 <= tentativas <= 100_000:
        raise ValueError("tentativas deve ficar entre 1 e 100000")
    governador = GovernadorSessoes(
        Configuracao(
            teto=teto,
            teto_por_cliente=teto,
            ocioso_segundos=ocioso_segundos,
            vida_maxima_segundos=max(ocioso_segundos, 3600.0),
        )
    )
    aceitas = 0
    for i in range(tentativas):
        try:
            governador.abrir(f"cliente-{i}", agora=1000.0)
            aceitas += 1
        except TetoAtingido:
            # ESP-17: a demonstracao provoca o teto de proposito e mostra o resultado nas metricas seguintes.
            pass
    metricas = governador.metricas(agora=1000.0)
    return {
        "tentativas": tentativas,
        "aceitas": aceitas,
        "limite_segurou": aceitas == min(tentativas, teto),
        **metricas,
    }
