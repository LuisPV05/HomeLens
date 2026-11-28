import pandas as pd

from src.data.clean import clean_ine, clean_mivau, normalizar_nombre


def test_normalizar_nombre():
    assert normalizar_nombre("Rioja, La") == "La Rioja"
    assert normalizar_nombre("Balears, Illes") == "Illes Balears"
    assert normalizar_nombre("Murcia, Region de") == "Región de Murcia"
    assert normalizar_nombre("Madrid") == "Madrid"
    assert pd.isna(normalizar_nombre(None))


def test_clean_mivau_asigna_nivel_normaliza_y_ordena():
    df = pd.DataFrame(
        {
            "fecha": pd.to_datetime(
                ["2020-07-01", "2020-01-01", "2020-01-01", "2020-01-01", "2020-01-01"]
            ),
            "regimen": ["Libre"] * 5,
            "provincia": ["Total CCAA", "Total CCAA", "Coruña, A", "Ceuta y Melilla", "Total CCAA"],
            "comunidad_autonoma": [
                "Total nacional",
                "Rioja, La",
                "Galicia",
                "Ceuta y Melilla",
                None,
            ],
        }
    )
    out = clean_mivau(df)
    assert set(out["nivel"]) == {"nacional", "ccaa", "provincia", "agrupado", "desconocido"}
    assert "La Rioja" in set(out["comunidad_autonoma"])
    assert "A Coruña" in set(out["provincia"])
    assert out["fecha"].is_monotonic_increasing


def test_clean_ine_quita_espacios_finales():
    df = pd.DataFrame(
        {
            "codigo": ["A", "A"],
            "serie": ["Nacional. General. Índice. ", "Nacional. General. Índice. "],
            "fecha": pd.to_datetime(["2020-04-01", "2020-01-01"]),
            "valor": [2.0, 1.0],
        }
    )
    out = clean_ine(df)
    assert out["serie"].iloc[0] == "Nacional. General. Índice."
    assert out["fecha"].iloc[0] == pd.Timestamp("2020-01-01")


def _fila_navarra(valor):
    return {
        "fecha": pd.Timestamp("2020-01-01"),
        "regimen": "Libre",
        "provincia": "Total CCAA",
        "comunidad_autonoma": "Comunidad Foral de Navarra",
        "valor_eur_m2": valor,
    }


def test_clean_mivau_elimina_duplicados_exactos():
    out = clean_mivau(pd.DataFrame([_fila_navarra(1000.0), _fila_navarra(1000.0)]))
    assert len(out) == 1


def test_clean_mivau_rechaza_misma_clave_con_valores_distintos():
    import pytest

    with pytest.raises(ValueError):
        clean_mivau(pd.DataFrame([_fila_navarra(1000.0), _fila_navarra(2000.0)]))
