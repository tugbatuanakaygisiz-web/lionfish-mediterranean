"""scripts/mpaeu.py (#106): mpaeu karşılaştırması. Ham raster depoda yok; testler yapay veriyle ve depodaki
küçük tablolarla çalışır, internete çıkmaz."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("mpaeu", ROOT / "scripts" / "mpaeu.py")
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)


def test_pencere_hucrenin_25_pikseli():
    r, c = mp.pencere(30.775, 29.025)  # hücre 30,65–30,90 °K, 28,90–29,15 °D
    assert (r.stop - r.start, c.stop - c.start) == (5, 5)
    ust, sol = mp.LAT0 - r.start * mp.PIKSEL, mp.LON0 + c.start * mp.PIKSEL
    assert ust == pytest.approx(30.9) and sol == pytest.approx(28.9)
    assert mp.LAT0 - r.stop * mp.PIKSEL == pytest.approx(30.65)
    assert mp.LON0 + c.stop * mp.PIKSEL == pytest.approx(29.15)


def test_hucre_degerleri_kurallari():
    E = 0.6399
    # 4 geçerli piksel, 2'si uygun: tam yarı uygun sayılır
    n, ort, pay, uyg, her = mp.hucre_degerleri([64, 64, 63, 10, 255], None, E)
    assert (n, pay, uyg, her) == (4, 0.5, 1.0, 1.0) and ort == pytest.approx(0.5025)
    # 64 / 100 = 0,64 ≥ 0,6399; 63 değil
    assert mp.hucre_degerleri([63, 63, 64], None, E)[3] == 0.0
    # maskede 0 olan piksel uygun değil
    assert mp.hucre_degerleri([90, 90], [0, 1], E)[2] == 0.5
    assert mp.hucre_degerleri([90, 90, 90], [0, 0, 1], E)[3] == 0.0
    # hiç geçerli piksel yok: karşılaştırılamaz
    n, ort, pay, uyg, her = mp.hucre_degerleri([255] * 25, None, E)
    assert n == 0 and np.isnan(ort) and np.isnan(uyg)


def test_olculer_elle_hesapla():
    # a=3, b=1, c=2, d=4 → n=10; p1=0,4; p2=0,5; po=0,7; pe=0,5; κ=0,4; J=0,5; J0=0,2/0,7
    biz = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, np.nan]
    onl = [1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1]
    o = mp.olculer(biz, onl)
    assert (o["n"], o["ikisi"], o["yalniz_biz"], o["yalniz_mpaeu"], o["hicbiri"]) == (10, 3, 1, 2, 4)
    assert o["kappa"] == pytest.approx(0.4) and o["jaccard"] == pytest.approx(0.5)
    assert o["jaccard_sans"] == pytest.approx(round(0.2 / 0.7, 4)) and o["uyum"] == pytest.approx(0.7)


def test_okuma_kurali():
    t = dict(mpaeu_oran=0.5, jaccard=0.6, jaccard_sans=0.4)
    assert mp.okuma({**t, "kappa": 0.45}) == "büyük ölçüde aynı yerler"
    assert mp.okuma({**t, "kappa": 0.45, "jaccard": 0.3}) == "kısmen uyuşuyor"
    assert mp.okuma({**t, "kappa": 0.2}) == "kısmen uyuşuyor"
    assert mp.okuma({**t, "kappa": 0.19}) == "uyuşmuyor"
    assert mp.okuma({**t, "kappa": 0.9, "mpaeu_oran": 0.95}).startswith("uç oran")
    assert mp.okuma({**t, "kappa": 0.9, "mpaeu_oran": 0.05}).startswith("uç oran")


def test_ayni_sayida():
    skor = [0.9, np.nan, 0.1, 0.5, 0.7]
    biz = [1, 1, 0, 1, 0]           # karşılaştırılabilen hücrelerde bizim uygun sayımız 2
    out = mp.ayni_sayida(skor, biz)
    assert np.isnan(out[1]) and list(out[[0, 2, 3, 4]]) == [1, 0, 0, 1]


@pytest.fixture(scope="module")
def depo():
    return pd.read_csv(mp.CSV), json.loads(mp.JSON.read_text(encoding="utf-8"))


def test_depodaki_tablo_json_ile_ayni(depo):
    t, s = depo
    h = pd.read_csv(mp.DATA / "senaryo_hucre.csv")
    assert len(t) == len(h) == s["hucre"]["kiyi"] == 351
    assert (t.orman_uygun_bugun.values == h.orman_uygun_bugun.values).all()
    o = mp.olculer(t.orman_uygun_bugun, t.mpaeu_uygun)
    assert {k: o[k] for k in o} == {k: s["ana"][k] for k in o}
    assert s["ana"]["okuma"] == mp.okuma(o)
    assert (t.kategori.values == mp.kategori(t)).all()
    assert (t.kategori == "karsilastirilamaz").sum() == s["hucre"]["karsilastirilamaz"]
    assert t.mpaeu_uygun.isna().equals(t.mpaeu_gecerli_piksel.eq(0))
    for ad, sut in {"A_maskesiz": "mpaeu_uygun_maskesiz", "B_gevsek": "mpaeu_uygun_gevsek",
                    "C_ayni_sayida": "mpaeu_uygun_ayni_sayida", "D_p10": "mpaeu_uygun_p10"}.items():
        assert mp.olculer(t.orman_uygun_bugun, t[sut])["kappa"] == s["duyarlilik"][ad]["kappa"], ad
    assert s["mpaeu"]["esik_max_spec_sens"] == pytest.approx(0.6399)


def test_mpaeu_degiskenlerinde_en_dusuk_sicaklik_yok(depo):
    """Belgedeki iddia JSON'daki (mpaeu log.json'dan okunan) değişken listesiyle aynı."""
    d = depo[1]["mpaeu"]["degiskenler"]
    assert "thetao_max" in d and "thetao_range" in d
    assert not any(v.startswith("thetao_min") or v == "thetao_mean" for v in d)
