"""Şekil 2'nin bandı ve çizimi (#16). Gerçek veri okunmaz."""
import numpy as np
import pandas as pd
import pytest

import yayilim
import yayilim_bandi
from test_yayilim import yapay_cephe

analiz = yayilim.analiz


def test_bant_hizlari_bootstrap_hizlariyla_ayni_cekilis():
    """Bant, hız aralığıyla aynı çekilişlerden gelir (tohum 0, aynı sıra)."""
    sea, rec = yapay_cephe()
    _, last_full, windows, _ = yayilim.observed(rec, sea)
    rule, _ = yayilim.boot_cells(rec, sea, last_full, windows, n_boot=20)
    sp, line, level, years = yayilim_bandi.cell_band(rec, sea, last_full, windows, n_boot=20)
    for n in yayilim.NAMES:
        np.testing.assert_allclose(sp[n], rule[n])
        assert line[n].shape == (20, len(years[n]))


def test_bant_tablosu_dogruyu_ve_hiz_araligini_icerir():
    sea, rec = yapay_cephe()
    front, last_full, windows, point = yayilim.observed(rec, sea)
    sp, line, level, years = yayilim_bandi.cell_band(rec, sea, last_full, windows, n_boot=30)
    tab = yayilim_bandi.band_table(front, windows, sp, line, level, years, "iz")
    for n in yayilim.NAMES:
        b = tab[tab.olcum == n]
        assert (b.dogru_alt <= b.dogru_ortanca).all() and (b.dogru_ortanca <= b.dogru_ust).all()
        assert (b.cephe_alt <= b.cephe_ust).all()
        assert b.hiz.iloc[0] == pytest.approx(point[n], abs=1e-3)
        assert b.hiz_alt.iloc[0] <= point[n] <= b.hiz_ust.iloc[0]


def test_ormef_kimlikleri_iki_dosyada_ayni():
    assert tuple(analiz.ORMEF_IDS_FIG) == tuple(yayilim.ORMEF_IDS)


def test_bant_dosyasi_yoksa_ya_da_bayatsa_cizilmez(tmp_path):
    sea, rec = yapay_cephe()
    assert analiz.load_front_band(rec, sea, tmp_path) is None
    iz = analiz.input_fingerprint(rec, sea)
    pd.DataFrame({"olcum": ["kuzey_oncu"], "girdi_izi": ["baska"]}).to_csv(tmp_path / analiz.BAND_FILE, index=False)
    assert analiz.load_front_band(rec, sea, tmp_path) is None
    pd.DataFrame({"olcum": ["kuzey_oncu"], "girdi_izi": [iz]}).to_csv(tmp_path / analiz.BAND_FILE, index=False)
    assert analiz.load_front_band(rec, sea, tmp_path) is not None


@pytest.mark.parametrize("bantli", [True, False])
def test_sekil2_bantli_ve_bantsiz_cizilir(tmp_path, bantli):
    sea, rec = yapay_cephe()
    rec = rec.assign(tarih_hassasiyeti="gun")
    _, front, fits = analiz.front_results(rec, sea)
    band = None
    if bantli:
        _, last_full, windows, _ = yayilim.observed(rec, sea)
        sp, line, level, years = yayilim_bandi.cell_band(rec, sea, last_full, windows, n_boot=10)
        band = yayilim_bandi.band_table(analiz.spread_front(rec, sea), windows, sp, line, level, years, "iz")
    analiz.fig_front(rec, front, fits, band, tmp_path)
    assert (tmp_path / "2_yayilim_cephesi.png").stat().st_size > 10_000


def test_sekil6_json_yoksa_atlanir_varsa_cizilir(tmp_path):
    import json
    assert not analiz.fig_threshold(tmp_path, tmp_path)
    d = {"tanimlar": {"ana": {"yil_araligi": [2013, 2025],
                              "modeller": {"kis_min": {"esik": 17.0, "b1": 0.7}},
                              "hedefler": {"kis_min_blok_aralik_95": [16.5, 17.5]}}},
         "sonradan_eklenen_denetimler": {"yil_yil_kis_min_esigi": {
             "2015": {"esik": 17.3, "gecerli": False, "blok_aralik_95": [17.2, 17.4],
                      "gecersiz_tekrar_orani": 0.9, "tanimsiz_orani": 0.0},
             "2020": {"esik": 16.0, "gecerli": True, "blok_aralik_95": [15.5, 16.5],
                      "gecersiz_tekrar_orani": 0.0, "tanimsiz_orani": 0.0},
             "2021": {"esik": None}}}}
    (tmp_path / analiz.OLCUT_FILE).write_text(json.dumps(d), encoding="utf-8")
    assert analiz.fig_threshold(tmp_path, tmp_path)
    assert (tmp_path / "6_esik.png").stat().st_size > 10_000


def test_ingilizce_sekiller_turkce_ile_ayni_kume():
    """Her iki dilde aynı şekiller var; dil yalnız `with ingilizce()` içinde değişir."""
    kok = analiz.FIG
    cizilen = {f"{n}.png" for n in ("1_kayit_haritasi", "2_yayilim_cephesi", "3_termal_nis", "4_izoterm_kaymasi",
                                    "5_isinma", "6_esik", "8_senaryo_05", "9_senaryo_10")}
    assert {p.name for p in (kok / "en").glob("*.png")} == cizilen <= {p.name for p in kok.glob("*.png")}
    with analiz.ingilizce():
        assert analiz.D("Yıl", "Year") == "Year"
    assert analiz.D("Yıl", "Year") == "Yıl"
