"""scripts/harita.py (#26): harita sayfası internetsiz, tekrar üretilince aynı, sayıları CSV ile aynı."""
import importlib.util
import json
import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("harita", ROOT / "scripts" / "harita.py")
harita = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(harita)


@pytest.fixture(scope="module")
def html():
    return harita.uret()


def gomulu(html):
    return json.loads(re.search(r"const V = (\{.*?\});\n", html).group(1))


def test_depodaki_dosyayla_ayni(html):
    """Tekrar üretilen sayfa depodaki harita/index.html ile aynı (satır sonları hariç)."""
    depodaki = harita.CIKTI.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert html == depodaki


def test_internetsiz(html):
    """Dışarıdan hiçbir şey yüklenmez: dış betik, stil, yazı tipi, görüntü ya da kutucuk yok."""
    for kalip in (r"<script[^>]*\bsrc=", r"<link\b", r"<img\b", r"url\(", r"@import", r"@font-face",
                  r"fetch\(", r"XMLHttpRequest", r"<iframe"):
        assert not re.search(kalip, html, re.I), kalip


def test_sayilar_csv_ile_ayni(html):
    v = gomulu(html)
    cephe = pd.read_csv(harita.DATA / "yayilim_cephesi.csv")
    yillar = pd.Series([k[2] for k in v["kayit"]])
    assert len(v["kayit"]) == len(harita.analiz_kayitlari()) == cephe.n.iloc[-1]
    for r in cephe.itertuples():  # n = o yıla kadarki toplam kayıt
        assert (yillar <= r.yil).sum() == r.n, r.yil
        oncu, yer, tam = v["cephe"][str(r.yil)]
        assert oncu == pytest.approx(r.kuzey_oncu, abs=1e-3)
        assert (yer is None) == pd.isna(r.kuzey_yerlesik)
        if yer is not None:
            assert yer == pytest.approx(r.kuzey_yerlesik, abs=1e-3)
        assert tam == bool(r.tam_yil)
    assert sum(v["kaynak"].values()) == len(v["kayit"])
    assert v["yil"] == [int(yillar.min()), int(yillar.max())]


def test_gozlemci_ve_kimlik_yok(html):
    rec = pd.read_csv(harita.DATA / "temiz_kayitlar.csv", usecols=["kayit_id"])
    assert not any(k in html for k in rec.kayit_id.head(200))
    assert "gozlemci" not in html


def test_gerekli_notlar(html):
    for metin in ("Kayıt yok, tür yok demek değildir", "2026 eksik bir yıl", "CC BY-NC 4.0",
                  "10.15468/dl.8yec2h", "ORMEF", 'type="range"', "Oynat"):
        assert metin in html, metin


def test_koordinat_donusumu():
    x, y = harita.xy([41.0, 30.0], [22.0, 37.0])
    assert list(x) == [0.0, round(15 * harita.COS * 100, 1)] and list(y) == [0.0, 1100.0]
