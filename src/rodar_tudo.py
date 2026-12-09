"""Roda o projeto inteiro em sequência: os três notebooks (Restart & Run All) e os geradores de documentos.

Uso, na raiz do projeto:  python src/rodar_tudo.py
Na primeira vez, o notebook 01 baixa cerca de 500 MB das fontes oficiais (ANP, Banco Central e IBGE).
"""
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NOTEBOOKS = ["01_extracao_integracao", "02_etl_sql", "03_eda_visualizacao"]
SCRIPTS = ["gerar_diagrama.py", "gerar_resumo_executivo.py", "gerar_slides.py", "gerar_roteiro.py"]

for nb in NOTEBOOKS:
    inicio = time.time()
    print(f"Executando notebooks/{nb}.ipynb ...", flush=True)
    subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                    "--ExecutePreprocessor.timeout=3600", f"{nb}.ipynb"], check=True, cwd=RAIZ / "notebooks")
    print(f"  ok ({time.time() - inicio:.0f} s)")

for script in SCRIPTS:
    subprocess.run([sys.executable, str(RAIZ / "src" / script)], check=True, cwd=RAIZ / "src")

print("\nPronto: dados/projeto.db, dados/tratados/, figuras/ e docs/ atualizados.")
