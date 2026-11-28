from src.data.mivau import download_file


class FakeResponse:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, chunk_size):
        yield b"abc"
        yield b"def"


def test_download_file_guarda_el_contenido(tmp_path, monkeypatch):
    monkeypatch.setattr("src.data.mivau.requests.get", lambda *a, **k: FakeResponse())
    dest = download_file("http://ejemplo.es/f.xlsx", tmp_path / "f.xlsx")
    assert dest.read_bytes() == b"abcdef"


def test_clean_frame_renombra_limpia_y_crea_fecha():
    import pandas as pd

    from src.data.mivau import clean_frame

    raw = pd.DataFrame(
        {
            "Año": [1995, 2020],
            "Trimestre": [1, 3],
            "Valor": [None, 1500.5],
            "Régimen": ["Libre ", "Libre"],
            "CPRO": [None, 28.0],
            "Provincia": ["Ceuta y Melilla", "Madrid"],
            "Comunidad_Autónoma": ["Ceuta y Melilla", "Madrid"],
            "CODAUTO": [0.0, 13.0],
        }
    )
    df = clean_frame(raw)
    assert list(df.columns) == [
        "anyo",
        "trimestre",
        "valor_eur_m2",
        "regimen",
        "cod_provincia",
        "provincia",
        "comunidad_autonoma",
        "cod_ccaa",
        "fecha",
    ]
    assert df["fecha"].iloc[1] == pd.Timestamp("2020-07-01")
    assert df["regimen"].iloc[0] == "Libre"
