"""scripts/yayilim.py birim testleri (#13, #14). Gerçek veri okunmaz; yanıtı bilinen yapay veri kurulur."""
import numpy as np
import pandas as pd
import pytest

import yayilim

TRUE_DEG = 0.3  # yapay cephe yılda 0,3° ilerler → 33,3 km/yıl


def yapay_cephe(seed=0, n_sets=8):
    """2000–2020 her yıl 5 yeni hücre; yeni hücreler o yılın cephesinin hemen güneyinde
    (cephe = 30 + 0,3·(yıl−2000)). Her hücre ertesi yıl yeniden görülür (yerleşik ölçüsü için).
    2021 eksik yıl. Kayıtlar n_sets veri setine rastgele dağıtılır."""
    rng = np.random.default_rng(seed)
    cells, rows, cid = [], [], 0
    for y in range(2000, 2021):
        top = 30 + TRUE_DEG * (y - 2000)
        for off in (0.0, 0.05, 0.10, 0.15, 0.20):
            cells.append({"cell": cid, "lat": top - off, "lon": 25.0})
            for yy in (y, y + 1):
                rows.append({"cell": cid, "yil": yy, "veri_seti": f"set{rng.integers(n_sets)}"})
            cid += 1
    return pd.DataFrame(cells), pd.DataFrame(rows)


def test_nokta_tahmini_bilinen_hizi_bulur():
    sea, rec = yapay_cephe()
    _, last_full, windows, point = yayilim.observed(rec, sea)
    assert last_full == 2020
    assert point["kuzey_oncu"] == pytest.approx(TRUE_DEG * 111, rel=1e-6)
    assert point["kuzey_yerlesik"] == pytest.approx(TRUE_DEG * 111, rel=1e-6)


def test_hucre_bootstrap_bilinen_hizi_kapsar():
    sea, rec = yapay_cephe()
    _, last_full, windows, point = yayilim.observed(rec, sea)
    rule, fixed = yayilim.boot_cells(rec, sea, last_full, windows, n_boot=200)
    for n in yayilim.NAMES:
        s = yayilim.summarize(rule[n], point[n])
        assert s["dusen"] == 0
        assert s["aralik95"][0] <= TRUE_DEG * 111 <= s["aralik95"][1]
        assert s["ortanca"] == pytest.approx(TRUE_DEG * 111, rel=0.05)


def test_kopyalar_ayri_hucre_sayilir():
    sea, rec = yapay_cephe()
    r, s = yayilim.cell_resample(rec, sea, np.array([0, 0, 1]))
    assert len(s) == 3 and s.cell.tolist() == [0, 1, 2]
    assert s.lat.iloc[0] == s.lat.iloc[1]
    r, s = yayilim.cell_resample(rec, sea, np.array([0, 0, 1]), unique=True)
    assert len(s) == 2


def test_veri_seti_bootstrap_ve_ormef_birlesir():
    sea, rec = yapay_cephe()
    _, last_full, _, point = yayilim.observed(rec, sea)
    ds, has = yayilim.boot_datasets(rec, sea, last_full, n_boot=100)
    s = yayilim.summarize(ds["kuzey_oncu"], point["kuzey_oncu"])
    assert s["tekrar"] == 100 and s["dusen"] + np.isfinite(ds["kuzey_oncu"]).sum() == 100
    r = pd.DataFrame({"veri_seti": [*yayilim.ORMEF_IDS, "x"]})
    assert yayilim.dataset_units(r).tolist() == ["ORMEF", "ORMEF", "x"]
    assert yayilim.dataset_units(r, merge_ormef=False).nunique() == 3


def test_ayni_tohum_ayni_sonuc():
    sea, rec = yapay_cephe()
    _, last_full, windows, _ = yayilim.observed(rec, sea)
    a, _ = yayilim.boot_cells(rec, sea, last_full, windows, n_boot=20)
    b, _ = yayilim.boot_cells(rec, sea, last_full, windows, n_boot=20)
    for n in yayilim.NAMES:
        np.testing.assert_array_equal(a[n], b[n])


