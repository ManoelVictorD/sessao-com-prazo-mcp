# Testes

Como rodar tudo localmente:

```bash
pip install -r requirements-dev.txt
pip install -e .
pytest -q --cov=sessao_com_prazo_mcp --cov-report=term-missing
ruff check src tests fuzz scripts
ruff format --check src tests fuzz scripts
python -m mypy src
bandit -r src -ll
python scripts/check_data.py
python scripts/check_frescor.py
python scripts/sync_demo_data.py --check
python scripts/mutation_check.py
python scripts/ia_adversarial_check.py
python scripts/check_console.py
python scripts/visual_regression.py
npm ci --ignore-scripts --prefix tools-axe
node scripts/axe-check.mjs
node scripts/perf-budget.mjs
```

Matriz completa com camada, ferramenta e comando em `docs/MATRIZ-TESTES.md`.
