"""Limpieza de los datos crudos del INE y del Ministerio de Vivienda."""

import re
from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

NOMBRES_CORREGIDOS = {"Region de Murcia": "Región de Murcia"}


def normalizar_nombre(nombre):
    """Convierte 'Rioja, La' en 'La Rioja'. Deja intactos los nulos y los textos sin coma."""
    if pd.isna(nombre):
        return nombre
    nombre = re.sub(r"^(.+), (.+)$", r"\2 \1", nombre.strip())
    return NOMBRES_CORREGIDOS.get(nombre, nombre)


def asignar_nivel(df: pd.DataFrame) -> np.ndarray:
    """Clasifica cada fila: nacional, ccaa, provincia, agrupado o desconocido."""
    comunidad_nula = df["comunidad_autonoma"].isna()
    es_total_ccaa = df["provincia"] == "Total CCAA"
    condiciones = [
        df["comunidad_autonoma"] == "Total nacional",
        es_total_ccaa & ~comunidad_nula,
        df["provincia"] == "Ceuta y Melilla",
        es_total_ccaa & comunidad_nula,
    ]
    niveles = ["nacional", "ccaa", "agrupado", "desconocido"]
    return np.select(condiciones, niveles, default="provincia")


def clean_mivau(df: pd.DataFrame) -> pd.DataFrame:
    """Añade el nivel geográfico, normaliza nombres y ordena por fecha."""
    out = df.copy()
    out["nivel"] = asignar_nivel(out)
    out["provincia"] = out["provincia"].map(normalizar_nombre)
    out["comunidad_autonoma"] = out["comunidad_autonoma"].map(normalizar_nombre)
    out = out.drop_duplicates()
    orden = ["fecha", "regimen", "nivel", "comunidad_autonoma", "provincia"]
    if out.duplicated(orden).any():
        raise ValueError("Hay filas con la misma clave y valores distintos")
    return out.sort_values(orden).reset_index(drop=True)


def clean_ine(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia los espacios finales de las series y ordena por serie y fecha."""
    out = df.copy()
    out["serie"] = out["serie"].str.strip()
    return out.sort_values(["codigo", "fecha"]).reset_index(drop=True)


def main() -> None:
    """Lee los parquet crudos y guarda las versiones limpias en data/processed."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    ine = clean_ine(pd.read_parquet(RAW_DIR / "ine_ipv_25171.parquet"))
    ine.to_parquet(PROCESSED_DIR / "ine_ipv_25171.parquet", index=False)
    print(f"IPV: {len(ine)} filas")

    mivau = clean_mivau(pd.read_parquet(RAW_DIR / "mivau_valor_tasado.parquet"))
    mivau.to_parquet(PROCESSED_DIR / "mivau_valor_tasado.parquet", index=False)
    print(f"Valor tasado: {len(mivau)} filas")
    print(mivau["nivel"].value_counts())


if __name__ == "__main__":
    main()
