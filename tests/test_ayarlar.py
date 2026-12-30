"""Ortak ayarlar (K6, #58): dört program aynı çalışma alanı sınırlarını ve yolları kullanır."""
import importlib.util
from pathlib import Path

import pytest

import ayarlar

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def yukle(dosya):
    spec = importlib.util.spec_from_file_location("m_" + dosya[:2], SCRIPTS / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_calisma_alani_sinirlari():
    assert (ayarlar.LAT_MIN, ayarlar.LAT_MAX) == (30.0, 41.0)
    assert (ayarlar.LON_MIN, ayarlar.LON_MAX) == (22.0, 37.0)


@pytest.mark.parametrize("dosya", ["01_indir.py", "02_sicaklik.py", "03_temizle.py"])
def test_programlar_ayni_sinirlari_kullanir(dosya):
    mod = yukle(dosya)
    for ad in ("LAT_MIN", "LAT_MAX", "LON_MIN", "LON_MAX"):
        assert getattr(mod, ad) == getattr(ayarlar, ad), (dosya, ad)


@pytest.mark.parametrize("dosya", ["01_indir.py", "02_sicaklik.py", "03_temizle.py", "04_analiz.py"])
def test_programlar_ayni_yollari_kullanir(dosya):
    mod = yukle(dosya)
    for ad in ("RAW", "DATA", "FIG"):
        if hasattr(mod, ad):
            assert getattr(mod, ad) == getattr(ayarlar, ad), (dosya, ad)


@pytest.mark.parametrize("dosya", ["01_indir.py", "02_sicaklik.py", "03_temizle.py"])
def test_sinirlar_betiklerde_yeniden_yazilmamis(dosya):
    metin = (SCRIPTS / dosya).read_text(encoding="utf-8")
    assert "22.0, 37.0" not in metin and "30.0, 41.0" not in metin
