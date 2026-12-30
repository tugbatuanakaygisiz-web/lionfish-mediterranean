"""scripts/04_analiz.py analiz adımlarının birim testleri (K3, #58).

Testler internete çıkmaz ve gerçek veriyi okumaz: hücreler, kayıtlar ve kara maskesi elle kurulur.
Senaryo tablosu: tests/test-cases.md (A-01 … A-05).
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("analiz", ROOT / "scripts" / "04_analiz.py")
analiz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analiz)


def merdiven():
    """10 hücre, Ege şeridinde (25°D) 30°K'den 39°K'ye 1° arayla. i. hücre ilk kez 2010+i'de,
    ikinci kez 2011+i'de görülür; yani her yıl cephe tam 1° (111 km) kuzeye kayar."""
    sea = pd.DataFrame({"lat": 30.0 + np.arange(10), "lon": 25.0, "cell": np.arange(10)})
    rows = [{"cell": i, "yil": y, "tarih_hassasiyeti": "gun"}
            for i in range(10) for y in (2010 + i, 2011 + i)]
    return sea, pd.DataFrame(rows)


# --- A-01: cephe ve hız ---
def test_cephe_olcumleri_elle_kurulmus_tabloda_dogru():
    sea, r = merdiven()
    front = analiz.spread_front(r, sea).set_index("yil")
    # 2014'te işgal: hücre 0–4 (30..34°K) → en kuzey 5'in ortalaması 32
    assert front.loc[2014, "hucre"] == 5
    assert front.loc[2014, "kuzey_oncu"] == pytest.approx(32.0)
    # 2016'da yerleşik (≥2 yılda kayıt): hücre 0–5 → en kuzey 5 = 31..35 → 33
    assert front.loc[2016, "yerlesik_hucre"] == 6
    assert front.loc[2016, "kuzey_yerlesik"] == pytest.approx(33.0)
    # 2014'te yerleşik hücre 4 (<5) → ölçüm boş
    assert np.isnan(front.loc[2014, "kuzey_yerlesik"])
    assert front.loc[2019, "ege_hucre"] == 10


def test_hiz_kurali_ve_egim():
    sea, r = merdiven()
    front = analiz.spread_front(r, sea)
    last_full = analiz.last_full_year(r)
    assert last_full == 2019  # en son kayıt 2020 → 2020 eksik yıl sayılır
    assert analiz.speed_window(front, "hucre", last_full, min_cells=6) == (2015, 2019)
    entry, lr = analiz.speed_entry(front, "kuzey_oncu", (2015, 2019))
    assert entry["km_yil"] == pytest.approx(111.0)
    assert entry["r2"] == pytest.approx(1.0)
    with pytest.raises(ValueError):
        analiz.speed_window(front, "hucre", last_full, min_cells=11)


def test_isaretli_kayitlar_suzulur():
    rec = pd.DataFrame({"elle_inceleme": ["hata", "konum_kaba", np.nan, np.nan],
                        "ilk_kayittan_once": [False, False, True, False]})
    assert list(analiz.filter_records(rec).index) == [1, 3]
    assert list(analiz.filter_records(rec, include_before_first=True).index) == [1, 2, 3]


# --- A-02: kıyı filtresi ---
def test_kiyi_filtresi_dogru_hucreleri_secer():
    lats = np.round(np.arange(34.0, 38.0, 0.05), 3)  # 36,0°K satırı var
    lons = np.round(np.arange(26.025, 32.0, 0.05), 3)
    grid = np.zeros((len(lats), len(lons)), dtype=int)
    grid[:, lons >= 30.0] = 1  # 30°D'nin doğusu kara
    mask = {"lats": lats, "lons": lons, "grid": grid}
    # 36°K'de 1° boylam ≈ 89,8 km; en yakın kara pikseli 30,025°D
    sea = pd.DataFrame({"lat": 36.0, "lon": [29.875, 29.75, 29.625, 29.0], "cell": [0, 1, 2, 3],
                        analiz.SIG_SUTUN: 1.0})
    d = analiz.coast_distance_km(sea, mask)
    assert d[0] == pytest.approx(0.15 * analiz.KM_PER_DEG_LON, rel=1e-6)  # ~13,5 km
    assert analiz.coastal_cells(sea, mask) == {0, 1}  # ~13,5 ve ~24,7 km; 2: ~35,9 km; 3: ~92 km


