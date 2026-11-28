"""Descarga del valor tasado de vivienda libre (Ministerio de Vivienda y Agenda Urbana)."""

import argparse
from pathlib import Path

import pandas as pd
import requests

RAW_DIR = Path("data/raw")


def download_file(url: str, dest: Path) -> Path:
    """Descarga un archivo en streaming y lo guarda en `dest`."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
    return dest


def describe_excel(path: Path, rows: int = 8) -> None:
    """Imprime las hojas del Excel y sus primeras filas, para inspeccionar su estructura."""
    xls = pd.ExcelFile(path)
    for name in xls.sheet_names:
        print(f"\n=== Hoja: {name} ===")
        print(xls.parse(name, header=None, nrows=rows).to_string())


def main() -> None:
    parser = argparse.ArgumentParser(description="Descarga el Excel de valor tasado.")
    parser.add_argument("--url", required=True, help="Enlace directo al Excel del Ministerio")
    args = parser.parse_args()

    suffix = Path(args.url.split("?")[0]).suffix or ".xlsx"
    dest = download_file(args.url, RAW_DIR / f"mivau_valor_tasado{suffix}")
    print(f"Descargado en {dest}")
    describe_excel(dest)


if __name__ == "__main__":
    main()
