"""Isınma senaryoları: +0,5 ve +1,0 °C (#20, #22; H-6).

Tasarım: docs/analiz-model.md §5 (senaryo sonucuna bakılmadan yazıldı ve itildi, commit b178c5b).
Model: ikinci denemenin rastgele ormanı (§3), bugünkü iklimle eğitilir; yalnız tahmin edilen hücreler ısıtılır.
Her kıyı hücresi kendi bloğunu görmemiş modelden tahmin alır (§4'teki 200 bölümleme, tohum 0).
Eşik: her bölümde eğitim hücrelerinde TSS'yi en büyük yapan değer. Hücre uygun = bölümlemelerin en az yarısında.
GA: model hücrelerinin 2°'lik blokları geri koyarak yeniden örneklenir (200 tekrar, tohum 0).
Girdiler: data/raw/sst.csv, data/sicaklik_degiskenleri.csv, data/kara_maskesi.npz, data/ek_degiskenler.csv,
          data/arka_plan_hucre.csv, data/arka_plan.csv, data/olcut_karsilastirma.json, data/uygunluk_hucre.csv
Çıktılar: data/senaryo_hucre.csv, data/senaryo_tekrarlar.csv, data/senaryo_sonuclari.json,
          sekiller/8_senaryo_05.png, sekiller/9_senaryo_10.png
"""
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import joblib
from joblib import Parallel, delayed
from matplotlib.lines import Line2D
from scipy import ndimage
from scipy.spatial import cKDTree

from ayarlar import DATA, FIG, RAW

_HERE = Path(__file__).resolve().parent


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, _HERE / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


md = _yukle("model", "model.py")
d05 = _yukle("degiskenler05", "05_degiskenler.py")
analiz = md.analiz

ISINMA = {"bugun": 0.0, "isinma_05": 0.5, "isinma_10": 1.0}
SENARYOLAR = ["isinma_05", "isinma_10"]
TEKRAR = md.TEKRAR            # 200 bölümleme (nokta tahmini) ve 200 bootstrap tekrarı
TOHUM = md.TOHUM              # 0
SICAK = ["kis_min", "agustos_ort"]
MODEL_KUR = {"rastgele_orman": md._orman, "lojistik": md._lojistik}

# --- Türkiye kara pikselleri (§5): 0,05°'lik maskenin ana kara parçasında Suriye sınırının (35,92°K)
# kuzeyi ve Meriç ağzının (26,05°D) doğusu; ayrıca maskede ayrı parça görünen Türk kara parçaları.
ANAKARA_NOKTASI = (39.0, 30.0)  # İç Anadolu; ana kara parçasını bulmak için
SURIYE_SINIRI_LAT = 35.92
MERIC_LON = 26.05
TURK_PARCALARI = {  # parçanın içindeki bir nokta (enlem, boylam)
    "Gökçeada": (40.155, 25.84), "Gelibolu güneyi": (40.28, 26.41), "Cunda (Alibey)": (39.33, 26.63),
    "Karaburun ucu": (38.54, 26.47), "Datça batı": (36.68, 27.47), "Datça doğu": (36.73, 27.63),
    "İstanbul (Avrupa yakası) 1": (41.01, 28.76), "İstanbul (Avrupa yakası) 2": (41.02, 28.50),
}
PIKSEL = 0.05
YARIM_HUCRE = 0.125
KM = analiz.KM_PER_DEG_LAT  # 111


# --- Isınma ---
def isit(sst, delta, donem=md.DONEM):
    """Aylık seriye, dönemin her ayına delta ekler (diğer yıllar aynı kalır)."""
    s = sst.copy()
    sec = s.yil.between(*donem)
    s.loc[sec, "sst"] = s.loc[sec, "sst"] + delta
    return s


