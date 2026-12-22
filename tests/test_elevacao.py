"""Nascimento completo: piso, design, canario e zero residuo."""

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _texto(caminho: str) -> str:
    return (RAIZ / caminho).read_text(encoding="utf-8")


def test_sem_inner_html_na_demo():
    for caminho in ["docs/app.js", "docs/frame-buster.js", "docs/index.html"]:
        assert "innerHTML" not in _texto(caminho)


def test_sem_travessao_nos_textos():
    for caminho in RAIZ.rglob("*"):
        if caminho.is_file() and caminho.suffix in {".md", ".html", ".js", ".py", ".css", ".toml", ".yml"}:
            if ".git" in caminho.parts or ".venv-local" in caminho.parts:
                continue
            assert "\u2014" not in caminho.read_text(encoding="utf-8"), caminho


def test_sem_residuo_do_modelo():
    proibidos = ["somente-leitura", "somente_leitura", "154815", "armadaine", "sala de leitura", "select into"]
    for caminho in RAIZ.rglob("*"):
        if caminho.is_file() and caminho.suffix in {".md", ".html", ".js", ".py", ".css", ".toml", ".yml", ".json"}:
            if (
                ".git" in caminho.parts
                or ".venv-local" in caminho.parts
                or "visual-baselines" in caminho.parts
                or caminho.name == "test_elevacao.py"
            ):
                continue
            conteudo = caminho.read_text(encoding="utf-8").lower()
            for palavra in proibidos:
                assert palavra not in conteudo, f"{palavra} em {caminho.relative_to(RAIZ)}"


def test_identidade_propria_com_tokens():
    css = _texto("docs/styles.css")
    for token in ["#211511", "#f4e8d3", "#c7512c", "#5f7231", "--noite", "--papel", "--brasa", "--oliva"]:
        assert token in css
    for paleta in ["#0a1628", "#00d4b8", "#ffb020"]:
        assert paleta not in css.lower()


def test_ui_sem_monolito():
    for caminho in ["docs/index.html", "docs/app.js", "docs/styles.css"]:
        assert len(_texto(caminho).splitlines()) <= 500, caminho


def test_canario_a49_no_readme_e_threat():
    padrao = re.compile(r"https://[a-z0-9]+\.canarytokens\.com/")
    readme = padrao.findall(_texto("README.md"))
    threat = padrao.findall(_texto("THREAT-MODEL.md"))
    assert readme and readme == threat


def test_security_txt_presente():
    conteudo = _texto("docs/.well-known/security.txt")
    assert "Contact:" in conteudo and "Expires:" in conteudo


def test_dependabot_com_cooldown():
    conteudo = _texto(".github/dependabot.yml")
    assert conteudo.count("cooldown:") >= 3
    assert "default-days: 7" in conteudo


def test_workflows_fixados_por_sha():
    for caminho in (RAIZ / ".github" / "workflows").glob("*.yml"):
        for linha in caminho.read_text(encoding="utf-8").splitlines():
            achado = re.search(r"uses:\s*(\S+)", linha)
            if achado:
                assert re.search(r"@[0-9a-f]{40}$", achado.group(1)), f"{caminho.name}: {linha.strip()}"


def test_codeowners_e_licenca_mit():
    assert "ManoelVictorD" in _texto(".github/CODEOWNERS")
    assert "MIT License" in _texto("LICENSE")


def test_gitleaks_com_regras_padrao():
    assert "useDefault = true" in _texto(".gitleaks.toml")


def test_cobertura_com_threshold():
    assert "fail_under" in _texto("pyproject.toml")


def test_orcamento_performance_registrado():
    orcamento = json.loads(_texto("scripts/perf-budget.json"))
    assert orcamento["teto_bytes"] > 0
    assert orcamento["medido_bytes"] > 0
    assert orcamento["medido_bytes"] <= orcamento["teto_bytes"]


def test_baselines_visuais_versionadas():
    for nome in ["desktop", "tablet", "mobile"]:
        arquivo = RAIZ / "tests" / "visual-baselines" / f"{nome}.png"
        assert arquivo.exists() and arquivo.stat().st_size > 1000


def test_docs_de_auditoria_presentes():
    for caminho in [
        "docs/MATRIZ-TESTES.md",
        "docs/AUDITORIA-ESPECIALIZADA.md",
        "docs/ESPECIALISTAS.md",
        "docs/ARSENAL-2026-12-22.md",
        "docs/DESIGN.md",
        "INCIDENT-RESPONSE.md",
        "THREAT-MODEL.md",
    ]:
        assert (RAIZ / caminho).exists(), caminho
    auditoria = _texto("docs/AUDITORIA-ESPECIALIZADA.md")
    for numero in range(1, 10):
        assert f"AUD-0{numero}" in auditoria
    especialistas = _texto("docs/ESPECIALISTAS.md")
    for numero in range(1, 22):
        assert f"ESP-{numero:02d}" in especialistas
