"""Hücre × yıl çevresel değişkenler (#11).

Girdi: data/raw/sst.csv (12 ayın aylık ortalamaları; 0,25°), data/kara_maskesi.npz,
       data/raw/derinlik.csv (yoksa ETOPO 2022'den indirilip üretilir)
Çıktı: data/sicaklik_degiskenleri.csv

Kural: bir değerin dayandığı aylardan biri bile eksikse o değer BOŞ bırakılır (kış minimumu için
Şubat–Mart, yıllık değerler için 12 ay). Rastgelelik yok.
Kıyı işareti 04_analiz.coastal_cells'ten gelir: karaya ≤ 25 km ve toplama alanında en az bir 0–50 m
ETOPO noktası (#89).
"""
import importlib.util
import io
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy import ndimage

from ayarlar import DATA, LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, RAW

KIS_AYLARI = (2, 3)
ESIKLER_C = (14, 15, 16)  # önceden sabit üç eşik, her biri ayrı sütun (#11); seçim yok, karşılaştırma H5'te (#15)
OUT = DATA / "sicaklik_degiskenleri.csv"
DERINLIK = RAW / "derinlik.csv"

ADIM = 0.25  # hücre boyu (derece)
# ETOPO 2022, 60 yay-saniyesi (~1,8 km), buz yüzeyi; NOAA PIFSC OceanWatch ERDDAP üzerinden
ETOPO = "https://oceanwatch.pifsc.noaa.gov/erddap/griddap/ETOPO_2022_v1_60s.csv"
ANAHTAR = ["yil", "lat", "lon"]
# Sığ alan payı için derinlik sınırları (m): 50 kıyı tanımında (04_analiz.SIG_SINIR_M), 30 ve 100
# duyarlılık için (#89; dayanak docs/analiz-kiyi-tanimi.md)
SIG_SINIRLAR_M = (30, 50, 100)


