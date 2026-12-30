"""scripts/arka_plan.py: hedef-grup arka planı (#17). İnternete ve veri dosyalarına çıkmaz."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location(
    "arka_plan", Path(__file__).resolve().parents[1] / "scripts" / "arka_plan.py")
ap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ap)


def _kayit(**k):
    base = {"kayit_id": "GBIF:1", "tur": "Siganus luridus", "veri_seti": "a", "lat": 36.0, "lon": 30.0,
            "tarih_ham": "2020-07-01", "yil": 2020, "kayit_turu": "HUMAN_OBSERVATION",
            "belirsizlik_m": np.nan, "durum": "PRESENT", "gozlemci_ozet": "x"}
    base.update(k)
    return base


def _temiz(rows):
    df = ap.ortak_bicim(pd.DataFrame(rows), pd.DataFrame(columns=ap.SUTUNLAR))
    lats, lons = np.array([35.0, 37.0]), np.array([29.0, 31.0])
    grid = np.zeros((2, 2), dtype=int)  # her yer deniz
    return ap.temizle_hedef(df, lats, lons, grid)


def test_aslan_baligi_hedef_grupta_yok():
    assert not any("Pterois" in t for t in ap.HEDEF_GRUP)
    assert len(set(ap.HEDEF_GRUP)) == len(ap.HEDEF_GRUP) == 19


def test_gozlemci_adi_yazilmaz():
    oz = ap.gozlemci_ozet(["Ayşe Yılmaz", " ayşe yılmaz ", None, ""])
    assert oz[0] == oz[1] and len(oz[0]) == 10 and "yılmaz" not in oz[0]
    assert oz[2] == "" and oz[3] == ""


def test_kopya_tur_tur():
    rows = [_kayit(kayit_id="GBIF:1"), _kayit(kayit_id="GBIF:2"),  # aynı tür, aynı yer ve gün → kopya
            _kayit(kayit_id="GBIF:3", tur="Coris julis")]           # başka tür → ayrı kayıt
    df, ozet = _temiz(rows)
    assert sorted(df.kayit_id) == ["GBIF:1", "GBIF:3"]
    assert "gozlemci" not in df


def test_eleme_kurallari():
    rows = [_kayit(kayit_id="GBIF:1"),
            _kayit(kayit_id="GBIF:2", belirsizlik_m=20_000, lon=30.2),  # > 10 km
            _kayit(kayit_id="GBIF:3", durum="ABSENT", lon=30.4),
            _kayit(kayit_id="GBIF:4", yil=2015, tarih_ham="2015-01-01", lon=30.6)]  # yıl aralığı dışı
    df, _ = _temiz(rows)
    assert list(df.kayit_id) == ["GBIF:1"]


def test_noktalar_tohum_ve_yerine_koyma():
    hg = pd.DataFrame({"kayit_id": [f"k{i}" for i in range(5)], "tur": "t", "lat": 0.0, "lon": 0.0,
                       "cell": [0, 0, 0, 1, 2]})
    a, b = ap.noktalar(hg, n=50), ap.noktalar(hg, n=50)
    pd.testing.assert_frame_equal(a, b)
    assert len(a) == 50  # kayıt azsa yerine koyarak
    c = ap.noktalar(hg, n=3)
    assert c.kayit_id.is_unique  # kayıt çoksa yerine koymadan


def test_hucre_tablosu():
    sea = pd.DataFrame({"cell": [0, 1, 2], "lat": [36.0, 36.25, 40.5], "lon": [30.0, 30.0, 28.0]})
    hg = pd.DataFrame({"cell": [0, 0, 1], "tur": ["Siganus luridus", "Coris julis", "Coris julis"]})
    rec = pd.DataFrame({"cell": [1, 2, 2], "yil": [2020, 2010, 2021]})
    h = ap.hucre_tablosu(hg, rec, sea, coast={0, 1, 2})
    assert list(h.hedef_grup_kayit) == [2, 1, 0]
    assert list(h.hedef_grup_tur) == [2, 1, 0]
    assert list(h.hedef_grup_yabanci_kayit) == [1, 0, 0]
    assert list(h.aslan_baligi_kayit) == [0, 1, 1]  # 2010 kaydı sayılmaz
    assert list(h.arka_plan) == [1, 1, 0]
    assert h.bolge[2] == "Marmara"
