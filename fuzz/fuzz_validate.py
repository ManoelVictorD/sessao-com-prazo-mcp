"""Alvo de fuzz do governador: entrada arbitrária nunca passa do teto.

Uso: python fuzz/fuzz_validate.py (atheris, workflow agendado).
Sem atheris, roda uma passada determinística de fumaça.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sessao_com_prazo_mcp.sessoes import (  # noqa: E402
    Configuracao,
    GovernadorSessoes,
    SessaoInvalida,
    TetoAtingido,
)

_GOV = GovernadorSessoes(
    Configuracao(
        teto=4, teto_por_cliente=4, ocioso_segundos=10.0, vida_maxima_segundos=100.0, despejo_apos_ocioso_segundos=5.0
    )
)
_RELOGIO = [0.0]


def exercitar(dados: bytes) -> None:
    _RELOGIO[0] += (dados[0] % 7) if dados else 1.0
    texto = dados.decode("utf-8", errors="ignore")[:200]
    try:
        if dados[:1] == b"a":
            _GOV.abrir(texto or "cliente", agora=_RELOGIO[0])
        elif dados[:1] == b"t":
            _GOV.tocar(texto, agora=_RELOGIO[0])
        elif dados[:1] == b"f":
            _GOV.fechar(texto, agora=_RELOGIO[0])
        else:
            _GOV.varrer(agora=_RELOGIO[0])
    except (TetoAtingido, SessaoInvalida):
        # ESP-17: recusa esperada do governador; o invariante abaixo e o veredito do fuzz.
        pass
    assert _GOV.metricas(agora=_RELOGIO[0])["sessoes_ativas"] <= 4


def main() -> int:
    try:
        import atheris
    except ImportError:
        for amostra in [b"", b"a cliente", b"t " + b"x" * 40, b"\x00\xff" * 50, b"f nada", b"z"]:
            exercitar(amostra)
        print("fuzz fumaça OK (atheris ausente neste ambiente)")
        return 0
    atheris.Setup(sys.argv, exercitar)
    atheris.Fuzz()
    return 0


if __name__ == "__main__":
    sys.exit(main())
