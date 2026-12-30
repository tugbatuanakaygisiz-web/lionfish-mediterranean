"""scripts/olcutler.py birim testleri (#15). Gerçek veri okunmaz; tablolar elle ya da tohumla kurulur."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("olcutler", ROOT / "scripts" / "olcutler.py")
olc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(olc)


def _lojistik(x, b0, b1):
    return 1 / (1 + np.exp(-(b0 + b1 * x)))


def sentetik(n_hucre=200, yillar=range(2013, 2026), seed=0, gercek="kis_min"):
    """Hücre × yıl tablosu: 'gercek' ölçüt ulaşmayı belirler (eşik 15 °C), diğerleri gürültü."""
    rng = np.random.default_rng(seed)
    rows = []
    for c in range(n_hucre):
        lat, lon = 30 + rng.uniform(0, 10), 22 + rng.uniform(0, 14)
        temel = rng.uniform(12, 18)
        for y in yillar:
            rows.append({"cell": c, "lat": lat, "lon": lon, "yil": y, "_t": temel + rng.normal(0, 0.3)})
    t = pd.DataFrame(rows)
    for m in olc.OLCUTLER:
        t[m] = rng.uniform(10, 20, len(t))
    t[gercek] = t["_t"]
    t["ulasti"] = (rng.uniform(size=len(t)) < _lojistik(t["_t"] - 15, 0, 3)).astype(int)
    t["blok"] = olc.analiz.spatial_blocks(t)
    return t.drop(columns="_t")


def test_cezasiz_model_bilinen_katsayilari_bulur():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, 20000)
    y = (rng.uniform(size=x.size) < _lojistik(x, -0.5, 1.5)).astype(int)
    f = olc.fit_logit(np.c_[np.ones_like(x), x], y)
    assert f["yakinsadi"] and not f["uc_olasilik"]
    assert f["b"] == pytest.approx([-0.5, 1.5], abs=0.06)


def test_cezasiz_model_sklearn_cezasiz_ile_ayni_logl():
    from sklearn.linear_model import LogisticRegression
    rng = np.random.default_rng(0)
    x = rng.normal(0, 1, 500)
    y = (rng.uniform(size=x.size) < _lojistik(x, 0.3, 0.8)).astype(int)
    f = olc.fit_logit(np.c_[np.ones_like(x), x], y)
    sk = LogisticRegression(C=np.inf, tol=1e-10, max_iter=1000).fit(x[:, None], y)
    assert f["b"] == pytest.approx([sk.intercept_[0], sk.coef_[0, 0]], abs=1e-4)


def test_aic_tanimi():
    assert olc.aic(-100.0, 2) == 204.0


def test_bilinen_esik_bulunur():
    rng = np.random.default_rng(0)
    x = rng.uniform(10, 20, 20000)
    y = (rng.uniform(size=x.size) < _lojistik(x - 15, 0, 2)).astype(int)
    m = olc.olcut_modeli(x, y)
    assert m["gecerli"]
    assert m["esik"] == pytest.approx(15, abs=0.1)


def test_esik_tanimsiz_egim_negatif_ya_da_aralik_disi():
    assert olc.esik(0.0, -1.0, 15, 10, 20) is None
    assert olc.esik(-30.0, 1.0, 15, 10, 20) is None   # 45 °C, aralık dışı
    assert olc.esik(-2.0, 1.0, 15, 10, 20) == pytest.approx(17.0)


def test_tam_ayrisma_uc_olasilik_olarak_isaretlenir():
    x = np.r_[np.linspace(10, 14, 50), np.linspace(16, 20, 50)]
    y = (x > 15).astype(int)
    m = olc.olcut_modeli(x, y)
    assert m["uc_olasilik"] and not m["gecerli"]


def test_bilinen_en_iyi_olcut_secilir():
    t = sentetik(gercek="agustos_ort")
    _, nokta = olc.nokta_analizi(t)
    assert nokta["karar"] == "en_iyi"
    assert nokta["en_iyi"] == "agustos_ort"
    assert nokta["modeller"]["agustos_ort"]["esik"] == pytest.approx(15, abs=0.3)


def test_karar_kurali_delta_2():
    assert olc.karar({"a": 100.0, "b": 101.9})[2] == "ayirt_edilemedi"
    assert olc.karar({"a": 100.0, "b": 102.0})[2] == "en_iyi"
    # geçersiz model yarışmaz
    b, _, _, sira = olc.karar({"a": 90.0, "b": 100.0, "c": 105.0}, {"a": False, "b": True, "c": True})
    assert b == "b" and sira == ["b", "c"]


def _degiskenler_ve_sea():
    sea = pd.DataFrame({"lat": [35.0, 36.0, 37.0], "lon": [30.0, 30.0, 30.0], "cell": [0, 1, 2]})
    rows = []
    for c, (la, lo) in enumerate(zip(sea.lat, sea.lon)):
        for y in range(2011, 2027):
            r = {"yil": y, "lat": la, "lon": lo}
            for m in olc.OLCUTLER:
                r[m] = 15.0 + c
            rows.append(r)
    d = pd.DataFrame(rows)
    d.loc[d.yil == 2026, ["yillik_ort"] + olc.AY_OLCUTLERI] = np.nan
    return d, sea


def test_ulasti_birikimli_ve_yil_araligi():
    d, sea = _degiskenler_ve_sea()
    ilk = pd.Series({0: 2015, 2: 2010})  # hücre 1'de kayıt yok
    t = olc.hucre_yil_tablosu(d, sea, {0, 1, 2}, ilk)
    assert t.yil.min() == 2013 and t.yil.max() == 2025       # 2026 dışarıda
    h0 = t[t.cell == 0].set_index("yil").ulasti
    assert h0[2014] == 0 and h0[2015] == 1 and h0[2025] == 1
    assert t[t.cell == 1].ulasti.sum() == 0
    assert t[t.cell == 2].ulasti.min() == 1


def test_ayni_satir_kurali_bir_olcut_bossa_satir_hepsinden_cikar():
    d, sea = _degiskenler_ve_sea()
    d.loc[(d.yil == 2020) & (d.lat == 35.0), "ay_ustu_16c"] = np.nan
    t = olc.hucre_yil_tablosu(d, sea, {0, 1, 2}, pd.Series({0: 2015}))
    assert len(t) == 3 * 13 - 1
    assert not ((t.yil == 2020) & (t.cell == 0)).any()
    assert t[olc.OLCUTLER].notna().all().all()


def test_2026_yil_araligi_genisletilse_de_ayni_satir_kuraliyla_dusar():
    d, sea = _degiskenler_ve_sea()
    t = olc.hucre_yil_tablosu(d, sea, {0, 1, 2}, pd.Series(dtype=float), yillar=(2011, 2026))
    assert t.yil.max() == 2025


def test_bootstrap_tohum_0_tekrarlanabilir():
    t = sentetik(n_hucre=60)
    a = olc.bootstrap(t, "blok", n_boot=5)
    b = olc.bootstrap(t, "blok", n_boot=5)
    assert [r["kis_min"]["aic"] for r in a] == [r["kis_min"]["aic"] for r in b]
    c = olc.bootstrap(t, "blok", n_boot=5, seed=1)
    assert [r["kis_min"]["aic"] for r in a] != [r["kis_min"]["aic"] for r in c]


def test_bootstrap_ozeti_bilinen_olcutu_cogunlukla_secer():
    t = sentetik(n_hucre=150)
    oz = olc.bootstrap_ozeti(olc.bootstrap(t, "cell", n_boot=30), "kis_min")
    assert oz["en_iyi_olcut_orani"]["kis_min"] > 0.9
    lo, hi = oz["esik"]["kis_min"]["aralik_95"]
    assert lo < 15 < hi


def test_marmarasiz_kutuyu_cikarir():
    sea = pd.DataFrame({"lat": [40.5, 40.5, 39.0], "lon": [28.0, 25.0, 28.0], "cell": [0, 1, 2]})
    assert olc.marmarasiz(sea, {0, 1, 2}) == {1, 2}


def _blok(aralik, tanimsiz=0.0):
    return {"esik": {m: {"aralik_95": aralik, "tanimsiz_orani": tanimsiz} for m in olc.OLCUTLER}}


def test_h4_ve_h1_degerlendirmesi():
    nokta = {"en_iyi": None, "modeller": {m: {"esik": 15.2} for m in olc.OLCUTLER}}
    r = olc.h4_ve_h1(nokta, _blok([15.0, 15.4]))
    assert r["secilen_olcut"] == "kis_min"
    assert r["h4_esik_hedefi"] == "tuttu" and r["h1_izoterm_15_15_5"] == "uyumlu"
    r = olc.h4_ve_h1(nokta, _blok([14.0, 15.2]))
    assert r["h4_esik_hedefi"] == "tutmadı" and r["h1_izoterm_15_15_5"] == "dışlanamadı"
    r = olc.h4_ve_h1(nokta, _blok([13.0, 13.5]))
    assert r["h1_izoterm_15_15_5"] == "tutmadı"
    r = olc.h4_ve_h1(nokta, _blok([15.0, 15.4], tanimsiz=0.2))
    assert r["h4_esik_hedefi"].startswith("tutmadı")
    nokta["en_iyi"] = "ay_ustu_15c"
    assert olc.h4_ve_h1(nokta, _blok([5.0, 5.2]))["h4_esik_hedefi"] == "tutmadı (ölçüt °C değil)"


# --- Sonradan eklenen denetimler ---
def test_levant_uzakligi_buyuk_daire():
    assert olc.levant_uzakligi(34.9, 35.5) == pytest.approx(111.19, abs=0.05)   # 1° enlem
    assert olc.levant_uzakligi(*olc.LEVANT) == pytest.approx(0.0)
    # 36°K'de 1° boylam ≈ 111,19 × cos(36°) ≈ 90 km
    assert olc.levant_uzakligi(36.0, 36.5, nokta=(36.0, 35.5)) == pytest.approx(89.95, abs=0.1)


def test_bant_durumu():
    assert olc.bant_durumu([14.0, 14.9]) == "bandın altında"
    assert olc.bant_durumu([15.6, 16.0]) == "bandın üstünde"
    assert olc.bant_durumu([14.8, 15.7]) == "bandı içeriyor"
    assert olc.bant_durumu([15.2, 15.9]) == "bantla örtüşüyor"
    assert olc.bant_durumu(None) == "tanımsız"


def test_ek_degiskenli_model_k_3_ve_esik_vermez():
    rng = np.random.default_rng(0)
    x, z = rng.normal(size=3000), rng.normal(size=3000)
    y = (rng.uniform(size=3000) < _lojistik(x + 2 * z, 0, 1)).astype(int)
    tek = olc.olcut_modeli(x, y)
    ekli = olc.olcut_modeli(x, y, [z * 1000 + 5])   # ölçek AIC'yi değiştirmemeli
    assert "esik" not in ekli and "esik" in tek
    assert ekli["aic"] < tek["aic"] - 2
    assert olc.olcut_modeli(x, y, [z])["aic"] == pytest.approx(ekli["aic"], abs=1e-6)


def test_yil_yil_esik_bilinen_esigi_bulur():
    t = sentetik(n_hucre=300, yillar=[2020, 2021])
    r = olc.yil_yil_esik(t, n_boot=50)
    for y in (2020, 2021):
        assert r[y]["esik"] == pytest.approx(15, abs=0.4)
        lo, hi = r[y]["blok_aralik_95"]
        assert lo <= r[y]["esik"] <= hi and hi - lo < 1.5
        assert r[y]["satir"] == 300 and r[y]["gecersiz_tekrar_orani"] < 0.05


def test_uzaklik_karistiricisi_ayirt_edilir():
    """Ulaşma yalnız uzaklıkla belirleniyor, ölçüt uzaklıkla ilişkili: uzaklık eklenince ölçütün
    eğimi sıfıra yaklaşmalı."""
    rng = np.random.default_rng(0)
    n = 4000
    uz = rng.uniform(0, 1500, n)
    x = 18 - uz / 300 + rng.normal(0, 0.5, n)
    y = (rng.uniform(size=n) < _lojistik(uz, 3, -0.004)).astype(int)
    tek = olc.olcut_modeli(x, y)
    ekli = olc.olcut_modeli(x, y, [uz])
    assert tek["b1"] > 0.5
    assert abs(ekli["b1"]) < 0.2


# --- 2. aşama: H-4 özeti sonuclar.json'a girdi iziyle taşınır (04'ün attach_h4'ü) ---
def kucuk_girdi():
    d, sea = _degiskenler_ve_sea()
    rec = pd.DataFrame({"cell": [0, 0, 2], "yil": [2015, 2016, 2014],
                        "tarih_hassasiyeti": ["gun", "ay", "yil"]})
    kiyi = {"ana": {0, 1, 2}, "yalniz_25km": {0, 1, 2}, "ilk_tanim_yuzde5": {0, 2}, "marmarasiz": {0, 1, 2}}
    return rec, d, sea, kiyi


def sahte_olcut(iz):
    """olcut_karsilastirma.json'un h4_keys'in okuduğu kısmı."""
    esik = {m: {"aralik_95": [16.6, 17.8], "tanimsiz_orani": 0.0} for m in olc.OLCUTLER}
    ana = {"kiyi_hucre_sayisi": 3, "satir": 39, "yil_araligi": [2013, 2025], "karar": "en_iyi",
           "siralama": list(olc.OLCUTLER), "ilk_iki_delta_aic": 46.2,
           "modeller": {m: {"delta_aic": float(i)} for i, m in enumerate(olc.OLCUTLER)},
           "h1_kis_vs_yillik": {"delta_aic": 284.7, "sonuc": "desteklendi"},
           "bootstrap_blok_2_derece": {"en_iyi_olcut_orani": {m: 0.1 for m in olc.OLCUTLER},
                                       "kis_minus_yillik": {"ge2_orani": 0.989}, "esik": esik},
           "bootstrap_hucre": {"esik": esik},
           "hedefler": {"secilen_olcut": "kis_min", "secim_nedeni": "x", "kis_min_esik": 17.08,
                        "kis_min_blok_aralik_95": [16.66, 17.81], "h4_esik_hedefi": "tutmadı",
                        "h1_izoterm_15_15_5": "tutmadı"}}
    uz = {"karar": "en_iyi", "en_iyi": "kis_min", "kis_minus_yillik": 285.4}
    return {"yontem": "docs/analiz-olcutler.md", "olcutler": olc.OLCUTLER, "bootstrap_tekrar": 1000,
            "tohum": 0, "girdi_izi": iz, "tanima_duyarli": False, "tanimlar": {"ana": ana},
            "sonradan_eklenen_denetimler": {
                "not": "sonradan eklendi",
                "yil_yil_kis_min_esigi": {"2025": {"esik": 15.77, "blok_aralik_95": [14.86, 16.69],
                                                   "bant_15_15_5": "bandı içeriyor"}},
                "levant_uzakligi": {"uzaklik": uz, "uzaklik_yil": uz}}}


def test_girdi_izi_olcutleri_kiyiyi_kayitlari_ve_sabitleri_kapsar(monkeypatch):
    import os
    rec, d, sea, kiyi = kucuk_girdi()
    iz = olc.girdi_izi(rec, d, sea, kiyi)
    monkeypatch.setattr(os, "linesep", "\r\n" if os.linesep == "\n" else "\n")
    assert olc.girdi_izi(rec, d, sea, kiyi) == iz                      # işletim sisteminden bağımsız
    d2 = d.copy(); d2.loc[5, "ay_ustu_16c"] += 1
    assert olc.girdi_izi(rec, d2, sea, kiyi) != iz                     # ölçüt değişti
    assert olc.girdi_izi(rec, d, sea, {**kiyi, "ana": {0, 1}}) != iz   # kıyı kümesi değişti
    assert olc.girdi_izi(rec, d, sea, {**kiyi, "marmarasiz": {0}}) != iz
    assert olc.girdi_izi(rec.iloc[1:], d, sea, kiyi) != iz              # kayıt değişti
    r2 = rec.copy(); r2.loc[2, "tarih_hassasiyeti"] = "gun"
    assert olc.girdi_izi(r2, d, sea, kiyi) != iz                       # hassasiyet duyarlılığı girdisi
    assert olc.girdi_izi(rec, d, sea, kiyi, n_boot=10) != iz            # sabit değişti
    d3 = d.copy(); d3.loc[d3.yil == 1985, "kis_min"] = 0.0
    assert olc.girdi_izi(rec, d3, sea, kiyi) == iz                     # kapsam dışı yıl etkilemez


def test_attach_h4_guncel_bayat_eksik(tmp_path):
    import json
    rec, d, sea, kiyi = kucuk_girdi()
    an = olc.analiz
    (tmp_path / an.H4_FILE).write_text(json.dumps(sahte_olcut(olc.girdi_izi(rec, d, sea, kiyi))),
                                       encoding="utf-8")
    res = {}
    assert an.attach_h4(res, rec, d, sea, kiyi, tmp_path)
    h4 = res[an.H4_KEY]
    assert h4["durum"] == "güncel" and h4["secilen_olcut"] == "kis_min"
    assert h4["esik_kis_min_C"] == 17.08 and h4["esik_blok_aralik95"] == [16.66, 17.81]
    assert h4["h4_esik_hedefi"] == "tutmadı" and h4["h4_olcut_sayisi_hedefi"] == "tuttu"
    assert h4["h1_kis_yillik_ortalamadan_iyi"] == "desteklendi"
    assert "dayanma sınırı değil" in h4["esik_notu"]
    assert res[an.H4_SONRADAN_KEY]["yillar"]["2025"]["esik_C"] == 15.77
    assert "sonradan" in res[an.H4_SONRADAN_KEY]["not"]

    res = {}
    assert not an.attach_h4(res, rec, d, sea, {**kiyi, "ana": {0}}, tmp_path)   # kıyı değişti
    assert res[an.H4_KEY]["durum"] == "bayat" and "secilen_olcut" not in res[an.H4_KEY]
    assert res[an.H4_SONRADAN_KEY] is None
    res = {}
    assert not an.attach_h4(res, rec, d, sea, kiyi, tmp_path / "yok")
    assert res[an.H4_KEY]["durum"] == "eksik"


def test_olcutler_sonuclar_jsonu_ister_ve_ona_yazar(tmp_path):
    import json
    rec, d, sea, kiyi = kucuk_girdi()
    with pytest.raises(FileNotFoundError):
        olc.write_into_results(rec, d, sea, kiyi, tmp_path)
    (tmp_path / "sonuclar.json").write_text(json.dumps({"analiz_kayit_sayisi": 1}), encoding="utf-8")
    (tmp_path / olc.analiz.H4_FILE).write_text(json.dumps(sahte_olcut(olc.girdi_izi(rec, d, sea, kiyi))),
                                               encoding="utf-8")
    olc.write_into_results(rec, d, sea, kiyi, tmp_path)
    out = json.loads((tmp_path / "sonuclar.json").read_text(encoding="utf-8"))
    assert out["analiz_kayit_sayisi"] == 1 and out[olc.analiz.H4_KEY]["durum"] == "güncel"


def test_kayitli_dosyalar_ayni_girdi_izini_tasir():
    """Depodaki olcut_karsilastirma.json, depodaki girdilerle hesaplanan izle eşleşir (CI'da da)."""
    import json
    an = olc.analiz
    path = an.DATA / an.H4_FILE
    if not path.exists() or not (an.DATA / "sicaklik_degiskenleri.csv").exists():
        pytest.skip("veri yok")
    rec_all, d, mask = an.load_inputs()
    _, sea = an.cell_climate(d)
    rec = an.filter_records(an.assign_cells(rec_all, sea))
    iz = olc.girdi_izi(rec, d, sea, olc.kiyi_kumeleri(sea, mask))
    assert json.loads(path.read_text(encoding="utf-8"))["girdi_izi"] == iz
    sonuc = json.loads((an.DATA / "sonuclar.json").read_text(encoding="utf-8"))
    assert sonuc[an.H4_KEY]["durum"] == "güncel" and sonuc[an.H4_KEY]["girdi_izi"] == iz


def test_uc_olasilik_isareti_ortusen_siniflarda_da_tetiklenebilir():
    """Sınıflar örtüşüyor (ayrışma yok), ama çok soğuk birkaç hücre dik eğimde p < 1e-8 alıyor:
    işaret 'uç olasılık'tır, ayrışma kanıtı değildir (2013/2015 yıl yıl modellerindeki durum)."""
    rng = np.random.default_rng(0)
    x = np.r_[rng.uniform(16, 18, 300), np.full(5, 7.0)]
    y = np.r_[(rng.uniform(size=300) < _lojistik(x[:300] - 17, 0, 4)).astype(int), np.zeros(5, int)]
    assert x[y == 0].max() > x[y == 1].min()          # örtüşme
    m = olc.olcut_modeli(x, y)
    assert m["yakinsadi"] and m["uc_olasilik"] and not m["gecerli"]
