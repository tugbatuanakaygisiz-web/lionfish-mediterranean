"""scripts/h2_testi.py: H2 testinin yardımcıları (#21). Sentetik veriyle; depodaki büyük dosyaları okumaz."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_spec = importlib.util.spec_from_file_location(
    "h2_testi", Path(__file__).resolve().parents[1] / "scripts" / "h2_testi.py")
h2 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(h2)


def _rec():
    return pd.DataFrame({
        "cell":   [1, 1, 2, 3, 3, 4, 5],
        "kaynak": ["GBIF", "LITERATUR", "LITERATUR", "LITERATUR", "OBIS", "LITERATUR", "LITERATUR"],
        "veritabaninda_esi": [False, False, False, True, False, False, False],
    })


def test_literatursuz_sayim_literaturu_saymaz():
    hucre = pd.DataFrame({"cell": [1, 2, 3, 4, 9], "aslan_baligi_kayit": [9, 9, 9, 9, 9]})
    s = h2.kayit_sayisi(hucre, _rec(), literatursuz=True).set_index("cell").aslan_baligi_kayit
    assert s.to_dict() == {1: 1, 2: 0, 3: 1, 4: 0, 9: 0}
    d = h2.kayit_sayisi(hucre, _rec(), literatursuz=False).set_index("cell").aslan_baligi_kayit
    assert d.to_dict() == {1: 2, 2: 1, 3: 2, 4: 1, 9: 0}
    assert (hucre.aslan_baligi_kayit == 9).all()  # girdi değişmez


def test_literatur_hucresi_esi_olani_ve_disaridakini_almaz():
    lit, db = h2.literatur_hucreleri(_rec(), hucreler=[1, 2, 3, 4])
    assert lit.to_dict() == {1: 1, 2: 1, 4: 1}   # 3: eşi var; 5: kıyı hücresi değil
    assert db.to_dict() == {1: 1, 2: 0, 4: 0}    # bağımsız = GBIF/OBIS kaydı 0 olanlar


def test_bagimsiz_hucre_gbif_obis_kaydi_olani_almaz():
    # #43: ana satırın kümesi; "literatür hücresi = bağımsız" bozması eski testlerden geçiyordu
    b = h2.bagimsiz_mi([1, 2, 0, 3], [0, 1, 0, 0])
    assert b.tolist() == [True, False, False, True]


def test_mann_whitney_yonu_ve_etki_buyuklugu():
    yuksek = h2.mw_satiri([0.9, 0.8, 0.85], [0.1, 0.2, 0.3, 0.4])
    assert yuksek["auc"] == 1.0 and yuksek["p"] < 0.05 and yuksek["p_olcutu_gecti"]
    assert yuksek["ortanca_farki"] == pytest.approx(0.85 - 0.25)
    dusuk = h2.mw_satiri([0.1, 0.2, 0.15], [0.5, 0.6, 0.7, 0.8])
    assert dusuk["auc"] == 0.0 and dusuk["p"] > 0.5 and not dusuk["p_olcutu_gecti"]  # tek yönlü
    karisik = h2.mw_satiri([0.5, 0.2], [0.3, 0.4, 0.1])
    assert karisik["auc"] == pytest.approx(karisik["U"] / 6) and karisik["U"] == 4  # 0,5 üç, 0,2 bir hücreyi geçer


def _tr():
    rng = np.random.default_rng(0)
    n = 30
    tr = pd.DataFrame({"literatur": [True] * 6 + [False] * (n - 6),
                       "bagimsiz": [True] * 3 + [False] * (n - 3),
                       "marmara": [False] * 20 + [True] * 10})
    return tr, {"duzeltilmis": rng.random(n), "duzeltilmemis": rng.random(n)}


def test_sekiz_satir_marmarasiz_ve_tek_ana():
    tr, p = _tr()
    s = h2.satirlar(tr, p)
    assert len(s) == 8 and sum(x["ana"] for x in s) == 1
    a = next(x for x in s if x["ana"])
    assert (a["model"], a["kume"], a["karsilastirma"]) == h2.ANA == ("duzeltilmis", "bagimsiz", "marmarasiz")
    assert (a["n_literatur"], a["n_karsilastirma"]) == (3, 14)          # Marmara'nın 10 hücresi çıktı
    m = next(x for x in s if x["model"] == "duzeltilmis" and x["kume"] == "tumu" and x["karsilastirma"] == "marmarali")
    assert (m["n_literatur"], m["n_karsilastirma"]) == (6, 24)


def test_karar_yalniz_ana_satirdan():
    tr, p = _tr()
    p["duzeltilmis"][:3] = 1.0      # bağımsız literatür hücreleri en yüksek
    p["duzeltilmemis"][:] = 0.5
    k = h2.karar(h2.satirlar(tr, p))
    assert k["h2"] == "desteklendi" and k["yon_h2_ile_uyumlu"] and k["betimleyici"]
    p["duzeltilmis"][:3] = 0.0
    p["duzeltilmemis"][:3] = 1.0    # düzeltilmemiş model yüksek bulsa da karar değişmez
    k = h2.karar(h2.satirlar(tr, p))
    assert k["h2"] == "desteklenmedi" and not k["yon_h2_ile_uyumlu"]


def _kiyi(n_blok=10, her=6, seed=0):
    rng = np.random.default_rng(seed)
    n = n_blok * her
    t = pd.DataFrame({"cell": np.arange(n), "blok": np.repeat(np.arange(n_blok), her),
                      "a": rng.normal(size=n), "b": rng.normal(size=n)})
    t["var"] = (t.a + rng.normal(scale=0.5, size=n) > 0).astype(int)
    return t


@pytest.mark.parametrize("yontem", ["ana", "eski"])
def test_puan_hucrenin_kendi_etiketini_gormez(yontem):
    """Bir hücrenin etiketini değiştirmek kendi puanını değiştirmemeli (blok dışı tahmin)."""
    t = _kiyi()
    ana = t[t.cell % 5 != 0].reset_index(drop=True)  # model hücreleri: bazı hücreler çabasız
    folds = h2.sn.bolumlemeler(np.unique(t.blok), tekrar=3)
    p1, n1 = h2.blok_disi_puan(t, ana, ["a", "b"], yontem, folds, n_jobs=1)
    hedef = 7
    t2, ana2 = t.copy(), ana.copy()
    t2.loc[t2.cell == hedef, "var"] ^= 1
    ana2.loc[ana2.cell == hedef, "var"] ^= 1
    p2, _ = h2.blok_disi_puan(t2, ana2, ["a", "b"], yontem, folds, n_jobs=1)
    assert p1[hedef] == pytest.approx(p2[hedef])
    assert (n1 == 3).all()               # her hücre her bölümlemede bir kez tahmin edilir
    assert not np.allclose(p1, p2)       # ama etiket başka hücrelerin modelini değiştirir


def test_eski_yontem_butun_kiyiyla_egitilir():
    """Düzeltilmiş ve düzeltilmemiş puan farklı eğitim kümesinden gelir."""
    t = _kiyi()
    ana = t[t.cell % 3 != 0].reset_index(drop=True)
    folds = h2.sn.bolumlemeler(np.unique(t.blok), tekrar=2)
    pa, _ = h2.blok_disi_puan(t, ana, ["a", "b"], "ana", folds, n_jobs=1)
    pe, _ = h2.blok_disi_puan(t, ana, ["a", "b"], "eski", folds, n_jobs=1)
    pt, _ = h2.blok_disi_puan(t, t, ["a", "b"], "ana", folds, n_jobs=1)
    assert not np.allclose(pa, pe) and np.allclose(pe, pt)