def test_kiyi_tanimi_sig_nokta_ister():
    # #89: karaya yakın ama toplama alanında 0–50 m noktası olmayan hücre kıyı sayılmaz; 1 nokta yeter
    lats = np.round(np.arange(34.0, 38.0, 0.05), 3)
    lons = np.round(np.arange(26.025, 32.0, 0.05), 3)
    grid = np.zeros((len(lats), len(lons)), dtype=int)
    grid[:, lons >= 30.0] = 1
    mask = {"lats": lats, "lons": lons, "grid": grid}
    sea = pd.DataFrame({"lat": 36.0, "lon": [29.875, 29.875, 29.875, 29.0], "cell": [0, 1, 2, 3],
                        analiz.SIG_SUTUN: [1, 0, np.nan, 5],
                        analiz.ILK_SIG_SUTUN: [0.05, 0.049, 0.0, 1.0]})
    assert analiz.SIG_NOKTA_MIN == 1
    assert analiz.coastal_cells(sea, mask) == {0}          # 1: nokta yok, 2: bilgi yok, 3: uzak
    assert analiz.coastal_cells(sea, mask, sig_min=None) == {0, 1, 2}  # yalnız 25 km
    assert analiz.coastal_cells(sea, mask, sig_col=analiz.ILK_SIG_SUTUN,
                                sig_min=analiz.ILK_SIG_PAY_MIN) == {0}  # ilk tanım, %5 dahil
    with pytest.raises(ValueError, match="05_degiskenler"):
        analiz.coastal_cells(sea.drop(columns=analiz.SIG_SUTUN), mask)


def test_kayit_ve_nokta_ayni_hucre_kuraliyla_baglanir():
    # #89: assign_cells ve kıyı tanımı aynı fonksiyonu (nearest_cell) kullanır; 0,3° sınırı dahil değil
    sea = pd.DataFrame({"lat": [36.0, 36.25], "lon": [30.0, 30.0], "cell": [7, 8]})
    cell, yakin = analiz.nearest_cell(sea, [36.1, 36.2, 36.0], [30.0, 30.0, 30.3])
    assert list(cell[:2]) == [7, 8] and list(yakin) == [True, True, False]
    rec = pd.DataFrame({"lat": [36.1, 36.2, 36.0], "lon": [30.0, 30.0, 30.3]})
    assert list(analiz.assign_cells(rec, sea).cell) == [7, 8]


# --- A-03: sıcaklığı olmayan kayıt ---
def iklim(years=range(2016, 2026), n=20):
    """n hücre tek sırada; kış sıcaklığı hücre numarasıyla artar (13 + 0,25·i)."""
    rows = [{"yil": y, "cell": i, "lat": 30 + 0.25 * i, "lon": 25.0,
             "kis": 13 + 0.25 * i, "yaz": 26.0} for y in years for i in range(n)]
    return pd.DataFrame(rows)


def test_sicakligi_olmayan_kayit_sayilir_ve_raporlanir():
    cy = iklim()
    rec = pd.DataFrame({"cell": [5, 6, 7, 8], "yil": [2020, 2021, 2022, 2026]})
    res, occ, bg, esik = analiz.thermal_niche(rec, cy, coast=set(range(20)))
    assert res["sicakliksiz_kayit"] == 1
    assert res["sicakliksiz_kayit_yillari"] == {"2026": 1}
    assert res["kiyi_kayitli_hucre"] == 3  # 2026 kaydının hücresi nişe girmez
    assert len(bg) == 20


