"""scripts/yokluk.py: betimleyici karşılaştırmanın yardımcıları (#19). İnternete ve veri dosyalarına çıkmaz."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location(
    "yokluk", Path(__file__).resolve().parents[1] / "scripts" / "yokluk.py")
yk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(yk)


def test_yuzdelik_sira():
    assert yk.yuzdelik_sira(0.5, [0.1, 0.5, 0.9, 1.0]) == 50.0
    assert yk.yuzdelik_sira(0.05, [0.1, 0.2]) == 0.0


def test_yer_adi():
    assert yk.yer_adi(39.9586, 23.6823) == ("Halkidiki", "Dokos")
    assert yk.yer_adi(30.0, 30.0) == ("?", "?")


def test_blok_disi_tahmin_yalniz_test_blogunda():
    rng = np.random.default_rng(0)
    n = 80
    t = pd.DataFrame({"cell": range(n), "lat": rng.uniform(31, 41, n), "lon": rng.uniform(22, 37, n),
                      "a": rng.normal(size=n), "hedef_grup_kayit": 1})
    t["var"] = (t.a > 0).astype(int)
    t["blok"] = np.floor(t.lat / 2) * 100 + np.floor(t.lon / 2)
    uyg, say = yk.blok_disi_uygunluk(t, t, ["a"], tekrar=3, n_jobs=1)
    assert len(uyg) == n and (say <= 3).all() and np.nanmax(uyg) <= 1
    # her bölümlemede bir hücre en fazla bir kez (kendi bloğu dışarıdayken) tahmin alır
    f = dict(zip(np.unique(t.blok), np.arange(len(np.unique(t.blok))) % 5))
    p = yk.tek_bolumleme(t, t, ["a"], f)
    assert np.isfinite(p).sum() <= n