def isinmis_degiskenler(sst, degiskenler, delta):
    """Isınmış aylık seriden kis_min ve agustos_ort'u 05_degiskenler'in işlevleriyle yeniden hesaplar.

    Döner: sicaklik_degiskenleri.csv biçiminde tablo (yil, lat, lon, kis_min, agustos_ort, sig_nokta_50m).
    """
    s = isit(sst, delta)
    kis, _ = d05.kis_minimumu(s)
    t = kis[d05.ANAHTAR + ["kis_min"]].merge(d05.agustos_ortalamasi(s), on=d05.ANAHTAR, how="outer")
    return t.merge(degiskenler[d05.ANAHTAR + ["sig_nokta_50m"]], on=d05.ANAHTAR, how="left")


# --- Türkiye kıyısı ---
def _piksel_xy(lat, lon):
    return np.c_[np.asarray(lat) * analiz.KM_PER_DEG_LAT, np.asarray(lon) * analiz.KM_PER_DEG_LON]


def turkiye_kara(mask, parcalar=TURK_PARCALARI):
    """Türkiye kara pikselleri (bool ızgara) ve tanımda kullanılan parçaların piksel sayısı."""
    lats, lons, grid = np.asarray(mask["lats"]), np.asarray(mask["lons"]), np.asarray(mask["grid"]) == 1
    lab, _ = ndimage.label(grid)
    lat_g, lon_g = np.meshgrid(lats, lons, indexing="ij")
    ii, jj = np.where(grid)
    agac = cKDTree(np.c_[lats[ii], lons[jj]])

    def parca(nokta):
        _, k = agac.query(nokta)
        return lab[ii[k], jj[k]]

    ana = parca(ANAKARA_NOKTASI)
    tr = (lab == ana) & (lat_g >= SURIYE_SINIRI_LAT) & (lon_g >= MERIC_LON)
    say = {"anakara": int(tr.sum())}
    for ad, nokta in parcalar.items():
        k = parca(nokta)
        if k == ana:
            raise ValueError(f"{ad}: nokta ana kara parçasına düştü")
        tr |= lab == k
        say[ad] = int((lab == k).sum())
    return tr, say


def turkiye_kiyi_hucreleri(sea_kiyi, mask, tr_kara):
    """Kıyı hücresi Türkiye'ye aittir: en yakın kara pikseli (coast_distance_km'deki arama) Türkiye'nin ise."""
    lats, lons, grid = np.asarray(mask["lats"]), np.asarray(mask["lons"]), np.asarray(mask["grid"]) == 1
    ii, jj = np.where(grid)
    _, k = cKDTree(_piksel_xy(lats[ii], lons[jj])).query(_piksel_xy(sea_kiyi.lat.values, sea_kiyi.lon.values))
    return tr_kara[ii[k], jj[k]]


def kiyi_kenarlari(lats, lons, kara, tr_kara):
    """Bir Türkiye kara pikseli ile bir deniz pikseli arasındaki kenarlar: orta nokta ve uzunluk (km)."""
    lats, lons = np.asarray(lats), np.asarray(lons)
    deniz = ~kara
    parcalar = []
    # doğu–batı komşuluk: kenar kuzey–güney uzanır, boyu 0,05° enlem
    a = (tr_kara[:, :-1] & deniz[:, 1:]) | (deniz[:, :-1] & tr_kara[:, 1:])
    i, j = np.where(a)
    parcalar.append(pd.DataFrame({"lat": lats[i], "lon": (lons[j] + lons[j + 1]) / 2,
                                  "km": PIKSEL * KM}))
    # kuzey–güney komşuluk: kenar doğu–batı uzanır, boyu 0,05° boylam × cos(enlem)
    b = (tr_kara[:-1, :] & deniz[1:, :]) | (deniz[:-1, :] & tr_kara[1:, :])
    i, j = np.where(b)
    orta = (lats[i] + lats[i + 1]) / 2
    parcalar.append(pd.DataFrame({"lat": orta, "lon": lons[j], "km": PIKSEL * KM * np.cos(np.radians(orta))}))
    return pd.concat(parcalar, ignore_index=True)


