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
