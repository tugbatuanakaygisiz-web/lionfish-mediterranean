"""scripts/model.py: model karşılaştırması (#18). Veri dosyalarına çıkmaz; küçük yapay veriyle."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location(
    "model", Path(__file__).resolve().parents[1] / "scripts" / "model.py")
md = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(md)


def _veri(n=120, seed=0):
    rng = np.random.default_rng(seed)
    lat = rng.uniform(31, 41, n).round(3)
    lon = rng.uniform(22, 37, n).round(3)
    hucre = pd.DataFrame({"cell": np.arange(n), "lat": lat, "lon": lon})
    kis = 20 - (lat - 31) + rng.normal(0, 0.5, n)
    hx = hucre.assign(kis_min=kis, agustos_ort=26 + rng.normal(0, 1, n), log_sig_nokta_50m=rng.uniform(0, 3, n))
    var = (kis > 15).astype(int)
    hucre["aslan_baligi_kayit"] = var * 3
    hucre["hedef_grup_kayit"] = np.where(rng.uniform(size=n) < 0.7, 5, 0)
    nokta = pd.DataFrame({"cell": rng.choice(hucre.cell[hucre.hedef_grup_kayit > 0], 500)})
    return hucre, hx, nokta


def test_tss_esik_ve_deger():
    y = np.array([0, 0, 1, 1])
    s = np.array([0.1, 0.2, 0.8, 0.9])
    e = md.tss_esigi(y, s)
    assert 0.2 < e <= 0.8
    assert md.tss(y, s, e) == 1.0
    assert md.tss(y, s, 0.0) == 0.0  # hepsi "var": duyarlılık 1, özgüllük 0


def test_maxent_esdegeri_ayiriyor():
    rng = np.random.default_rng(0)
    Xb = rng.normal(0, 1, (400, 3))
    Xp = rng.normal(0, 1, (60, 3)) + np.array([1.5, 0, 0])
    m = md.MaxentEsdegeri().fit(Xp, Xb, np.full(len(Xb), md.ARKA_PLAN_AGIRLIK))
    assert m.skor(np.array([[2, 0, 0]]))[0] > m.skor(np.array([[-2, 0, 0]]))[0]
    assert md.ozellikler(np.zeros((2, 3)), m.knots).shape == (2, 3 + 3 + 3 * len(md.MENTESE_YUZDELIK))


def test_tablolar_ve_marmara():
    hucre, hx, nokta = _veri()
    hucre.loc[0, ["lat", "lon"]] = [40.6, 28.0]  # Marmara
    hx.loc[0, ["lat", "lon"]] = [40.6, 28.0]
    t, ana, bg = md.tablolar(hucre, hx, nokta)
    assert len(t) == len(hucre)
    assert ((ana["var"] == 1) | (ana.hedef_grup_kayit > 0)).all()
    assert set(bg.cell) <= set(ana.cell)
    t2, ana2, bg2 = md.tablolar(hucre, hx, nokta, marmarasiz=True)
    assert 0 not in set(t2.cell) and 0 not in set(ana2.cell) and 0 not in set(bg2.cell)


def test_tek_kayitli_hucre_var_sayilir():
    # #43: "var" = en az bir aslan balığı kaydı; "> 1" bozması eski testlerden geçiyordu
    hucre, hx, nokta = _veri()
    hucre["aslan_baligi_kayit"] = 0
    hucre.loc[[0, 1], "aslan_baligi_kayit"] = [1, 2]
    t, _, _ = md.tablolar(hucre, hx, nokta)
    v = t.set_index("cell")["var"]
    assert v[0] == 1 and v[1] == 1 and v.drop([0, 1]).eq(0).all()


def test_degerlendirme_tekrarlanabilir_ve_ayni_bolumler():
    hucre, hx, nokta = _veri()
    t, ana, bg = md.tablolar(hucre, hx, nokta)
    a = md.degerlendir(t, ana, bg, tekrar=2, n_jobs=1)
    b = md.degerlendir(t, ana, bg, tekrar=2, n_jobs=2)
    pd.testing.assert_frame_equal(a, b)  # paralellik sonucu değiştirmez
    assert set(a.model) == set(md.MODELLER)
    assert {("ana", "ana"), ("eski", "kendi"), ("eski", "ana")} <= set(zip(a.yontem, a.test))
    assert a.auc.between(0, 1).all() and a.tss.between(-1, 1).all()


def test_h5_kurali():
    oz = {"marmarali": {"ana_ana": {m: {"auc": {"ortanca": v}} for m, v in
                                    zip(md.MODELLER, [0.70, 0.76, 0.74])}}}
    r = md.h5(oz)
    assert r["en_iyi_model"] == "rastgele_orman" and r["tuttu"]
    oz["marmarali"]["ana_ana"]["rastgele_orman"]["auc"]["ortanca"] = 0.749
    assert not md.h5(oz)["tuttu"]


def test_degisken_sec_kural():
    rng = np.random.default_rng(0)
    a = rng.normal(size=200)
    t = pd.DataFrame({"kis_min": a, "agustos_ort": rng.normal(size=200), "log_sig_nokta_50m": rng.normal(size=200),
                      "tuzluluk": a + rng.normal(0, 0.05, 200), "log_klorofil": rng.normal(size=200)})
    kalan, r = md.degisken_sec(t)
    assert kalan == ["kis_min", "agustos_ort", "log_sig_nokta_50m", "log_klorofil"]  # tuzluluk kışa çok benzer


def test_eslestirilmis_fark_tekrara_gore():
    ilk = pd.DataFrame({"tekrar": [0, 1, 2], "auc": [0.70, 0.72, 0.74]})
    iki = pd.DataFrame({"tekrar": [2, 1, 0], "auc": [0.75, 0.72, 0.71]})  # sıra karışık
    f = md.eslestirilmis_fark(iki, ilk)
    assert f["ortanca"] == 0.01 and f["tekrar"] == 3


def _bolumleme(t, seed=0):
    bloklar = np.unique(t.blok)
    return dict(zip(bloklar, np.random.default_rng(seed).permutation(len(bloklar)) % md.N_FOLDS))


def _casus(monkeypatch, ad):
    """md.<ad> (egit / ek_skorlar) ve tss_esigi çağrılarını kaydeder; davranışı değiştirmez."""
    kayit, asil, asil_esik = [], getattr(md, ad), md.tss_esigi

    def sar(*a, **k):
        tr, bg_tr = a[-2:] if ad == "egit" else a[:2]
        kayit.append({"yontem": a[0] if ad == "egit" else "ana", "tr": tr, "bg": bg_tr, "esik_n": []})
        return asil(*a, **k)

    def esik(y, s):
        kayit[-1]["esik_n"].append(len(y))
        return asil_esik(y, s)

    monkeypatch.setattr(md, ad, sar)
    monkeypatch.setattr(md, "tss_esigi", esik)
    return kayit


def _sizinti_yok(kayit, f):
    """Her eğitimde tam bir bölüm eksik (test bölümü); arka plan o bölümden nokta almaz; TSS eşiği eğitimden."""
    assert kayit
    for k in kayit:
        tr_b = {f[b] for b in k["tr"].blok}
        assert len(tr_b) == md.N_FOLDS - 1, "test bölümü eğitimde"
        if k["bg"] is not None:
            assert {f[b] for b in k["bg"].blok} <= tr_b, "test bölümünün arka planı eğitimde"
        assert k["esik_n"] and all(n == len(k["tr"]) for n in k["esik_n"]), "TSS eşiği eğitim dışından"


def test_ilk_deneme_test_bolumu_egitime_sizmaz(monkeypatch):
    hucre, hx, nokta = _veri()
    t, ana, bg = md.tablolar(hucre, hx, nokta)
    f = _bolumleme(t)
    kayit = _casus(monkeypatch, "egit")
    md.bir_tekrar(t, ana, bg, f)
    assert {k["yontem"] for k in kayit} == {"ana", "eski"}
    _sizinti_yok(kayit, f)


def test_ek_kosular_test_bolumu_egitime_sizmaz(monkeypatch):
    hucre, hx, nokta = _veri()
    t, ana, bg = md.tablolar(hucre, hx, nokta)
    f = _bolumleme(t)
    kayit = _casus(monkeypatch, "ek_skorlar")
    md.ek_tekrar(ana, bg, f, md.DEGISKENLER, list(md.EK_KOSULAR))
    _sizinti_yok(kayit, f)