def kabalastir(lats, lons, kara, tr_kara):
    """Maskeyi 2 × 2 piksellik bloklarla 0,10°'ye kabalaştırır: blok, piksellerin en az yarısı karaysa kara;
    kara blok, kara piksellerinin en az yarısı Türkiye'ninse Türkiye."""
    n, m = (kara.shape[0] // 2) * 2, (kara.shape[1] // 2) * 2
    k = kara[:n, :m].reshape(n // 2, 2, m // 2, 2).sum(axis=(1, 3))
    t = tr_kara[:n, :m].reshape(n // 2, 2, m // 2, 2).sum(axis=(1, 3))
    kara2 = k >= 2
    tr2 = kara2 & (2 * t >= k)
    la = np.asarray(lats)[:n].reshape(-1, 2).mean(axis=1)
    lo = np.asarray(lons)[:m].reshape(-1, 2).mean(axis=1)
    return la, lo, kara2, tr2


def hucre_kiyi_km(tr_hucre, kenar, max_dist=analiz.MAX_CELL_DIST):
    """Her kenarı ortasına en yakın Türkiye kıyı hücresine bağlar (nearest_cell, 0,3°). Döner: (km dizisi, uzak km)."""
    cell, yakin = analiz.nearest_cell(tr_hucre, kenar.lat.values, kenar.lon.values, max_dist)
    km = pd.Series(kenar.km.values[yakin]).groupby(cell[yakin]).sum()
    return tr_hucre.cell.map(km).fillna(0.0).values, float(kenar.km.values[~yakin].sum())


def hucre_deniz_km2(hucre, lats, lons, kara):
    """Hücrenin 0,25°'lik karesindeki deniz piksellerinin alanı (km²)."""
    lat_g, lon_g = np.meshgrid(np.asarray(lats), np.asarray(lons), indexing="ij")
    alan = (PIKSEL * KM) ** 2 * np.cos(np.radians(lat_g))
    out = []
    for la, lo in zip(hucre.lat.values, hucre.lon.values):
        kare = (np.abs(lat_g - la) < YARIM_HUCRE) & (np.abs(lon_g - lo) < YARIM_HUCRE) & ~kara
        out.append(float(alan[kare].sum()))
    return np.array(out)


# --- Tahmin ---
def bolum_tahmini(X_iklim, t_blok, tr_X, tr_y, tr_blok, fold_of_blok, kur):
    """Bir bölümleme: her bölümde model, o bölüm dışındaki eğitim satırlarıyla bugünkü iklimde kurulur;
    o bölümdeki bütün hücreler her iklimde tahmin edilir. Eşik eğitimde TSS'yi en büyük yapan değer.

    X_iklim: {iklim: (hücre × değişken) dizi}. Döner: ({iklim: tahmin}, eşik) — hücre başına, atlanan bölümde NaN.
    """
    f_t = np.array([fold_of_blok[b] for b in t_blok])
    f_tr = np.array([fold_of_blok[b] for b in tr_blok])
    out = {k: np.full(len(t_blok), np.nan) for k in X_iklim}
    esik = np.full(len(t_blok), np.nan)
    for j in range(md.N_FOLDS):
        sec = f_tr != j
        if not md._iki_sinif(tr_y[sec]):
            continue
        m = kur().fit(tr_X[sec], tr_y[sec])
        hucre = f_t == j
        esik[hucre] = md.tss_esigi(tr_y[sec], m.predict_proba(tr_X[sec])[:, 1])
        if hucre.any():
            for k, X in X_iklim.items():
                out[k][hucre] = m.predict_proba(X[hucre])[:, 1]
    return out, esik


def bolumlemeler(bloklar, tekrar=TEKRAR, seed=TOHUM):
    """model.py / yokluk.py ile aynı dizi: aynı tohum, aynı bloklar → aynı bölümlemeler."""
    rng = np.random.default_rng(seed)
    return [dict(zip(bloklar, rng.permutation(len(bloklar)) % md.N_FOLDS)) for _ in range(tekrar)]


def bootstrap_cekimleri(model_bloklari, t_bloklari, tekrar=TEKRAR, seed=TOHUM):
    """Her tekrar: model bloklarından geri koyarak çekim, sonra bütün blokların rastgele bölümlemesi."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(tekrar):
        cekim = rng.choice(model_bloklari, size=len(model_bloklari), replace=True)
        out.append((cekim, dict(zip(t_bloklari, rng.permutation(len(t_bloklari)) % md.N_FOLDS))))
    return out


def bootstrap_satirlari(ana_blok, cekim):
    """Çekilen her blok için o bloğun satır numaraları (iki kez çekilen blok iki kez)."""
    return np.concatenate([np.flatnonzero(ana_blok == b) for b in cekim])


def _tek_bootstrap(X_iklim, t_blok, ana_X, ana_y, ana_blok, cekim, folds, kurlar):
    idx = bootstrap_satirlari(ana_blok, cekim)
    return {ad: bolum_tahmini(X_iklim, t_blok, ana_X[idx], ana_y[idx], ana_blok[idx], folds, kur)
            for ad, kur in kurlar.items()}


def _tek_bolumleme(X_iklim, t_blok, ana_X, ana_y, ana_blok, folds, kurlar):
    return {ad: bolum_tahmini(X_iklim, t_blok, ana_X, ana_y, ana_blok, folds, kur) for ad, kur in kurlar.items()}


# --- Sayım ---
def uygun_payi(P, E):
    """Hücre başına, tahmin alınan bölümlemelerde tahminin eşiğe eşit ya da üstünde olduğu pay."""
    gecerli = np.isfinite(P) & np.isfinite(E)
    return np.where(gecerli, P >= E, False).sum(axis=0) / np.maximum(gecerli.sum(axis=0), 1)


def olcu(uygun, km, km2, sec):
    """Uygun hücrelerin (sec içinde) kıyı km'si, alanı ve sayısı."""
    u = uygun & sec
    return {"km": float(km[u].sum()), "km2": float(km2[u].sum()), "hucre": int(u.sum())}


def senaryo_olculeri(uygun, km, km2, kapsamlar):
    """uygun: {iklim: bool dizi}. Döner: {kapsam: {iklim: ölçü, yeni_<s>: ölçü, kayip_<s>: ölçü}}."""
    out = {}
    for kap, sec in kapsamlar.items():
        e = {ik: olcu(uygun[ik], km, km2, sec) for ik in ISINMA}
        for s in SENARYOLAR:
            e[f"yeni_{s}"] = olcu(uygun[s] & ~uygun["bugun"], km, km2, sec)
            e[f"kayip_{s}"] = olcu(uygun["bugun"] & ~uygun[s], km, km2, sec)
        out[kap] = e
    return out


def _yuvarla(d):
    if isinstance(d, dict):
        return {k: _yuvarla(v) for k, v in d.items()}
    if isinstance(d, float):
        return round(d, 1)
    return d


def ga(degerler):
    v = np.asarray(degerler, dtype=float)
    return [round(float(x), 1) for x in np.percentile(v, [2.5, 97.5])]


# --- Ana akış ---
def hazirla():
    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    ek = pd.read_csv(DATA / "ek_degiskenler.csv")[["lat", "lon", "tuzluluk", "log_klorofil"]]
    hx = md.hucre_degiskenleri(degiskenler, sea).merge(ek, on=["lat", "lon"], how="left")
    hucre, nokta = pd.read_csv(DATA / "arka_plan_hucre.csv"), pd.read_csv(DATA / "arka_plan.csv")
    secilen, _ = md.degisken_sec(hucre[["cell"]].merge(hx, on="cell"))
    t, ana, _ = md.tablolar(hucre, hx, nokta, degiskenler=secilen)
    sst = pd.read_csv(RAW / "sst.csv")
    X_iklim, hx_iklim = {}, {}
    for ik, delta in ISINMA.items():
        h = md.hucre_degiskenleri(isinmis_degiskenler(sst, degiskenler, delta), sea).merge(
            ek, on=["lat", "lon"], how="left")
        h = t[["cell"]].merge(h, on="cell", how="left")
        hx_iklim[ik] = h
        X_iklim[ik] = h[secilen].values
    return dict(mask=mask, sea=sea, t=t, ana=ana, secilen=secilen, X_iklim=X_iklim, hx_iklim=hx_iklim)


def main():
    v = hazirla()
    t, ana, secilen, X_iklim, mask = v["t"], v["ana"], v["secilen"], v["X_iklim"], v["mask"]
    # Yeniden hesaplanan bugünkü değişkenler model.py'ninkiyle aynı olmalı; ısınma tam delta kadar
    bugun = t[secilen].values
    assert np.allclose(X_iklim["bugun"], bugun, atol=1e-9), "yeniden hesaplanan bugünkü değişkenler farklı"
    for ik, d in ISINMA.items():
        fark = X_iklim[ik] - bugun
        for c in secilen:
            j = secilen.index(c)
            assert np.allclose(fark[:, j], d if c in SICAK else 0.0, atol=1e-9), (ik, c)

    # Türkiye kıyısı
    lats, lons = np.asarray(mask["lats"]), np.asarray(mask["lons"])
    kara = np.asarray(mask["grid"]) == 1
    tr_kara, parca = turkiye_kara(mask)
    t = t.copy()
    t["turkiye"] = turkiye_kiyi_hucreleri(t, mask, tr_kara)
    t["marmara"] = md.marmara_mi(t.lat, t.lon)
    tr_h = t[t.turkiye].reset_index(drop=True)
    kenar = kiyi_kenarlari(lats, lons, kara, tr_kara)
    km_tr, uzak_km = hucre_kiyi_km(tr_h, kenar)
    t["kiyi_km"] = 0.0
    t.loc[t.turkiye, "kiyi_km"] = km_tr
    t["deniz_km2"] = 0.0
    t.loc[t.turkiye, "deniz_km2"] = hucre_deniz_km2(tr_h, lats, lons, kara)
    la2, lo2, kara2, tr2 = kabalastir(lats, lons, kara, tr_kara)
    kaba_km = float(kiyi_kenarlari(la2, lo2, kara2, tr2).km.sum() * 2)  # kenar boyu 0,10°: 2 × 0,05°
    km, km2 = t.kiyi_km.values, t.deniz_km2.values
    kapsamlar = {"turkiye": t.turkiye.values, "turkiye_marmarasiz": (t.turkiye & ~t.marmara).values}
    toplam_km = {k: float(km[s].sum()) for k, s in kapsamlar.items()}

    # Nokta tahmini: 200 bölümleme (§4 ile aynı)
    ana_X, ana_y, ana_blok = ana[secilen].values, ana["var"].values, ana.blok.values
    t_blok, bloklar = t.blok.values, np.unique(t.blok)
    folds = bolumlemeler(bloklar)
    cekimler = bootstrap_cekimleri(np.unique(ana_blok), bloklar)
    # Uzun hesap (~40 dk): SENARYO_ONBELLEK bir dosya yolu ise ham tahminler oraya yazılır / oradan okunur
    ob = os.environ.get("SENARYO_ONBELLEK")
    if ob and Path(ob).exists():
        sonuc, bs = joblib.load(ob)
    else:
        t0 = time.time()
        sonuc = Parallel(n_jobs=md.N_IS)(delayed(_tek_bolumleme)(X_iklim, t_blok, ana_X, ana_y, ana_blok, f,
                                                                 MODEL_KUR) for f in folds)
        bs = Parallel(n_jobs=md.N_IS)(delayed(_tek_bootstrap)(X_iklim, t_blok, ana_X, ana_y, ana_blok, c, f,
                                                              MODEL_KUR) for c, f in cekimler)
        print(f"Tahminler {time.time() - t0:.0f} sn")
        if ob:
            joblib.dump((sonuc, bs), ob)
    satir, harita = [], {}
    for ad in MODEL_KUR:
        P = {ik: np.vstack([r[ad][0][ik] for r in sonuc]) for ik in ISINMA}
        E = np.vstack([r[ad][1] for r in sonuc])
        pay = {ik: uygun_payi(P[ik], E) for ik in ISINMA}
        uygun = {ik: pay[ik] >= 0.5 for ik in ISINMA}
        harita[ad] = {"ortanca": {ik: np.nanmedian(P[ik], axis=0) for ik in ISINMA}, "pay": pay, "uygun": uygun,
                      "tahmin_sayisi": np.isfinite(P["bugun"]).sum(axis=0)}
        for i in range(len(folds)):
            u = {ik: P[ik][i] >= E[i] for ik in ISINMA}
            for kap, e in senaryo_olculeri(u, km, km2, kapsamlar).items():
                for k, o in e.items():
                    satir.append({"kaynak": "bolumleme", "tekrar": i, "model": ad, "kapsam": kap, "olcu": k, **o})
    # Bugünkü orman ortancası §4'ün uygunluğuyla aynı olmalı
    u4 = pd.read_csv(DATA / "uygunluk_hucre.csv")
    kontrol = t[["lat", "lon"]].assign(u=harita["rastgele_orman"]["ortanca"]["bugun"]).merge(u4, on=["lat", "lon"])
    assert len(kontrol) == len(t) and np.allclose(kontrol.u, kontrol.uygunluk, atol=1e-4), "§4 ile farklı"

    # Bootstrap (mekânsal blok)
    atilan = {ad: 0 for ad in MODEL_KUR}
    for i, r in enumerate(bs):
        for ad in MODEL_KUR:
            P, E = r[ad]
            if np.isnan(E).any():
                atilan[ad] += 1
                continue
            u = {ik: P[ik] >= E for ik in ISINMA}
            for kap, e in senaryo_olculeri(u, km, km2, kapsamlar).items():
                for k, o in e.items():
                    satir.append({"kaynak": "bootstrap", "tekrar": i, "model": ad, "kapsam": kap, "olcu": k, **o})
    tek = pd.DataFrame(satir)

    # Eğitim aralığı dışı (255 model hücresinin bugünkü en büyük değeri)
    enb = ana[SICAK].max()
    aralik = {}
    for s in SENARYOLAR:
        h = v["hx_iklim"][s]
        disari = {c: (h[c] > enb[c]).values for c in SICAK}
        her = disari["kis_min"] | disari["agustos_ort"]
        t[f"aralik_disi_{s}"] = her.astype(int)
        aralik[s] = {kap: {"kis_min": int((disari["kis_min"] & sec).sum()),
                           "agustos_ort": int((disari["agustos_ort"] & sec).sum()),
                           "herhangi": int((her & sec).sum()), "hucre": int(sec.sum())}
                     for kap, sec in {**kapsamlar, "butun_kiyi": np.ones(len(t), bool)}.items()}
    # Yalnız kış eşiği (model yok)
    oc = json.loads((DATA / "olcut_karsilastirma.json").read_text(encoding="utf-8"))["tanimlar"]["ana"]["hedefler"]
    esikler = {"esik": oc["kis_min_esik"], "alt": oc["kis_min_blok_aralik_95"][0],
               "ust": oc["kis_min_blok_aralik_95"][1]}
    kis = {ik: v["hx_iklim"][ik]["kis_min"].values for ik in ISINMA}
    esik_sonuc = {ad: {**senaryo_olculeri({ik: kis[ik] >= e for ik in ISINMA}, km, km2, kapsamlar)}
                  for ad, e in esikler.items()}

    # Özet
    res = {"tasarim": "docs/analiz-model.md §5 (commit b178c5b)", "degiskenler": secilen,
           "bolumleme": len(folds), "bootstrap_tekrar": len(cekimler), "bootstrap_atilan": atilan, "tohum": TOHUM,
           "turkiye": {"kiyi_hucresi": int(t.turkiye.sum()), "marmara_hucresi": int((t.turkiye & t.marmara).sum()),
                       "kiyi_km_005": round(toplam_km["turkiye"], 1),
                       "kiyi_km_005_marmarasiz": round(toplam_km["turkiye_marmarasiz"], 1),
                       "kiyi_km_010_kaba_maske": round(kaba_km, 1),
                       "hucreye_baglanmayan_km": round(uzak_km, 1),
                       "deniz_km2": round(float(km2[t.turkiye.values].sum()), 1), "kara_parcalari_piksel": parca},
           "egitim_en_buyuk": {c: round(float(enb[c]), 3) for c in SICAK}, "aralik_disi": aralik,
           "yalniz_kis_esigi": {ad: {"esik_C": e, **_yuvarla(esik_sonuc[ad])} for ad, e in esikler.items()}}
    for ad in MODEL_KUR:
        nokta = senaryo_olculeri(harita[ad]["uygun"], km, km2, kapsamlar)
        e = {}
        for kap in kapsamlar:
            e[kap] = {}
            for k, o in nokta[kap].items():
                b = tek[(tek.kaynak == "bootstrap") & (tek.model == ad) & (tek.kapsam == kap) & (tek.olcu == k)]
                e[kap][k] = {"km": round(o["km"], 1), "km_ga95": ga(b.km), "km2": round(o["km2"], 1),
                             "km2_ga95": ga(b.km2), "hucre": o["hucre"],
                             "yuzde_kiyi": round(100 * o["km"] / toplam_km[kap], 1),
                             "yuzde_kiyi_ga95": [round(100 * x / toplam_km[kap], 1) for x in ga(b.km)]}
        res[ad] = e

    # Hücre tablosu
    for ad, kisa in (("rastgele_orman", "orman"), ("lojistik", "lojistik")):
        for ik in ISINMA:
            if ad == "rastgele_orman":
                t[f"{kisa}_uygunluk_{ik}"] = harita[ad]["ortanca"][ik].round(4)
                t[f"{kisa}_uygun_pay_{ik}"] = harita[ad]["pay"][ik].round(3)
            t[f"{kisa}_uygun_{ik}"] = harita[ad]["uygun"][ik].astype(int)
    for ik in ISINMA:
        t[f"kis_min_{ik}"] = v["hx_iklim"][ik]["kis_min"].round(3).values
    t["turkiye"], t["marmara"] = t.turkiye.astype(int), t.marmara.astype(int)
    t["kiyi_km"], t["deniz_km2"] = t.kiyi_km.round(2), t.deniz_km2.round(1)
    sut = (["lat", "lon", "var", "turkiye", "marmara", "kiyi_km", "deniz_km2"]
           + [c for c in t.columns if c.startswith(("orman_", "lojistik_", "kis_min_", "aralik_disi_"))])
    t[sut].to_csv(DATA / "senaryo_hucre.csv", index=False)
    tek[["kaynak", "model", "kapsam", "olcu", "tekrar", "km", "km2", "hucre"]].round(2).to_csv(
        DATA / "senaryo_tekrarlar.csv", index=False)
    (DATA / "senaryo_sonuclari.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    for s, dosya in (("isinma_05", "8_senaryo_05.png"), ("isinma_10", "9_senaryo_10.png")):
        sekil(t, mask, tr_kara, s, res, FIG / dosya)
        with analiz.ingilizce():
            sekil(t, mask, tr_kara, s, res, FIG / "en" / dosya)
    print(json.dumps({k: res[k] for k in ("turkiye", "aralik_disi", "rastgele_orman", "lojistik",
                                          "yalniz_kis_esigi", "bootstrap_atilan")}, indent=1, ensure_ascii=False))


# --- Şekiller 8 ve 9 (İngilizceleri sekiller/en/) ---
D = analiz.D
ETIKET = {"isinma_05": "+0,5 °C", "isinma_10": "+1,0 °C"}


def _sayi(x):
    return D(f"{x:,.0f}".replace(",", "."), f"{x:,.0f}")


def sekil(t, mask, tr_kara, s, res, yol):
    """Senaryo haritası: renk = ormanın blok dışı uygunluğu (ortanca, 0–1, iki şekilde aynı ölçek);
    yeni uygun Türkiye hücreleri siyah çerçeveli, uygunluğunu kaybedenler çarpıyla."""
    yol.parent.mkdir(exist_ok=True)
    etiket = D(ETIKET[s], ETIKET[s].replace(",", "."))
    plt.rcParams.update({"figure.dpi": 150, "font.size": 9})
    lats, lons, grid = np.asarray(mask["lats"]), np.asarray(mask["lons"]), np.asarray(mask["grid"])
    ext = [lons.min(), lons.max(), lats.min(), lats.max()]
    fig, ax = plt.subplots(figsize=(7.6, 6.0))
    ax.imshow(np.where(grid == 1, 1, np.nan), origin="lower", extent=ext, cmap="Greys", vmin=0, vmax=3,
              aspect="auto")
    ax.imshow(np.where(tr_kara, 1, np.nan), origin="lower", extent=ext, cmap="Greys", vmin=0, vmax=2.2,
              aspect="auto")
    ax.set_facecolor("#e8f1f8")
    ax.set_xlim(ext[:2]); ax.set_ylim(ext[2:])
    ax.set_xlabel(D("Boylam (°D)", "Longitude (°E)")); ax.set_ylabel(D("Enlem (°K)", "Latitude (°N)"))
    sc = ax.scatter(t.lon, t.lat, c=t[f"orman_uygunluk_{s}"], cmap="cividis", vmin=0, vmax=1, marker="s", s=22,
                    edgecolors="none")
    yeni = t[(t.turkiye == 1) & (t[f"orman_uygun_{s}"] == 1) & (t.orman_uygun_bugun == 0)]
    kayip = t[(t.turkiye == 1) & (t[f"orman_uygun_{s}"] == 0) & (t.orman_uygun_bugun == 1)]
    ax.scatter(yeni.lon, yeni.lat, marker="s", s=60, facecolors="none", edgecolors="#000000", linewidths=1.4)
    ax.scatter(kayip.lon, kayip.lat, marker="x", s=30, color="#ffffff", linewidths=1.4)
    fig.colorbar(sc, ax=ax, label=D("Uygunluk (blok dışı tahmin, 200 bölümlemede ortanca)",
                                    "Suitability (out-of-block prediction, median of 200 splits)"), shrink=0.8)
    e = res["rastgele_orman"]["turkiye"]
    tl = res["turkiye"]["kiyi_km_005"]
    ax.set_title(D(f"Isınma senaryosu {etiket}: modelin balığa uygun bulduğu kıyılar",
                   f"Warming scenario {etiket}: coasts the model finds suitable for the fish"), fontsize=10)
    elle = [Line2D([], [], marker="s", ls="", mfc="none", mec="k", mew=1.4, ms=8,
                   label=D("Türkiye'de yeni uygun hücre", "Newly suitable cell in Türkiye") + f" ({len(yeni)})"),
            Line2D([], [], marker="x", ls="", color="#ffffff", mew=1.4, ms=6,
                   markeredgecolor="#555555",
                   label=D("Türkiye'de uygunluğunu kaybeden", "No longer suitable in Türkiye") + f" ({len(kayip)})"),
            Line2D([], [], marker="s", ls="", color="#9a9a9a", ms=7, 
                   label=D("Türkiye karası (koyu gri)", "Land of Türkiye (dark grey)"))]
    ax.legend(handles=elle, loc="lower left", fontsize=7, framealpha=0.9)
    b, y = e["bugun"], e[s]
    yn = e[f"yeni_{s}"]
    kb, ky, kn = (f"{_sayi(k['km'])} km ({_sayi(k['km_ga95'][0])}–{_sayi(k['km_ga95'][1])})" for k in (b, y, yn))
    metin = D(f"Türkiye kıyısı (0,05° maskede {_sayi(tl)} km)\n"
              f"Uygun kıyı, bugün: {kb}\nUygun kıyı, {etiket}: {ky}\nYeni uygun: {kn}\n"
              "Parantez: %95 aralık (blok bootstrap).\n"
              "Tür yayılmasını tamamlamamış olabilir;\nuygun kıyı daha uzun olabilir.",
              f"Coast of Türkiye ({_sayi(tl)} km on the 0.05° mask)\n"
              f"Suitable coast, today: {kb}\nSuitable coast, {etiket}: {ky}\nNewly suitable: {kn}\n"
              "Brackets: 95% interval (block bootstrap).\n"
              "The species may not have finished spreading;\nthe suitable coast may be longer.")
    ax.text(0.99, 0.99, metin, transform=ax.transAxes, ha="right", va="top", fontsize=7,
            bbox=dict(boxstyle="round", fc="white", ec="#888888", alpha=0.92))
    fig.tight_layout()
    analiz.virgul(fig)
    fig.savefig(yol)
    plt.close(fig)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