def test_nis_hucre_duzeyinde_ve_kiyi_disi_hucre_girmez():
    cy = iklim()
    # Aynı hücreden 50 kayıt tek hücre sayılır; hücre 19 kıyı dışı
    rec = pd.DataFrame({"cell": [2] * 50 + [10, 19], "yil": [2020] * 52})
    res, occ, bg, _ = analiz.thermal_niche(rec, cy, coast=set(range(19)))
    assert sorted(occ.index) == [2, 10]
    assert len(bg) == 19
    assert res["hucre_kis_sst_medyan"] == pytest.approx((13.5 + 15.5) / 2)


# --- A-04: aynı girdi, aynı sonuç ---
def sentetik(seed=0):
    rng = np.random.default_rng(seed)
    cells = [(30.125 + 0.25 * a, 25.125 + 0.25 * b) for a in range(32) for b in range(24)]
    sea = pd.DataFrame(cells, columns=["lat", "lon"])
    sea["cell"] = sea.index
    years = np.arange(1985, 2027)
    cy = sea.merge(pd.DataFrame({"yil": years}), how="cross")
    cy["kis"] = 20 - 0.6 * (cy.lat - 30) + 0.03 * (cy.yil - 1985) + rng.normal(0, 0.3, len(cy))
    cy["yaz"] = cy.kis + 9
    rows = []
    for y in range(2008, 2027):
        reach = 31 + 0.5 * (y - 2008)
        pool = sea[sea.lat <= reach].cell.values
        for c in rng.choice(pool, size=min(25, len(pool)), replace=False):
            rows.append({"cell": int(c), "yil": int(y), "tarih_hassasiyeti": "gun",
                         "elle_inceleme": np.nan, "ilk_kayittan_once": False})
    rec = pd.DataFrame(rows).merge(sea, on="cell")
    coast = set(sea.cell[sea.lon < 27.5])
    return rec, cy[["yil", "lat", "lon", "kis", "yaz", "cell"]], sea, coast


def test_ayni_girdi_iki_calistirmada_ayni_sonuc():
    rec, cy, sea, coast = sentetik()
    a, _ = analiz.analyze(rec, cy, sea, coast)
    b, _ = analiz.analyze(rec.copy(), cy.copy(), sea.copy(), coast)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert a["kuzey_oncu_hiz"]["km_yil"] > 0
    assert a["sicakliksiz_kayit"] == 0


# --- A-05: ısınma eğilimi ve güven aralığı ---
YILLAR = np.arange(1985, 2027)


def test_bilinen_egim_bulunur_ve_aralik_dogru():
    y = 16 + 0.03 * (YILLAR - 1985) + np.random.default_rng(0).normal(0, 0.3, len(YILLAR))
    tr = analiz.trend_ci(YILLAR, y)
    assert tr.lag == 3
    assert tr.slope == pytest.approx(0.03, abs=0.006)
    assert tr.ci[0] < 0.03 < tr.ci[1]
    assert (tr.ci[0] + tr.ci[1]) / 2 == pytest.approx(tr.slope)
    tam = analiz.trend_ci(YILLAR, 16 + 0.03 * (YILLAR - 1985))  # gürültüsüz: aralık kapanır
    assert tam.slope == pytest.approx(0.03)
    assert tam.ci[1] - tam.ci[0] < 1e-9


def test_gecikmesiz_hesap_elle_formulle_ayni():
    """lag=0: White standart hatası; sum((x-x̄)²e²) / sum((x-x̄)²)² × n/(n-2)."""
    y = np.random.default_rng(1).normal(0, 1, len(YILLAR))
    tr = analiz.trend_ci(YILLAR, y, lag=0)
    dx = YILLAR - YILLAR.mean()
    e = y - (tr.intercept + tr.slope * YILLAR)
    se = np.sqrt(np.sum(dx**2 * e**2) / np.sum(dx**2) ** 2 * len(y) / (len(y) - 2))
    assert tr.ci[1] - tr.slope == pytest.approx(tr.t_crit * se)


def test_bagimli_seride_aralik_duz_regresyondan_genis():
    rng = np.random.default_rng(0)
    e = np.zeros(len(YILLAR))
    for i in range(1, len(e)):
        e[i] = 0.8 * e[i - 1] + rng.normal(0, 0.2)
    tr = analiz.trend_ci(YILLAR, 16 + 0.03 * (YILLAR - 1985) + e)
    assert tr.r1 > 0.4
    assert tr.ci[1] - tr.ci[0] > 1.2 * (tr.ols_ci[1] - tr.ols_ci[0])