def test_caba_esitleme_buyuk_k_veriyi_degistirmez_kucuk_k_sinirlar():
    # #43, docs/analiz-yayilim.md §1.5
    sea, rec = yapay_cephe()
    _, last_full, _, point = yayilim.observed(rec, sea)
    rng = np.random.default_rng(0)
    assert len(yayilim.yil_basina_en_cok(rec, 1000, rng)) == len(rec)
    kucuk = yayilim.yil_basina_en_cok(rec, 3, rng)
    assert kucuk.groupby("yil").size().max() == 3
    assert set(kucuk.yil) == set(rec.yil)
    a = yayilim.caba_esitleme(rec, sea, last_full, ks=(1000, 3), n_tekrar=5)
    b = yayilim.caba_esitleme(rec, sea, last_full, ks=(1000, 3), n_tekrar=5)
    for n in yayilim.NAMES:
        np.testing.assert_allclose(a[1000][n], point[n])  # K yıllık sayıdan büyük → ana hız
        np.testing.assert_array_equal(a[3][n], b[3][n])   # aynı tohum, aynı sonuç


def test_bilinen_kirilma_yili_bulunur():
    rng = np.random.default_rng(0)
    x = np.arange(2010, 2025, dtype=float)
    y = 30 + 0.4 * np.minimum(x - 2010, 8) + rng.normal(0, 0.05, len(x))  # 2018'de durur
    seg = yayilim.segmented(x, y)
    assert seg["kirilma"] == pytest.approx(2018, abs=0.5)
    assert seg["once_km_yil"] == pytest.approx(0.4 * 111, rel=0.05)
    assert abs(seg["sonra_km_yil"]) < 5
    p, _ = yayilim.davies_p(yayilim.sup_t(x, y, yayilim.davies_grid(x)), len(x) - 3)
    assert p < 0.01


def test_kirilma_araligi_kapsama_orani():
    """Bağımsız hatada profil aralığı gerçek kırılmayı ~%95 kapsar (tek örnekte kaçırabilir)."""
    rng = np.random.default_rng(0)
    x = np.arange(2010, 2025, dtype=float)
    n_sim, hits = 100, 0
    for _ in range(n_sim):
        y = 30 + 0.4 * np.minimum(x - 2017.5, 0) + rng.normal(0, 0.15, len(x))
        lo, hi = yayilim.segmented(x, y, step=0.05)["aralik95"]
        hits += lo <= 2017.5 <= hi
    assert hits / n_sim >= 0.85


def test_davies_kirilmasiz_bagimsiz_veride_yanlis_alarm():
    """Formülün doğrulaması: düz doğru + bağımsız hata, n = 13 → yanlış alarm ≈ %5 (üst sınır)."""
    rng = np.random.default_rng(0)
    x = np.arange(2013, 2026, dtype=float)
    grid = yayilim.davies_grid(x)
    n_sim = 1000
    hits = sum(yayilim.davies_p(yayilim.sup_t(x, 30 + 0.3 * (x - 2013) + rng.normal(0, 0.3, 13), grid), 10)[0] < 0.05
               for _ in range(n_sim))
    assert 0.01 <= hits / n_sim <= 0.06  # üst sınır olduğu için %5'in biraz altında beklenir


def birikimli_seri(rng, n=13):
    """Kırılmasız birikimli seri: yıllık artışlar bağımsız ve aynı dağılımlı (çoğu küçük, bazen sıçrama)."""
    inc = np.where(rng.random(n - 1) < 0.3, rng.exponential(1.0, n - 1), rng.exponential(0.05, n - 1))
    return 36 + np.r_[0.0, np.cumsum(inc)]


def test_birikimli_seride_davies_iyimser_permutasyon_degil():
    rng = np.random.default_rng(0)
    x = np.arange(2013, 2026, dtype=float)
    grid = yayilim.davies_grid(x)
    n_sim, dav, perm = 100, 0, 0
    for i in range(n_sim):
        y = birikimli_seri(rng)
        p, m = yayilim.davies_p(yayilim.sup_t(x, y, grid), 10)
        dav += p < 0.05
        perm += yayilim.p_permutation(x, y, grid, m, n_perm=199, seed=i) < 0.05
    assert perm / n_sim <= 0.10   # permütasyon %5 çevresinde kalır
    assert dav / n_sim > perm / n_sim  # Davies birikimli seride daha sık "kırılma var" der


