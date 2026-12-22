"""Console silencioso da demonstração nos 3 viewports (A39/A96)."""

import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from servidor_demo import servir  # noqa: E402

VIEWPORTS = [
    ("desktop", 1440, 900),
    ("tablet", 768, 1024),
    ("mobile", 390, 844),
]


def main() -> int:
    from playwright.sync_api import sync_playwright

    servidor = servir()
    porta = servidor.server_address[1]
    fio = threading.Thread(target=servidor.serve_forever, daemon=True)
    fio.start()
    problemas: list[str] = []
    try:
        with sync_playwright() as playwright:
            navegador = playwright.chromium.launch()
            for nome, largura, altura in VIEWPORTS:
                pagina = navegador.new_page(viewport={"width": largura, "height": altura})
                pagina.on("console", lambda msg, n=nome: problemas.append(f"{n} console {msg.type}: {msg.text}"))
                pagina.on("pageerror", lambda erro, n=nome: problemas.append(f"{n} pageerror: {erro}"))
                pagina.on(
                    "requestfailed",
                    lambda req, n=nome: problemas.append(f"{n} requestfailed: {req.url}"),
                )
                pagina.goto(f"http://127.0.0.1:{porta}/", wait_until="networkidle")
                pagina.click("[data-preset='into']")
                pagina.click("[data-preset='legitima']")
                pagina.close()
            navegador.close()
    finally:
        servidor.shutdown()
    if problemas:
        print("check_console FALHOU:")
        for problema in problemas:
            print(" -", problema)
        return 1
    print("check_console OK: zero mensagens nos 3 viewports")
    return 0


if __name__ == "__main__":
    sys.exit(main())