def _analiz():
    """04_analiz modülü: kıyı hücresinin tek tanımı orada (dosya adı rakamla başladığı için import edilemiyor)."""
    spec = importlib.util.spec_from_file_location("analiz", Path(__file__).with_name("04_analiz.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def kis_minimumu(sst):
    """Her hücre × yıl için Şubat–Mart aylık ortalamalarının küçüğü.

    Döner: (tablo[yil, lat, lon, kis_min, kis_ay_sayisi], rapor sözlüğü).
    Ayların ikisi de doluysa kis_min = min; biri boşsa kis_min boş kalır.
    """
    s = sst[sst.ay.isin(KIS_AYLARI)]  # alan 02_sicaklik'te ayarlar.py sınırlarıyla kesildi
    g = s.groupby(ANAHTAR).sst
    t = pd.DataFrame({"kis_min": g.min(), "kis_ay_sayisi": g.count()}).reset_index()
    t.loc[t.kis_ay_sayisi < len(KIS_AYLARI), "kis_min"] = float("nan")
    tek_ay = int((t.kis_ay_sayisi == 1).sum())
    rapor = {"satir": len(t), "bos": int(t.kis_min.isna().sum()),
             "bos_orani": round(float(t.kis_min.isna().mean()), 4),
             "tek_ayli_bos_birakilan": tek_ay}
    return t, rapor


def yillik_ortalama(sst):
    """12 aylık ortalamanın ortalaması (aylar eşit ağırlıklı); 12 ayı dolu değilse boş."""
    g = sst.groupby(ANAHTAR).sst
    t = pd.DataFrame({"yillik_ort": g.mean(), "ay_sayisi": g.count()}).reset_index()
    t.loc[t.ay_sayisi < 12, "yillik_ort"] = float("nan")
    return t


def agustos_ortalamasi(sst):
    """Ağustos aylık ortalaması."""
    return (sst[sst.ay == 8][ANAHTAR + ["sst"]]
            .rename(columns={"sst": "agustos_ort"}).reset_index(drop=True))


def esik_ustu_ay_sayisi(sst, esikler=ESIKLER_C):
    """Aylık ortalaması eşiğin ÜSTÜNDE (>) olan ay sayısı; 12 ayı dolu değilse boş."""
    d = sst[ANAHTAR].copy()
    for e in esikler:
        d[f"ay_ustu_{e}c"] = sst.sst > e
    d["dolu"] = sst.sst.notna()
    g = d.groupby(ANAHTAR).sum()
    sutun = [f"ay_ustu_{e}c" for e in esikler]
    t = g[sutun].astype("Int64")
    t.loc[g.dolu < 12] = pd.NA
    return t.reset_index()


def hucre_derinligi(hucreler, batimetri, sinirlar=SIG_SINIRLAR_M):
    """Her hücrenin 0,25°'lik karesi için derinlik ölçüleri.

    derinlik_m: kareye düşen DENİZ noktalarının (z < 0) medyan derinliği, metre (artı).
    sig_pay_<s>m: karedeki BÜTÜN noktalar (kara dahil) içinde 0–s m derinlikteki deniz noktalarının
    oranı (−s ≤ z < 0); karede hiç nokta yoksa boş (#89).
    hucreler: lat, lon (hücre merkezleri). batimetri: lat, lon, z (metre, yukarı artı).
    """
    lat0, lon0 = hucreler.lat.min(), hucreler.lon.min()
    kutu = pd.DataFrame({"i": np.floor((batimetri.lat - lat0) / ADIM + 0.5).astype(int),
                         "j": np.floor((batimetri.lon - lon0) / ADIM + 0.5).astype(int),
                         "z": batimetri.z})
    olcu = kutu[kutu.z < 0].assign(derinlik_m=lambda d: -d.z).groupby(["i", "j"]).derinlik_m.median()
    g = kutu.assign(**{f"sig_pay_{s}m": kutu.z.between(-s, 0, inclusive="left") for s in sinirlar}
                    ).groupby(["i", "j"])[[f"sig_pay_{s}m" for s in sinirlar]].mean()
    olcu = pd.concat([olcu, g], axis=1).reset_index()
    h = hucreler[["lat", "lon"]].copy()
    h["i"] = ((h.lat - lat0) / ADIM).round().astype(int)
    h["j"] = ((h.lon - lon0) / ADIM).round().astype(int)
    return h.merge(olcu, on=["i", "j"], how="left")[["lat", "lon", "derinlik_m"]
                                                    + [f"sig_pay_{s}m" for s in sinirlar]]


def deniz_hucreleri(sst):
    """04_analiz.cell_climate'in deniz hücresi listesi (lat, lon, cell): kayıtların bağlandığı hücreler."""
    kis, _ = kis_minimumu(sst)
    return _analiz().cell_climate(kis.merge(agustos_ortalamasi(sst), on=ANAHTAR))[1]


def toplama_sig_nokta(sea, batimetri, sinirlar=SIG_SINIRLAR_M):
    """Her deniz hücresinin TOPLAMA ALANINDA 0–s m derinlikteki ETOPO deniz noktası sayısı (#89).

    Toplama alanı: her nokta, kayıtlarla aynı kuralla (04_analiz.nearest_cell: en yakın hücre merkezi,
    < 0,3°) bir hücreye bağlanır. z < 0 noktaları 8 komşuluklu bölgelere ayrılır; hiçbir hücre merkezini
    içermeyen bölge (kara çukuru, kapalı lagün) sayılmaz. "Merkez bölgede" = merkeze en yakın ETOPO
    noktası o bölgede. Döner: lat, lon, sig_nokta_<s>m (deniz hücreleri; noktası olmayan hücrede 0).
    """
    analiz = _analiz()
    lats, lons = np.unique(batimetri.lat.values), np.unique(batimetri.lon.values)
    z = (batimetri.pivot(index="lat", columns="lon", values="z").reindex(index=lats, columns=lons)
         .values)
    su = np.nan_to_num(z, nan=1.0) < 0
    bolge, _ = ndimage.label(su, structure=np.ones((3, 3), dtype=int))
    i = np.abs(lats[None, :] - sea.lat.values[:, None]).argmin(axis=1)
    j = np.abs(lons[None, :] - sea.lon.values[:, None]).argmin(axis=1)
    gecerli = np.setdiff1d(np.unique(bolge[i, j]), [0])
    ii, jj = np.nonzero(su & np.isin(bolge, gecerli))
    zz = z[ii, jj]
    cell, yakin = analiz.nearest_cell(sea, lats[ii], lons[jj])
    out = sea[["lat", "lon", "cell"]].copy()
    for s in sinirlar:
        sec = yakin & (zz >= -s)
        out[f"sig_nokta_{s}m"] = out.cell.map(pd.Series(cell[sec]).value_counts()).fillna(0).astype(int)
    return out.drop(columns="cell")


def batimetri_indir():
    yari = ADIM / 2
    q = (f"?z[({LAT_MIN - yari}):1:({LAT_MAX + 0.025 + yari})]"
         f"[({LON_MIN - yari}):1:({LON_MAX + 0.025 + yari})]")
    r = requests.get(ETOPO + q, timeout=600)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text), skiprows=[1])
    return df.rename(columns={"latitude": "lat", "longitude": "lon"})