def test_eksik_yil_reddedilir_ve_band_ortada_en_dar():
    with pytest.raises(ValueError):
        analiz.trend_ci([2000, 2001, 2003], [1, 2, 3])
    y = 0.02 * YILLAR + np.random.default_rng(2).normal(0, 0.3, len(YILLAR))
    line, low, high = analiz.trend_band(analiz.trend_ci(YILLAR, y), YILLAR)
    assert np.all((low < line) & (line < high))
    assert (high - low)[len(YILLAR) // 2] < (high - low)[0]


def test_isinma_sonuclari_on_yil_basina():
    reg, tk, ty = analiz.warming(sentetik()[1])
    res = analiz.warming_results(reg, tk, ty)
    assert res["isinma_yillari"] == "1985–2026"
    assert res["kis_isinma_C_10yil"] == pytest.approx(0.3, abs=0.05)
    low, high = res["kis_isinma_C_10yil_aralik95"]
    assert low <= res["kis_isinma_C_10yil"] <= high


# --- #89: rastgele blok bölümlemeli AUC ---
def _model_tablosu(n=60, seed=1):
    rng = np.random.default_rng(seed)
    lat = 30 + rng.uniform(0, 10, n)
    lon = 22 + rng.uniform(0, 14, n)
    kis = 13 + 0.4 * (lat - 30) + rng.normal(0, 0.5, n)
    return pd.DataFrame({"cell": range(n), "lat": lat, "lon": lon, "kis": kis,
                         "yaz": 26 + rng.normal(0, 0.5, n), "var": (kis + rng.normal(0, 1, n) > 15).astype(int)})


def test_mekansal_bloklar_iki_derece():
    # #43: blok boyu (2°) modelin, eşik bootstrap'inin ve senaryoların ortak birimi; 1°'ye inen bozma
    # eski testlerden geçiyordu
    cl = pd.DataFrame({"lat": [36.1, 37.9, 35.9, 36.1], "lon": [26.1, 27.9, 26.1, 28.1]})
    g = analiz.spatial_blocks(cl)
    assert g[0] == g[1]            # aynı 2°'lik kare (36–38°K, 26–28°D)
    assert g[2] != g[0] and g[3] != g[0]


def test_rastgele_blok_bolumu_bloklari_bolmez():
    cl = _model_tablosu()
    g = analiz.spatial_blocks(cl)
    fo = analiz.random_block_folds(g, np.random.default_rng(0))
    assert all(len(set(fo[g == b])) == 1 for b in np.unique(g))  # bir blok tek bölümde
    assert set(fo) <= set(range(analiz.N_FOLDS))


def test_rastgele_bolumlu_auc_tohumla_ayni_ve_paralelden_bagimsiz():
    cl = _model_tablosu()
    t = {"lojistik": 8, "rastgele_orman": 3}
    a = analiz.model_auc_random(cl, tekrar=t, n_jobs=1)
    b = analiz.model_auc_random(cl, tekrar=t, n_jobs=2)
    assert a == b
    r = a["auc_lojistik_rastgele_bolum"]
    assert r["tekrar"] == 8 and r["aralik95"][0] <= r["ortanca"] <= r["aralik95"][1]
    assert analiz.RASTGELE_BOLUM_TEKRAR == {"lojistik": 300, "rastgele_orman": 100}


def test_hucre_baglama_siniri_tam_0_3_dahil_degil():
    # #89: (0, 0,3) merkeze tam 0,3° uzakta: "< 0,3" kuralıyla bağlanmaz ("<=" bozması bunu yakalar)
    sea = pd.DataFrame({"lat": [0.0], "lon": [0.0], "cell": [0]})
    _, yakin = analiz.nearest_cell(sea, [0.0, 0.0], [0.3, 0.2999])
    assert list(yakin) == [False, True]
