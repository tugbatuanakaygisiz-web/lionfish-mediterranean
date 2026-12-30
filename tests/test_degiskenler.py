"""05_degiskenler: kış minimumu (H3 #10) ve diğer değişkenler (#11)."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

S = Path(__file__).resolve().parents[1] / "scripts"


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, S / dosya)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


deg = _yukle("degiskenler", "05_degiskenler.py")
analiz = _yukle("analiz", "04_analiz.py")


def _sst(rows):
    return pd.DataFrame(rows, columns=["yil", "ay", "lat", "lon", "sst"])


def test_kis_minimumu_elle_kurulmus_tabloda_dogru():
    t, r = deg.kis_minimumu(_sst([
        (2020, 2, 35.0, 30.0, 16.2), (2020, 3, 35.0, 30.0, 15.8), (2020, 8, 35.0, 30.0, 27.0),
        (2021, 2, 35.0, 30.0, 15.1), (2021, 3, 35.0, 30.0, 15.9),
    ]))
    assert list(t.kis_min) == [15.8, 15.1]  # Ağustos karışmaz
    assert r["bos"] == 0


def test_eksik_ay_bos_birakilir_ve_raporlanir():
    t, r = deg.kis_minimumu(_sst([
        (2020, 2, 35.0, 30.0, 16.2), (2020, 3, 35.0, 30.0, np.nan),   # tek ay
        (2020, 2, 35.25, 30.0, np.nan), (2020, 3, 35.25, 30.0, np.nan),  # kara
        (2020, 2, 35.5, 30.0, 16.0), (2020, 3, 35.5, 30.0, 15.5),
    ]))
    assert len(t) == 3  # satır düşmez
    assert t.kis_min.isna().sum() == 2 and r["bos"] == 2
    assert r["tek_ayli_bos_birakilan"] == 1
    assert abs(r["bos_orani"] - 2 / 3) < 1e-3


def test_04_sicakligi_05in_dosyasindan_okur_yeniden_hesaplamaz(tmp_path):
    # Dosyadaki değer neyse 04 onu kullanır (ham SST klasörü hiç yok); boş satır dışarıda kalır
    pd.DataFrame({"yil": [2020, 2020], "lat": [35.0, 35.25], "lon": [30.0, 30.0],
                  "kis_min": [-7.0, np.nan], "agustos_ort": [99.0, np.nan]}
                 ).to_csv(tmp_path / "sicaklik_degiskenleri.csv", index=False)
    (tmp_path / "temiz_kayitlar.csv").write_text("yil\n2020\n", encoding="utf-8")
    np.savez(tmp_path / "kara_maskesi.npz", grid=np.zeros((1, 1)))
    _, degiskenler, _ = analiz.load_inputs(tmp_path)
    cy, sea = analiz.cell_climate(degiskenler)
    assert list(cy.kis) == [-7.0] and list(cy.yaz) == [99.0] and len(sea) == 1


def test_04_dosya_yoksa_ne_yapilacagini_soyler(tmp_path):
    (tmp_path / "temiz_kayitlar.csv").write_text("yil\n2020\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="05_degiskenler.py"):
        analiz.load_inputs(tmp_path)


# ---- #11: yıllık ortalama, Ağustos, eşik üstü ay, derinlik, kıyı ----
def _bir_yil(yil, degerler, lat=35.0, lon=30.0):
    return [(yil, ay, lat, lon, v) for ay, v in enumerate(degerler, start=1)]


ON_IKI_AY = [13.0, 14.0, 14.5, 16.0, 19.0, 23.0, 26.0, 27.0, 25.0, 22.0, 15.5, 15.0]


def test_yillik_ortalama_yalniz_12_ayi_tam_yilda():
    t = deg.yillik_ortalama(_sst(
        _bir_yil(2020, ON_IKI_AY)
        + _bir_yil(2021, ON_IKI_AY[:11])               # Aralık satırı yok (2026 gibi)
        + _bir_yil(2022, ON_IKI_AY[:11] + [np.nan])))  # Aralık boş
    assert abs(t.yillik_ort[0] - np.mean(ON_IKI_AY)) < 1e-9
    assert t.yillik_ort[1:].isna().all()
    assert list(t.ay_sayisi) == [12, 11, 11]


def test_agustos_ortalamasi_agustos_degerini_alir():
    t = deg.agustos_ortalamasi(_sst(_bir_yil(2020, ON_IKI_AY)))
    assert list(t.agustos_ort) == [27.0]


def test_esik_ustu_ay_sayisi_uc_ayri_sutun_ve_esitlik_sayilmaz():
    t = deg.esik_ustu_ay_sayisi(_sst(_bir_yil(2020, ON_IKI_AY) + _bir_yil(2021, ON_IKI_AY[:11])))
    ilk = t.iloc[0]
    # 14,0 ve 15,0 tam eşikte: "üstü" sayılmaz
    assert (ilk.ay_ustu_14c, ilk.ay_ustu_15c, ilk.ay_ustu_16c) == (10, 8, 6)
    assert t.iloc[1][["ay_ustu_14c", "ay_ustu_15c", "ay_ustu_16c"]].isna().all()


def test_derinlik_karedeki_deniz_noktalarinin_medyani():
    hucre = pd.DataFrame({"lat": [35.025, 35.025, 35.275], "lon": [30.025, 30.275, 30.025]})
    bat = pd.DataFrame({"lat": [35.0, 35.1, 34.95, 35.0, 35.3],
                        "lon": [30.0, 30.1, 30.05, 30.3, 30.0],
                        "z": [-10.0, -30.0, 500.0, -200.0, 40.0]})  # +500 ve +40 kara
    d = deg.hucre_derinligi(hucre, bat)
    assert list(d.derinlik_m[:2]) == [20.0, 200.0]
    assert np.isnan(d.derinlik_m[2])
    # #89: sığ pay kara dahil bütün noktalara göre: ilk karede 3 nokta, 0–30 m'de 2, 0–50 m'de 2
    assert d.sig_pay_30m[0] == pytest.approx(2 / 3) and d.sig_pay_50m[0] == pytest.approx(2 / 3)
    assert d.sig_pay_100m[1] == 0.0 and d.sig_pay_50m[2] == 0.0  # 200 m derin; yalnız kara


def _etopo(z, lat0=35.0, lon0=30.0, adim=1 / 60):
    """z: satır = enlem, sütun = boylam; düzenli ETOPO benzeri ızgara (uzun tablo)."""
    z = np.asarray(z, dtype=float)
    la = lat0 + adim * np.arange(z.shape[0])
    lo = lon0 + adim * np.arange(z.shape[1])
    LA, LO = np.meshgrid(la, lo, indexing="ij")
    return pd.DataFrame({"lat": LA.ravel(), "lon": LO.ravel(), "z": z.ravel()})


def test_toplama_alani_en_yakin_merkez_ve_lagun_kurali():
    # 5 × 9 ızgara: sol blok merkez A'yı içeren deniz, sağda karayla ayrılmış kapalı lagün (merkezsiz)
    z = [[-10, -60, -40, 5, 5, 5, -3, -3, 5],
         [-20, -80, -45, 5, 5, 5, -3, -3, 5],
         [-30, -70, -55, 5, 5, 5, 5, 5, 5],
         [5, 5, 5, 5, 5, 5, 5, 5, 5],
         [5, 5, 5, 5, 5, 5, 5, 5, 5]]
    bat = _etopo(z)
    sea = pd.DataFrame({"lat": [35.0 + 1 / 60], "lon": [30.0 + 1 / 60], "cell": [0]})
    t = deg.toplama_sig_nokta(sea, bat, sinirlar=(50,))
    # merkez A'nın bölgesindeki 0–50 m noktalar: −10, −40, −20, −45, −30 = 5; lagündeki 4 nokta sayılmaz
    assert t.sig_nokta_50m.tolist() == [5]


def test_toplama_alani_sinir_degerleri_ve_uzak_nokta():
    # −50 dahil, −50,01 ve 0 (kara) değil; merkeze 0,3° ve daha uzak nokta hiçbir hücreye girmez
    z = np.full((2, 25), -60.0)
    z[0, 0], z[0, 1], z[0, 2] = -50.0, -50.01, -1.0
    z[1, 0] = 0.0     # kara
    z[0, 24] = -5.0   # 24/60 = 0,4° uzakta
    sea = pd.DataFrame({"lat": [35.0], "lon": [30.0], "cell": [0]})
    t = deg.toplama_sig_nokta(sea, _etopo(z), sinirlar=(50,))
    assert t.sig_nokta_50m.tolist() == [2]


def test_toplama_alani_kendi_karesi_degil_en_yakin_merkez():
    # #89: A (30,0°D) ve B (30,5°D) arasındaki kare SST'siz. 30,2'deki nokta A'nın karesinin dışında
    # ama A'ya en yakın; 30,3'teki B'ye. Kendi karesiyle sayan (düzeltilen hata) ikisini de kaybeder.
    lo = 30.0 + np.arange(0, 31) / 60          # 30,0 … 30,5
    z = np.full((1, len(lo)), -100.0)
    z[0, 12], z[0, 18] = -10.0, -20.0          # 30,2 ve 30,3
    bat = pd.DataFrame({"lat": 35.0, "lon": lo, "z": z.ravel()})
    sea = pd.DataFrame({"lat": [35.0, 35.0], "lon": [30.0, 30.5], "cell": [0, 1]})
    t = deg.toplama_sig_nokta(sea, bat, sinirlar=(50,))
    assert t.sig_nokta_50m.tolist() == [1, 1]


def test_lagun_kurali_8_komsuluk_capraz_bagi_sayar():
    # Merkezin noktası (0,0) ile sığ nokta (1,1) yalnız köşeden bağlı; 4 komşulukta ayrı, merkezsiz
    # bölge olur ve düşerdi. 8 komşulukla aynı bölge: 2 nokta sayılır.
    z = [[-10, 5, 5],
         [5, -20, 5],
         [5, 5, 5]]
    sea = pd.DataFrame({"lat": [35.0], "lon": [30.0], "cell": [0]})
    t = deg.toplama_sig_nokta(sea, _etopo(z), sinirlar=(50,))
    assert t.sig_nokta_50m.tolist() == [2]


def test_sig_pay_sinirlari_dahil_ve_kara_haric():
    hucre = pd.DataFrame({"lat": [35.025], "lon": [30.025]})
    bat = pd.DataFrame({"lat": [35.0] * 4, "lon": [30.0] * 4, "z": [0.0, -50.0, -50.01, -0.5]})
    d = deg.hucre_derinligi(hucre, bat)
    assert d.sig_pay_50m[0] == pytest.approx(2 / 4)  # z = 0 kara; −50 dahil; −50,01 değil


def test_repodaki_tablo_gercek_veriyle_tutarli():
    t = pd.read_csv(deg.OUT)
    sst = pd.read_csv(S.parent / "data" / "raw" / "sst.csv")
    d = pd.read_csv(deg.DERINLIK)
    mask = np.load(S.parent / "data" / "kara_maskesi.npz")
    yeni = deg.degiskenler(sst, d, deg.kiyi_hucreleri(sst, mask, d))
    assert d.columns.tolist()[-3:] == ["sig_nokta_30m", "sig_nokta_50m", "sig_nokta_100m"]
    pd.testing.assert_frame_equal(t, yeni, check_dtype=False)  # dosya güncel
    # kıyı: 04'teki tanımın aynısı
    _, sea = analiz.cell_climate(t)
    assert len(t[t.kiyi == 1][["lat", "lon"]].drop_duplicates()) == len(analiz.coastal_cells(sea, mask)) > 0
    deniz = t[t.ay_sayisi > 0]
    assert deniz.derinlik_m.gt(0).all()
    assert deniz[deniz.ay_sayisi == 12].yillik_ort.notna().all()
    assert deniz[deniz.ay_sayisi < 12][["yillik_ort", "ay_ustu_14c", "ay_ustu_15c", "ay_ustu_16c"]].isna().all().all()
    assert set(deniz[deniz.ay_sayisi < 12].yil) == {2026}
