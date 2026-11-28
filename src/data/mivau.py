"""Ingesta del valor tasado de vivienda (Ministerio de Vivienda y Agenda Urbana)."""

from pathlib import Path

import pandas as pd
import requests

CSV_URL = "https://cdn.mivau.gob.es/portal-web-mivau/Datos_MIVAU/CSV/VDP006_01.csv"
RAW_DIR = Path("data/raw")
HEADERS = {"User-Agent": "Mozilla/5.0"}

COLUMNS = {
    "Año": "anyo",
    "Trimestre": "trimestre",
    "Valor": "valor_eur_m2",
    "Régimen": "regimen",
    "CPRO": "cod_provincia",
    "Provincia": "provincia",
    "Comunidad_Autónoma": "comunidad_autonoma",
    "CODAUTO": "cod_ccaa",
}


def download_file(url: str, dest: Path) -> Path:
    """Descarga un archivo en streaming y lo guarda en `dest`."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers=HEADERS, stream=True, timeout=120) as response:
        response.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
    return dest


def clean_frame(raw: pd.DataFrame) -> pd.DataFrame:
    """Renombra columnas, limpia textos, tipa códigos y crea la fecha del trimestre."""
    df = raw.rename(columns=COLUMNS).copy()
    for col in ("regimen", "provincia", "comunidad_autonoma"):
        df[col] = df[col].str.strip()
    df["cod_provincia"] = df["cod_provincia"].astype("Int64")
    df["cod_ccaa"] = df["cod_ccaa"].astype("Int64")
    df["fecha"] = pd.to_datetime(
        {"year": df["anyo"], "month": (df["trimestre"] - 1) * 3 + 1, "day": 1}
    )
    return df


def parse_csv(path: Path) -> pd.DataFrame:
    """Lee el CSV del Ministerio y devuelve el DataFrame limpio."""
    raw = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    return clean_frame(raw)


def main() -> Path:
    """Descarga el CSV, lo limpia y lo guarda como parquet en data/raw."""
    csv_path = download_file(CSV_URL, RAW_DIR / "mivau_valor_tasado.csv")
    df = parse_csv(csv_path)
    output = RAW_DIR / "mivau_valor_tasado.parquet"
    df.to_parquet(output, index=False)
    print(f"Guardadas {len(df)} filas en {output}")
    return output


if __name__ == "__main__":
    main()
