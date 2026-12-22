"""E2E MCP real por stdio: listar ferramentas e chamar cada uma."""

import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

RAIZ = Path(__file__).resolve().parents[1]


async def test_e2e_stdio_ferramentas():
    ambiente = dict(os.environ)
    ambiente["PYTHONPATH"] = str(RAIZ / "src")
    parametros = StdioServerParameters(
        command=sys.executable,
        args=["-m", "sessao_com_prazo_mcp", "--transporte", "stdio"],
        env=ambiente,
    )
    async with stdio_client(parametros) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            nomes = {f.name for f in (await sessao.list_tools()).tools}
            assert nomes == {
                "metricas_sessoes",
                "saude_sessoes",
                "simular_carga_sessoes",
                "consultar_valor_publico",
                "explicar_caso",
                "consultar_auditoria",
            }
            resultado = await sessao.call_tool("simular_carga_sessoes", {"tentativas": 500, "teto": 64})
            assert json.loads(resultado.content[0].text)["simulacao"]["limite_segurou"] is True
            resultado = await sessao.call_tool("explicar_caso", {})
            assert json.loads(resultado.content[0].text)["cve"]["id"] == "CVE-2026-59490"
