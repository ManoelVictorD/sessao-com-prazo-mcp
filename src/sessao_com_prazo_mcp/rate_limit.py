"""Limite de chamadas por ferramenta, janela deslizante simples."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

_LIMITE_POR_MINUTO = 120
_janelas: dict[str, deque[float]] = defaultdict(deque)
_trava = threading.Lock()


def permitir(chave: str, agora: float | None = None) -> bool:
    instante = time.monotonic() if agora is None else agora
    with _trava:
        janela = _janelas[chave]
        while janela and instante - janela[0] >= 60.0:
            janela.popleft()
        if len(janela) >= _LIMITE_POR_MINUTO:
            return False
        janela.append(instante)
        return True


def limpar() -> None:
    with _trava:
        _janelas.clear()
