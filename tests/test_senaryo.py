"""scripts/senaryo.py: ısınma senaryolarının yardımcıları (#20). Yalnız depodaki kara maskesini okur."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_spec = importlib.util.spec_from_file_location(
    "senaryo", Path(__file__).resolve().parents[1] / "scripts" / "senaryo.py")
sn = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sn)
MASKE = Path(__file__).resolve().parents[1] / "data" / "kara_maskesi.npz"


def _sst():
    rows = []
    for yil in (2015, 2016, 2025):
        for ay in range(1, 13):
            rows.append({"yil": yil, "ay": ay, "lat": 36.025, "lon": 30.025, "sst": 15.0 + ay * 0.5})
    s = pd.DataFrame(rows)
    s.loc[(s.yil == 2025) & (s.ay == 3), "sst"] = np.nan  # eksik ay: kış minimumu boş kalmalı
    return s


def test_isinma_yalniz_donemde_ve_turetilenler_yeniden_hesaplaniyor():
    s = _sst()
    deg = s[["yil", "lat", "lon"]].drop_duplicates().assign(sig_nokta_50m=3)
    b = sn.isinmis_degiskenler(s, deg, 0.0).set_index("yil")
    w = sn.isinmis_degiskenler(s, deg, 1.0).set_index("yil")
    assert w.loc[2015, "kis_min"] == b.loc[2015, "kis_min"]           # dönem dışı ısınmaz
    assert w.loc[2016, "kis_min"] == pytest.approx(b.loc[2016, "kis_min"] + 1.0)
    assert w.loc[2016, "agustos_ort"] == pytest.approx(b.loc[2016, "agustos_ort"] + 1.0)
    assert np.isnan(w.loc[2025, "kis_min"])                           # eksik ay kuralı korunur
    assert (w.sig_nokta_50m == 3).all()                                # sığ alan sabit


def test_isinma_kis_minimumunu_degistirebilir_ay_sirasi_ayni():
    """Kış minimumu Şubat–Mart'ın küçüğü; düz kaymada hangi ayın küçük olduğu değişmez."""
    s = _sst()
    s.loc[s.ay == 2, "sst"] = 16.0
    s.loc[s.ay == 3, "sst"] = 15.5
    w = sn.isit(s, 0.5)
    assert (w[(w.yil == 2016) & w.ay.isin([2, 3])].sst.values == [16.5, 16.0]).all()


@pytest.mark.skipif(not MASKE.exists(), reason="kara maskesi yok")
def test_turkiye_kara_bilinen_yerler():
    m = np.load(MASKE)
    tr, say = sn.turkiye_kara(m)
    lats, lons, grid = m["lats"], m["lons"], m["grid"] == 1

    def tr_mi(lat, lon):  # en yakın kara pikseli
        ii, jj = np.where(grid)
        k = np.argmin((lats[ii] - lat) ** 2 + (lons[jj] - lon) ** 2)
        return bool(tr[ii[k], jj[k]])

    for yer in [(38.42, 27.14), (36.88, 30.70), (36.55, 36.1), (40.40, 29.0), (40.16, 25.84), (37.0, 27.43)]:
        assert tr_mi(*yer), yer                                         # İzmir, Antalya, Hatay, Marmara, Gökçeada, Bodrum
    for yer in [(39.2, 26.2), (36.2, 28.0), (38.3, 26.0), (37.7, 26.85), (35.1, 33.4), (35.5, 35.9),
                (40.85, 25.5), (37.9, 23.7), (35.2, 25.0)]:
        assert not tr_mi(*yer), yer                                     # Midilli, Rodos, Sakız, Sisam, Kıbrıs, Suriye,
        # Yunan Trakyası, Atina, Girit
    assert set(say) == {"anakara", *sn.TURK_PARCALARI}


def test_kiyi_kenarlari_tek_piksel():
    lats, lons = np.array([36.0, 36.05, 36.1]), np.array([30.0, 30.05, 30.1])
    kara = np.zeros((3, 3), bool)
    kara[1, 1] = True
    k = sn.kiyi_kenarlari(lats, lons, kara, kara.copy())
    assert len(k) == 4
    beklenen = 2 * 0.05 * 111 + 2 * 0.05 * 111 * np.cos(np.radians([36.025, 36.075])).mean()
    assert k.km.sum() == pytest.approx(beklenen, rel=1e-3)
    # Türkiye'nin olmayan kara pikseli kıyı sayılmaz
    assert len(sn.kiyi_kenarlari(lats, lons, kara, np.zeros_like(kara))) == 0
    # kara–kara kenarı kıyı değil; ızgaranın kenarındaki (dış) kenar da sayılmaz
    kara[1, 2] = True
    assert len(sn.kiyi_kenarlari(lats, lons, kara, kara.copy())) == 5


def test_kabalastir_cogunluk():
    kara = np.array([[1, 1, 0, 0], [0, 0, 0, 1]], bool)
    tr = np.array([[1, 0, 0, 0], [0, 0, 0, 1]], bool)
    la, lo, k2, t2 = sn.kabalastir([0.0, 0.05], [0.0, 0.05, 0.1, 0.15], kara, tr)
    assert k2.tolist() == [[True, False]] and t2.tolist() == [[True, False]]
    assert la.tolist() == pytest.approx([0.025]) and lo.tolist() == pytest.approx([0.025, 0.125])