def test_ozet_yanlilik_isareti():
    s = yayilim.summarize(np.r_[np.full(50, 10.0), np.full(50, 12.0), np.nan], point=13.0)
    assert s["dusen"] == 1 and s["ortanca"] == 11.0 and s["yanli"]


def test_caba_tablosu_hucre_enlemini_kullanir():
    sea, rec = yapay_cephe()
    rec = rec.assign(lat=0.0, lon=0.0, veri_seti=yayilim.ORMEF_IDS[0])  # kaydın kendi koordinatı yanıltmamalı
    front, last_full, _, _ = yayilim.observed(rec, sea)
    tab = yayilim.effort_table(rec, sea, front, last_full)
    assert tab["kuzey_serit_alt_enlem"] == pytest.approx(30 + 0.3 * 20 - 0.1 - 1.0)
    y2020 = next(r for r in tab["yillar"] if r["yil"] == 2020)
    assert y2020["yeni_hucre"] == 5 and y2020["kuzey_yeni_hucre"] == 5 and y2020["ormef_kayit"] == y2020["kayit"]


def test_vektorlestirilmis_t_tek_tek_hesapla_ayni():
    rng = np.random.default_rng(0)
    x = np.arange(2013, 2026, dtype=float)
    grid = yayilim.davies_grid(x)
    Y = birikimli_seri(rng)[None, :] + rng.normal(0, 0.1, (3, 13))
    T = yayilim.hinge_t_batch(x, Y, grid)
    for i in range(3):
        np.testing.assert_allclose(T[i], [yayilim.hinge_fit(x, Y[i], g)[2] for g in grid], rtol=1e-8)


def test_permutasyon_gucu_duzgun_duruste_yuksek_kirilmasizda_dusuk():
    x = np.arange(2013, 2026, dtype=float)
    y = 36 + 0.4 * np.minimum(x - 2013, 8)          # düzgün ilerleyip 2021'de duran seri
    g = yayilim.permutation_power(x, y, n_sim=200, n_perm=199)
    assert g["durus_duzgun_artislarla"] >= 0.8
    assert g["kirilma_yok"] <= 0.10


# --- Hat sırası: 04 → yayilim; 04 yeniden çalışınca H-3 anahtarları silinmez ve bayatlamaz ---
def sahte_belirsizlik(rec, sea):
    ozet = {"tekrar": 10, "dusen": 0, "aralik95": [1.0, 2.0]}
    kir = {"kirilma": 2018.0, "aralik95": [2017.0, 2019.0], "davies_p": 0.5, "p_permutasyon": 0.6}
    return {"tekrar": 10, "tohum": 0, "girdi_izi": yayilim.analiz.input_fingerprint(rec, sea),
            "pencere": {n: "2001–2020" for n in yayilim.NAMES},
            "nokta_km_yil": {n: 33.3 for n in yayilim.NAMES},
            "hucre": {n: ozet for n in yayilim.NAMES}, "veri_seti": {n: ozet for n in yayilim.NAMES},
            "kirilma": {n: kir for n in yayilim.NAMES}}


def test_04_yeniden_calisinca_h3_anahtarlari_korunur(tmp_path):
    import json
    sea, rec = yapay_cephe()
    (tmp_path / yayilim.analiz.H3_FILE).write_text(json.dumps(sahte_belirsizlik(rec, sea)), encoding="utf-8")
    res = {}  # 04 sonuclar.json'u baştan kurar
    assert yayilim.analiz.attach_h3(res, rec, sea, tmp_path)
    assert res["h3_hiz_araliklari"]["durum"] == "güncel"
    assert res["h3_hiz_araliklari"]["kuzey_oncu"]["aralik95_hucre"] == [1.0, 2.0]
    assert res["kirilma_yili"]["kuzey_yerlesik"]["yil"] == 2018.0