def derinlik_tablosu(hucreler, sea, batimetri):
    """derinlik.csv'nin içeriği: kare ölçüleri (derinlik_m, sig_pay_*) + toplama alanı (sig_nokta_*)."""
    return hucre_derinligi(hucreler, batimetri).merge(toplama_sig_nokta(sea, batimetri),
                                                       on=["lat", "lon"], how="left")


def derinlik(hucreler, sea):
    """data/raw/derinlik.csv'den okur; dosya yoksa ya da sığ alan sütunları eksikse ETOPO'dan üretir."""
    gerekli = {f"sig_{k}_{s}m" for s in SIG_SINIRLAR_M for k in ("pay", "nokta")}
    if not DERINLIK.exists() or not gerekli <= set(pd.read_csv(DERINLIK, nrows=0).columns):
        t = derinlik_tablosu(hucreler, sea, batimetri_indir())
        t.to_csv(DERINLIK, index=False, float_format="%.10g", encoding="utf-8")
    return pd.read_csv(DERINLIK)


def kiyi_hucreleri(sst, mask, derinlik_tablosu):
    """04_analiz ile aynı tanım: deniz hücresi, karaya en fazla COAST_KM ve toplama alanında en az
    SIG_NOKTA_MIN tane 0–50 m ETOPO noktası (#89). Döner: lat, lon, kiyi."""
    analiz = _analiz()
    kis, _ = kis_minimumu(sst)
    t = kis.merge(agustos_ortalamasi(sst), on=ANAHTAR).merge(
        derinlik_tablosu[["lat", "lon", analiz.SIG_SUTUN]], on=["lat", "lon"], how="left")
    _, sea = analiz.cell_climate(t)
    coast = analiz.coastal_cells(sea, mask)
    return sea[["lat", "lon"]].assign(kiyi=sea.cell.isin(coast))


def degiskenler(sst, derinlik_tablosu, kiyi_tablosu):
    """Bütün ölçütleri tek tabloda birleştirir. Kara hücrelerinde derinlik boş, kiyi = 0."""
    t, _ = kis_minimumu(sst)
    for ek in (yillik_ortalama(sst), agustos_ortalamasi(sst), esik_ustu_ay_sayisi(sst)):
        t = t.merge(ek, on=ANAHTAR, how="left")
    deniz = sst.groupby(["lat", "lon"]).sst.count().gt(0).rename("deniz").reset_index()
    h = deniz.merge(derinlik_tablosu, on=["lat", "lon"], how="left")
    h.loc[~h.deniz, ["derinlik_m", "sig_pay_50m", "sig_nokta_50m"]] = float("nan")
    h = h.merge(kiyi_tablosu, on=["lat", "lon"], how="left")
    h["kiyi"] = h.kiyi.eq(True).astype(int)
    t = t.merge(h.drop(columns="deniz"), on=["lat", "lon"], how="left")
    t["yillik_ort"] = t.yillik_ort.round(4)
    return t[ANAHTAR + ["kis_min", "kis_ay_sayisi", "yillik_ort", "agustos_ort"]
             + [f"ay_ustu_{e}c" for e in ESIKLER_C] + ["ay_sayisi", "derinlik_m", "sig_nokta_50m",
                                                               "sig_pay_50m", "kiyi"]]


def bos_raporu(t):
    """Her sütunun boş oranı: bütün satırlarda ve yalnız deniz hücrelerinde."""
    deniz = t.groupby(["lat", "lon"]).ay_sayisi.transform("max") > 0
    return pd.DataFrame({"bos_tum": t.isna().mean(), "bos_deniz": t[deniz].isna().mean()})


def main():
    sst = pd.read_csv(RAW / "sst.csv")
    mask = np.load(DATA / "kara_maskesi.npz")
    hucreler = sst[["lat", "lon"]].drop_duplicates()
    d = derinlik(hucreler, deniz_hucreleri(sst))
    t = degiskenler(sst, d, kiyi_hucreleri(sst, mask, d))
    t.to_csv(OUT, index=False, encoding="utf-8")
    print(f"{OUT.name}: {len(t)} satır, kıyı hücresi {int(t[t.kiyi == 1][['lat', 'lon']].drop_duplicates().shape[0])}")
    print("Boş değer oranı (%):")
    print((100 * bos_raporu(t)).round(2).to_string())


if __name__ == "__main__":
    main()