def test_hucre_kiyi_km_en_yakin_hucreye():
    h = pd.DataFrame({"cell": [10, 11], "lat": [36.0, 37.0], "lon": [30.0, 30.0]})
    kenar = pd.DataFrame({"lat": [36.1, 36.9, 38.0], "lon": [30.0, 30.0, 30.0], "km": [5.0, 3.0, 2.0]})
    km, uzak = sn.hucre_kiyi_km(h, kenar)
    assert km.tolist() == [5.0, 3.0] and uzak == 2.0


class _Bekci:
    """Sahte model: eğitimde gördüğü blokları ezberler; tahmin = hücrenin bloğu eğitimde var mı."""

    def fit(self, X, y):
        self.gorulen = set(X[:, 0])
        return self

    def predict_proba(self, X):
        p = np.array([float(b in self.gorulen) for b in X[:, 0]])
        return np.c_[1 - p, p]


def test_bolum_tahmini_hucre_kendi_blogunu_gormemis_modelden():
    rng = np.random.default_rng(0)
    bloklar = np.arange(10)
    t_blok = np.repeat(bloklar, 3)
    tr_blok = np.repeat(bloklar, 2)
    tr_y = np.tile([0, 1], 10)
    X = {"bugun": t_blok[:, None].astype(float), "isinma_10": t_blok[:, None].astype(float)}
    f = dict(zip(bloklar, rng.permutation(10) % 5))
    out, esik = sn.bolum_tahmini(X, t_blok, tr_blok[:, None].astype(float), tr_y, tr_blok, f, _Bekci)
    assert np.isfinite(out["bugun"]).all() and (out["bugun"] == 0).all() and (out["isinma_10"] == 0).all()
    assert not np.isnan(esik).any()  # her bölüm eğitildi (sahte modelde eşik sonsuz olabilir)


def test_bolum_tahmini_esik_egitimden_ve_iki_sinif_yoksa_atlar():
    t_blok = np.array([0, 1])
    tr_blok = np.array([0, 0, 1, 1])
    f = {0: 0, 1: 1}
    tr_y = np.array([1, 1, 0, 1])   # bölüm 1 dışarıdayken eğitimde yalnız "var" kalır
    X = {"bugun": np.zeros((2, 1))}
    out, esik = sn.bolum_tahmini(X, t_blok, np.zeros((4, 1)), tr_y, tr_blok, f, sn.md._lojistik)
    assert np.isfinite(out["bugun"][0]) and np.isnan(out["bugun"][1]) and np.isnan(esik[1])


def test_bootstrap_tekrar_eden_blok_iki_kez():
    ana_blok = np.array([5, 5, 7, 9])
    idx = sn.bootstrap_satirlari(ana_blok, np.array([5, 5, 9]))
    assert idx.tolist() == [0, 1, 0, 1, 3]


def test_bootstrap_ve_bolumleme_tohumla_ayni():
    a = sn.bootstrap_cekimleri(np.arange(6), np.arange(8), tekrar=3)
    b = sn.bootstrap_cekimleri(np.arange(6), np.arange(8), tekrar=3)
    assert all((x[0] == y[0]).all() and x[1] == y[1] for x, y in zip(a, b))
    # nokta tahmininin bölümlemeleri model.py / yokluk.py'deki diziyle aynı
    rng = np.random.default_rng(0)
    bek = [dict(zip(np.arange(8), rng.permutation(8) % 5)) for _ in range(3)]
    assert sn.bolumlemeler(np.arange(8), tekrar=3) == bek


def test_uygun_payi_eksik_tahmin_sayilmaz():
    P = np.array([[0.6, np.nan], [0.4, 0.9], [0.7, 0.9]])
    E = np.array([[0.5, 0.5], [0.5, 0.5], [0.5, 0.5]])
    assert sn.uygun_payi(P, E).tolist() == pytest.approx([2 / 3, 1.0])


def test_uygun_payi_esige_esit_tahmin_uygun_sayilir():
    # #43: kural "eşiğe eşit ya da üstünde" (veri sözlüğü); ">" bozması eski testlerden geçiyordu
    P = np.array([[0.5], [0.5], [0.4]])
    E = np.array([[0.5], [0.5], [0.5]])
    assert sn.uygun_payi(P, E).tolist() == pytest.approx([2 / 3])


def test_senaryo_olculeri_yeni_ve_kayip():
    u = {"bugun": np.array([1, 1, 0, 0], bool), "isinma_05": np.array([1, 0, 1, 0], bool),
         "isinma_10": np.array([1, 1, 1, 1], bool)}
    km, km2 = np.array([1.0, 2.0, 4.0, 8.0]), np.array([10.0, 20.0, 40.0, 80.0])
    o = sn.senaryo_olculeri(u, km, km2, {"hepsi": np.ones(4, bool), "ilk_uc": np.array([1, 1, 1, 0], bool)})
    assert o["hepsi"]["bugun"]["km"] == 3.0
    assert o["hepsi"]["yeni_isinma_05"]["km"] == 4.0 and o["hepsi"]["kayip_isinma_05"]["km"] == 2.0
    assert o["hepsi"]["yeni_isinma_10"] == {"km": 12.0, "km2": 120.0, "hucre": 2}
    assert o["ilk_uc"]["yeni_isinma_10"]["km"] == 4.0