def test_girdi_degisince_h3_bayat_sayilir_sayi_yazilmaz(tmp_path):
    import json
    sea, rec = yapay_cephe()
    (tmp_path / yayilim.analiz.H3_FILE).write_text(json.dumps(sahte_belirsizlik(rec, sea)), encoding="utf-8")
    res = {}
    assert not yayilim.analiz.attach_h3(res, rec.iloc[1:], sea, tmp_path)   # bir kayıt eksik
    assert res["h3_hiz_araliklari"]["durum"] == "bayat" and "kuzey_oncu" not in res["h3_hiz_araliklari"]
    assert res["kirilma_yili"] is None
    res = {}
    assert not yayilim.analiz.attach_h3(res, rec, sea, tmp_path / "yok")
    assert res["h3_hiz_araliklari"]["durum"] == "eksik"


def test_yayilim_sonuclar_jsonu_ister_ve_ona_yazar(tmp_path):
    import json
    sea, rec = yapay_cephe()
    with pytest.raises(FileNotFoundError):
        yayilim.write_into_results(rec, sea, tmp_path)
    (tmp_path / "sonuclar.json").write_text(json.dumps({"analiz_kayit_sayisi": 1}), encoding="utf-8")
    (tmp_path / yayilim.analiz.H3_FILE).write_text(json.dumps(sahte_belirsizlik(rec, sea)), encoding="utf-8")
    yayilim.write_into_results(rec, sea, tmp_path)
    out = json.loads((tmp_path / "sonuclar.json").read_text(encoding="utf-8"))
    assert out["analiz_kayit_sayisi"] == 1 and out["h3_hiz_araliklari"]["durum"] == "güncel"


def test_girdi_izi_isletim_sisteminden_bagimsiz(monkeypatch):
    import os
    sea, rec = yapay_cephe()
    iz = yayilim.analiz.input_fingerprint(rec, sea)
    monkeypatch.setattr(os, "linesep", "\r\n" if os.linesep == "\n" else "\n")
    assert yayilim.analiz.input_fingerprint(rec, sea) == iz
    assert yayilim.analiz.input_fingerprint(rec.iloc[1:], sea) != iz


def test_ayri_surecte_bootstrap_tek_surecle_ayni():
    from concurrent.futures import ProcessPoolExecutor
    sea, rec = yapay_cephe()
    _, last_full, windows, _ = yayilim.observed(rec, sea)
    tek = yayilim.boot_datasets(rec, sea, last_full, n_boot=20, seed=3)
    with ProcessPoolExecutor(max_workers=1) as pool:
        ayri = pool.submit(yayilim.boot_datasets, rec, sea, last_full, n_boot=20, seed=3).result()
    for n in yayilim.NAMES:
        np.testing.assert_array_equal(tek[0][n], ayri[0][n])
    np.testing.assert_array_equal(tek[1], ayri[1])


def test_davies_t_bicimi_buyuk_serbestlikte_normal_bicime_iner():
    """#41: sabit ya da üs bozulursa yakalansın. Davies (1987) normal biçimi, iki yönlü:
    p = 2·[Φ(−M) + V·exp(−M²/2)/√(8π)]; ν büyüdükçe t'li biçim buna yaklaşır."""
    from scipy.stats import norm
    t = np.array([0.4, 1.1, 2.3, 1.7, 2.6, 1.9, 0.8])
    m, v = 2.6, float(np.sum(np.abs(np.diff(t))))
    beklenen = 2 * (norm.sf(m) + v * np.exp(-m * m / 2) / np.sqrt(8 * np.pi))
    p, m_out = yayilim.davies_p(t, 1e7)
    assert m_out == m
    assert p == pytest.approx(beklenen, rel=1e-4)


def test_veri_seti_bootstrap_setleri_yerine_koyarak_ceker():
    """#41: setler yeniden örneklenmezse (hep hepsi çekilirse) yakalansın. 8 set, biri ORMEF:
    yerine koyarak 8 çekilişte ORMEF'in en az bir kez gelme olasılığı 1 − (7/8)^8 ≈ 0,66."""
    sea, rec = yapay_cephe()
    rec = rec.assign(veri_seti=rec.veri_seti.replace("set0", sorted(yayilim.ORMEF_IDS)[0]))
    _, last_full, _, _ = yayilim.observed(rec, sea)
    _, has = yayilim.boot_datasets(rec, sea, last_full, n_boot=200)
    assert 0.5 < has.mean() < 0.8
