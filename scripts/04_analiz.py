"""Ön çalışma analizi: yayılım cephesi, kış sıcaklığı ile ilişki ve basit dağılım modeli.

Girdiler: data/temiz_kayitlar.csv, data/sicaklik_degiskenleri.csv (05_degiskenler.py üretir),
          data/kara_maskesi.npz
Çıktılar: sekiller/*.png (Türkçe), sekiller/en/*.png (aynı şekiller, İngilizce yazıyla), data/sonuclar.json, data/yayilim_cephesi.csv

Hat sırası: 03_temizle → 05_degiskenler → 04_analiz → yayilim. Hızların bootstrap aralıkları ve
kırılma yılı (H-3, #13/#14) yavaş olduğu için yayilim.py'de hesaplanır (data/yayilim_belirsizlik.json);
bu program onları sonuclar.json'a yalnız girdi değişmediyse taşır (attach_h3), yoksa "bayat" yazar.
Sıcaklık ölçütlerinin karşılaştırması (H-4, #15) aynı düzenle olcutler.py'de (data/olcut_karsilastirma.json;
attach_h4). Tam hat: 03 → 05 → 04 → yayilim → olcutler.
"""
import hashlib
import importlib.util
import json
import re
import sys
from collections import namedtuple
from contextlib import contextmanager
from pathlib import Path

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.stats import linregress, mannwhitneyu, t as student_t
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ayarlar import DATA, FIG

KM_PER_DEG_LAT = 111.0
KM_PER_DEG_LON = 111.0 * np.cos(np.radians(36))
# Hız aralığı kuralı (veriye bakmadan yazıldı; docs/analiz-yontem-notu.md):
# başlangıç = ölçümün dayandığı hücre sayısının ilk kez MIN_CELLS'e ulaştığı yıl,
# bitiş = son tam yıl = en son kaydın yılı − 1 (veri o yıl içinde indirildi, o yıl eksik).
MIN_CELLS = 10
RANGE_STARTS = range(2011, 2017)  # karşılaştırma tablosu için makul başlangıçlar
MIN_RANGE_LEN = 6                 # tablodaki en kısa aralık (yıl sayısı)
TOP_K = 5                    # cephe = en kuzeydeki 5 hücrenin ortalama enlemi
AEGEAN_LON = (23.0, 27.5)    # Ege şeridi
COAST_KM = 25.0              # kıyı hücresi: karaya en fazla 25 km VE yeterli sığ alan (#89)
# Sığ alan ölçütü (#89; docs/analiz-kiyi-tanimi.md, "Ön kayıttan sapma"): hücrenin TOPLAMA ALANINDA
# (kayıtlarla aynı en-yakın-merkez kuralı, assign_cells) 0–SIG_SINIR_M m derinlikte en az SIG_NOKTA_MIN
# ETOPO deniz noktası olmalı; SST'li hücre merkezi içermeyen kapalı z < 0 bölgeleri (lagün, çukur) sayılmaz.
# İlk tanım (kendi karesinin %5'i, sig_pay_50m) karşılaştırma için tutuluyor.
SIG_SINIR_M = 50
SIG_NOKTA_MIN = 1
SIG_SUTUN = f"sig_nokta_{SIG_SINIR_M}m"  # 05_degiskenler.py üretir (data/sicaklik_degiskenleri.csv)
ILK_SIG_SUTUN, ILK_SIG_PAY_MIN = f"sig_pay_{SIG_SINIR_M}m", 0.05  # ilk tanım (ön kayıt), duyarlılık
RECENT = (2016, 2025)
EARLY = (1985, 1994)


# --- Girdiler ve hücre eşleme ---
def load_inputs(data_dir=DATA):
    rec = pd.read_csv(data_dir / "temiz_kayitlar.csv")
    path = data_dir / "sicaklik_degiskenleri.csv"
    if not path.exists():
        raise FileNotFoundError(f"{path} yok. Önce şunu çalıştırın: python scripts/05_degiskenler.py")
    degiskenler = pd.read_csv(path)
    mask = np.load(data_dir / "kara_maskesi.npz")
    return rec, degiskenler, mask


def cell_climate(degiskenler):
    """Hücre × yıl kış ve yaz (Ağustos) sıcaklığı; deniz hücresi listesi.

    Sıcaklıklar burada hesaplanmaz: tek tanım 05_degiskenler.py'de (kis_min, agustos_ort).
    Tabloda sığ alan ölçüleri (SIG_SUTUN, ILK_SIG_SUTUN) varsa hücre listesine eklenir; kıyı tanımı
    onları kullanır.
    """
    cell_year = (degiskenler[["yil", "lat", "lon", "kis_min", "agustos_ort"]]
                 .rename(columns={"kis_min": "kis", "agustos_ort": "yaz"})
                 .dropna().reset_index(drop=True))
    sea = cell_year[["lat", "lon"]].drop_duplicates().reset_index(drop=True)
    ek = [c for c in (SIG_SUTUN, ILK_SIG_SUTUN) if c in degiskenler]
    if ek:
        sea = sea.merge(degiskenler[["lat", "lon"] + ek].drop_duplicates(["lat", "lon"]),
                        on=["lat", "lon"], how="left")
    sea["cell"] = sea.index
    cell_year = cell_year.merge(sea, on=["lat", "lon"])
    return cell_year, sea


MAX_CELL_DIST = 0.3  # derece; kayıt ve ETOPO noktası en yakın hücre merkezine en fazla bu kadar uzak


def nearest_cell(sea, lat, lon, max_dist=MAX_CELL_DIST):
    """Her noktanın en yakın deniz hücresi merkezi ve max_dist'ten yakın olup olmadığı.

    Tek kural: kayıtlar (assign_cells) ve kıyı tanımındaki ETOPO noktaları (#89) bununla bağlanır.
    Eşit uzaklıkta seçimi arama ağacı (cKDTree) yapar. Döner: (hücre numaraları, yakın mı).
    """
    dist, idx = cKDTree(sea[["lat", "lon"]].values).query(np.c_[np.asarray(lat), np.asarray(lon)])
    return sea.cell.values[idx], dist < max_dist


def assign_cells(rec, sea, max_dist=MAX_CELL_DIST):
    """Her kaydı en yakın deniz hücresine (0.25 derece) bağlar; uzak kalanları atar."""
    cell, yakin = nearest_cell(sea, rec.lat.values, rec.lon.values, max_dist)
    rec = rec.copy()
    rec["cell"] = cell
    return rec[yakin].copy()


# --- 1. Yayılım cephesi ve hız ---
def top_k_lat(lats, k=TOP_K):
    """En kuzeydeki k hücrenin ortalama enlemi; k hücreden azsa boş."""
    return float(np.mean(np.sort(np.asarray(lats))[-k:])) if len(lats) >= k else np.nan


def spread_front(r, sea, start_year=2000, min_cells=5):
    """Yıllık cephe tablosu. Kayıt yoğunluğu ülkeden ülkeye çok değiştiği için cephe kayıtlar
    yerine işgal edilen hücreler üzerinden hesaplanır (o yıla kadar en az bir kayıt düşen hücre).

    Ana ölçümler (gerekçe: docs/analiz-yontem-notu.md):
    - kuzey_oncu: işgal edilmiş hücrelerin en kuzeydeki TOP_K'sının ortalama enlemi (öncü kenar)
    - kuzey_yerlesik: o yıla kadar en az iki ayrı yılda kaydı olan hücrelerin en kuzeydeki
      TOP_K'sının ortalama enlemi (tutunulmuş alanın kenarı)
    - ege_*: aynısı yalnız Ege şeridinde (AEGEAN_LON)
    Eski ölçüm kuzey_cephe (birikimli hücrelerin 95. yüzdelik enlemi) karşılaştırma için tutulur.
    """
    cells = r[["cell", "yil"]].drop_duplicates().merge(sea, on="cell")
    first_year = cells.groupby(["cell", "lat", "lon"]).yil.min().rename("ilk_yil").reset_index()
    out = []
    for y in range(start_year, int(r.yil.max()) + 1):
        cum = first_year[first_year.ilk_yil <= y]
        if len(cum) < min_cells:
            continue
        n_years = cells[cells.yil <= y].groupby("cell").yil.nunique()
        est = cum[cum.cell.isin(n_years[n_years >= 2].index)]
        aeg = cum[cum.lon.between(*AEGEAN_LON)]
        aeg_est = est[est.lon.between(*AEGEAN_LON)]
        out.append({"yil": y, "n": int((r.yil <= y).sum()),
                    "kuzey_cephe": cum.lat.quantile(0.95),
                    "bati_cephe": cum.lon.quantile(0.05),
                    "hucre": len(cum),
                    "kuzey_oncu": top_k_lat(cum.lat),
                    "yerlesik_hucre": len(est),
                    "kuzey_yerlesik": top_k_lat(est.lat),
                    "ege_hucre": len(aeg),
                    "ege_kuzey_p95": aeg.lat.quantile(0.95) if len(aeg) else np.nan,
                    "ege_kuzey_oncu": top_k_lat(aeg.lat),
                    "ege_yerlesik_hucre": len(aeg_est),
                    "ege_kuzey_yerlesik": top_k_lat(aeg_est.lat)})
    return pd.DataFrame(out)


def front_speed(front, col, years):
    """Cephe sütununun verilen yıl aralığında yıla göre doğrusal eğimi."""
    f = front[front.yil.between(*years)].dropna(subset=[col])
    return linregress(f.yil, f[col])


# Ölçüm adı -> (cephe sütunu, hücre sayısı sütunu)
MEASURES = {
    "kuzey_oncu": ("kuzey_oncu", "hucre"),
    "kuzey_yerlesik": ("kuzey_yerlesik", "yerlesik_hucre"),
    "ege_kuzey_oncu": ("ege_kuzey_oncu", "ege_hucre"),
    "ege_kuzey_yerlesik": ("ege_kuzey_yerlesik", "ege_yerlesik_hucre"),
    "eski_kuzey_p95": ("kuzey_cephe", "hucre"),
}


def speed_entry(front, col, years):
    lr = front_speed(front, col, years)
    return {"km_yil": round(lr.slope * KM_PER_DEG_LAT, 1), "r2": round(lr.rvalue ** 2, 2),
            "yillar": f"{years[0]}–{years[1]}"}, lr


def last_full_year(r):
    return int(r.yil.max()) - 1


def speed_window(front, count_col, last_full, min_cells=MIN_CELLS):
    """Önceden yazılmış kural: hücre sayısı ilk kez min_cells'e ulaştığı yıldan son tam yıla."""
    ok = front[front[count_col] >= min_cells]
    if ok.empty:
        raise ValueError(f"{count_col} hiçbir yılda {min_cells} hücreye ulaşmıyor")
    return int(ok.yil.min()), int(last_full)


def range_table(front, col, last_full):
    """Makul bütün aralıklarda hız (km/yıl): başlangıç RANGE_STARTS, bitiş son tam yıla dek (+ eksik yıl)."""
    out = {}
    for s in RANGE_STARTS:
        for e in range(s + MIN_RANGE_LEN - 1, last_full + 2):
            f = front[front.yil.between(s, e)].dropna(subset=[col])
            if len(f) >= 3:
                out[f"{s}–{e}"] = round(linregress(f.yil, f[col]).slope * KM_PER_DEG_LAT, 1)
    return out


def front_results(rec, sea):
    front = spread_front(rec, sea)
    last_full = last_full_year(rec)
    front["tam_yil"] = front.yil <= last_full
    res, fits = {"son_tam_yil": last_full}, {}
    for name, (col, count_col) in MEASURES.items():
        win = speed_window(front, count_col, last_full)
        res[f"{name}_hiz"], lr = speed_entry(front, col, win)
        fits[name] = (lr, win)
        res[f"{name}_son_enlem"] = round(float(front.loc[front.tam_yil, col].iloc[-1]), 2)
    res["hiz_araliklari"] = {name: range_table(front, MEASURES[name][0], last_full)
                             for name in ("kuzey_oncu", "kuzey_yerlesik", "eski_kuzey_p95")}
    res["isgal_edilen_hucre_ilk"] = f"{int(front.hucre.iloc[0])} ({int(front.yil.iloc[0])})"
    res["isgal_edilen_hucre_son"] = f"{int(front.hucre.iloc[-1])} ({int(front.yil.iloc[-1])})"
    res["bati_not"] = ("Batı cephesi 2019'da çalışma alanı sınırına (22°D) dayandı; batı hızı "
                       "ölçülmez (Karar 2). 2013–2019 ilerlemesi yalnız alt sınırdır.")
    # Duyarlılık: yalnızca gün/ay hassasiyetli tarihler (yalnızca yıl içeren derleme kayıtları hariç)
    precise = rec[rec.tarih_hassasiyeti.isin(["gun", "ay"])]
    front_p = spread_front(precise, sea)
    res["duyarlilik_kayit_sayisi"] = int(len(precise))
    for name in ("kuzey_oncu", "kuzey_yerlesik"):
        col, count_col = MEASURES[name]
        win = speed_window(front_p, count_col, last_full)
        res[f"duyarlilik_{name}_hiz"], _ = speed_entry(front_p, col, win)
    return res, front, fits


def aegean_profile(cell_year):
    """Ege'de (boylam 23-27) son dönem enleme göre kış sıcaklığı."""
    aeg = cell_year[cell_year.yil.between(*RECENT) & cell_year.lon.between(23, 27)]
    lat_profile = aeg.groupby("lat").kis.mean()
    return {f"{k:.2f}": round(v, 2) for k, v in lat_profile.loc[36:41].items()}


# --- 2. Isınma eğilimi ---
Trend = namedtuple("Trend", "slope intercept ci ols_ci r1 lag cov t_crit x_mean")


def nw_lag(n):
    """Newey–West gecikme sayısı için yaygın kural (veriye bakmaz): 4·(n/100)^(2/9), aşağı yuvarlanır."""
    return int(4 * (n / 100) ** (2 / 9))


def trend_ci(years, values, lag=None, level=0.95):
    """Yıla göre doğrusal eğilim ve Newey–West güven aralığı (gerekçe: docs/analiz-yontem-notu.md).

    Eğim düz regresyonunkiyle aynıdır; yalnız belirsizlik, ardışık yılların artıkları birbirine
    bağlı olabilir diye hesaplanır. Küçük örneklem için n/(n-2) düzeltmesi ve t dağılımı kullanılır.
    Yıllar ardışık ve sıralı olmalıdır. slope/ci yıl başınadır; r1 = artıkların bir yıllık bağımlılığı.
    """
    x, y = np.asarray(years, dtype=float), np.asarray(values, dtype=float)
    if np.any(np.diff(x) != 1):
        raise ValueError("eğilim için yıllar ardışık ve sıralı olmalı")
    n = len(x)
    lag = nw_lag(n) if lag is None else lag
    x_mean = x.mean()
    X = np.c_[np.ones(n), x - x_mean]  # ortalanmış yıl: kesişim = ortadaki yılın değeri
    lr = linregress(x, y)
    e = y - (lr.intercept + lr.slope * x)
    u = X * e[:, None]
    meat = u.T @ u
    for k in range(1, lag + 1):
        gamma = u[k:].T @ u[:-k]
        meat += (1 - k / (lag + 1)) * (gamma + gamma.T)  # Bartlett ağırlığı
    bread = np.linalg.inv(X.T @ X)
    cov = bread @ meat @ bread * n / (n - 2)
    t_crit = float(student_t.ppf(0.5 + level / 2, n - 2))

    def interval(se):
        return float(lr.slope - t_crit * se), float(lr.slope + t_crit * se)

    return Trend(float(lr.slope), float(lr.intercept), interval(np.sqrt(cov[1, 1])), interval(lr.stderr),
                 float(e[1:] @ e[:-1] / (e @ e)), lag, cov, t_crit, float(x_mean))


def trend_band(trend, years):
    """Eğilim çizgisi ve çizginin güven bandı (tek tek yılların dağılacağı aralık değil)."""
    x = np.asarray(years, dtype=float)
    X = np.c_[np.ones(len(x)), x - trend.x_mean]
    line = trend.intercept + trend.slope * x
    half = trend.t_crit * np.sqrt(np.einsum("ij,jk,ik->i", X, trend.cov, X))
    return line, line - half, line + half


def warming(cell_year):
    """Bölge ortalaması (deniz hücrelerinin eşit ağırlıklı ortalaması) kış ve Ağustos eğilimi."""
    reg = cell_year.groupby("yil")[["kis", "yaz"]].mean()
    return reg, trend_ci(reg.index, reg.kis), trend_ci(reg.index, reg.yaz)


def warming_results(reg, trend_k, trend_y):
    """sonuclar.json'a yazılan ısınma anahtarları (°C/10 yıl)."""
    res = {"isinma_yillari": f"{reg.index.min()}–{reg.index.max()}", "isinma_nw_gecikme": trend_k.lag}
    for name, tr in (("kis", trend_k), ("yaz", trend_y)):
        res[f"{name}_isinma_C_10yil"] = round(tr.slope * 10, 2)
        res[f"{name}_isinma_C_10yil_aralik95"] = [round(v * 10, 2) for v in tr.ci]
        res[f"{name}_isinma_C_10yil_duz_aralik95"] = [round(v * 10, 2) for v in tr.ols_ci]
        res[f"{name}_isinma_artik_bagimlilik"] = round(tr.r1, 2) + 0.0  # -0.0 yazılmasın
    return res


# --- 3. Termal niş ve eşik ---
def coast_distance_km(sea, mask):
    """Her deniz hücresinin merkezinden en yakın kara pikseline (kara maskesi, 0,05°) uzaklık, km."""
    lat_g, lon_g = np.meshgrid(mask["lats"], mask["lons"], indexing="ij")
    land = np.asarray(mask["grid"]) == 1

    def xy(lat, lon):  # 36°K'de düz izdüşüm; 30–41°K arasında 25 km'de hata < 2 km
        return np.c_[lat * KM_PER_DEG_LAT, lon * KM_PER_DEG_LON]

    d, _ = cKDTree(xy(lat_g[land], lon_g[land])).query(xy(sea.lat.values, sea.lon.values))
    return d


def coastal_cells(sea, mask, max_km=COAST_KM, sig_min=SIG_NOKTA_MIN, sig_col=SIG_SUTUN):
    """Kıyı hücreleri: karaya en fazla max_km uzaklıkta VE sig_col en az sig_min olan deniz hücreleri.

    Ana tanım (#89): sig_col = toplama alanındaki 0–50 m ETOPO noktası sayısı, sig_min = 1.
    Karşılaştırma: sig_min=None yalnız uzaklık (25 km); sig_col=ILK_SIG_SUTUN, sig_min=ILK_SIG_PAY_MIN
    ilk tanım (kendi karesinin %5'i).
    """
    keep = coast_distance_km(sea, mask) <= max_km
    if sig_min is not None:
        if sig_col not in sea:
            raise ValueError(f"{sig_col} yok: kıyı tanımı sığ alan ölçüsünü ister. Önce 05_degiskenler.py")
        keep &= (sea[sig_col].fillna(0) >= sig_min).values
    return set(sea.cell[keep])


def p05_threshold(values, n_boot=1000, seed=0):
    """5. yüzdelik, 0,5 °C'ye yuvarlanmış eşik ve hücreler yeniden örneklenerek %95 aralığı."""
    values = np.asarray(values)
    rng = np.random.default_rng(seed)
    boot = [np.quantile(rng.choice(values, len(values)), 0.05) for _ in range(n_boot)]
    p05 = float(np.quantile(values, 0.05))
    return p05, round(p05 * 2) / 2, (round(float(np.quantile(boot, 0.025)), 2),
                                     round(float(np.quantile(boot, 0.975)), 2))


def thermal_niche(rec, cell_year, coast):
    """Termal niş hücre düzeyinde ve yalnız kıyı hücreleriyle.
    Kayıtlı hücre: kayıt yıllarındaki kış sıcaklığının ortalaması (her hücre bir kez sayılır).
    Arka plan: son dönemdeki (RECENT) bütün kıyı hücrelerinin ortalama kış sıcaklığı.
    Eski kayıt düzeyi değerler (her kayıt ayrı, bütün deniz) karşılaştırma için 'eski_' önekiyle."""
    rec_t = rec.merge(cell_year[["yil", "cell", "kis", "yaz"]], on=["yil", "cell"], how="inner")
    bg_old = cell_year[cell_year.yil.between(*RECENT)]
    occ = (rec_t[["cell", "yil", "kis"]].drop_duplicates()
           .groupby("cell").kis.mean())
    occ = occ[occ.index.isin(coast)]
    bg = bg_old[bg_old.cell.isin(coast)].groupby("cell").kis.mean()
    p05, esik, ci = p05_threshold(occ.values)
    missing = rec[~rec.set_index(["yil", "cell"]).index.isin(
        cell_year.set_index(["yil", "cell"]).index)]
    res = {
        "sicakliksiz_kayit": int(len(missing)),
        "sicakliksiz_kayit_yillari": {str(k): int(v) for k, v in missing.yil.value_counts().sort_index().items()},
        "kiyi_kayitli_hucre": int(len(occ)),
        "kiyi_arkaplan_hucre": int(len(bg)),
        "hucre_kis_sst_p05": round(p05, 2),
        "hucre_kis_sst_p05_aralik95": list(ci),
        "hucre_kis_sst_medyan": round(float(occ.median()), 2),
        "arkaplan_kis_sst_medyan": round(float(bg.median()), 2),
        "mannwhitney_p": float(f"{mannwhitneyu(occ, bg).pvalue:.2e}"),
        "esik_C": esik,
        "eski_kayit_kis_sst_p05": round(rec_t.kis.quantile(0.05), 2),
        "eski_kayit_kis_sst_medyan": round(rec_t.kis.median(), 2),
        "eski_mannwhitney_p": float(f"{mannwhitneyu(rec_t.kis, bg_old.kis).pvalue:.2e}"),
        "eski_esik_C": round(rec_t.kis.quantile(0.05) * 2) / 2,
    }
    return res, occ, bg, esik


def front_cells_winter(rec, sea, cell_year, last_full, k=TOP_K):
    """Son tam yılda yerleşik cephenin (en kuzeydeki k yerleşik hücre) son dönem kış sıcaklığı."""
    cells = rec[rec.yil <= last_full][["cell", "yil"]].drop_duplicates()
    n_years = cells.groupby("cell").yil.nunique()
    est = sea[sea.cell.isin(n_years[n_years >= 2].index)].nlargest(k, "lat")
    w = cell_year[cell_year.yil.between(*RECENT) & cell_year.cell.isin(est.cell)].groupby("cell").kis.mean()
    return {"en_dusuk": round(float(w.min()), 2), "medyan": round(float(w.median()), 2),
            "en_yuksek": round(float(w.max()), 2)}


def warm_share(cell_year, period, esik):
    """Eşiğin üstündeki deniz alanı oranı."""
    p = cell_year[cell_year.yil.between(*period)].groupby("cell").kis.mean()
    return (p >= esik).mean()


# --- 4. Basit dağılım modeli ---
def model_table(rec, cell_year, coast=None):
    """Hücre bazında son dönem ortalama iklim ve var/arka plan etiketi; coast verilirse yalnız kıyı hücreleri."""
    cl = cell_year[cell_year.yil.between(*RECENT)].groupby(["cell", "lat", "lon"])[["kis", "yaz"]] \
        .mean().reset_index()
    cl["var"] = cl.cell.isin(rec[rec.yil.between(*RECENT)].cell).astype(int)
    if coast is not None:
        cl = cl[cl.cell.isin(coast)].reset_index(drop=True)
    return cl


def spatial_blocks(cl):
    """2 derecelik mekânsal blok numarası (çapraz doğrulamanın grupları)."""
    return (np.floor(cl.lat / 2) * 100 + np.floor(cl.lon / 2)).values


def _models(n_jobs=None):
    return {
        "lojistik": make_pipeline(StandardScaler(), LogisticRegression()),
        "rastgele_orman": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0,
                                                 n_jobs=n_jobs),
    }


# Rastgele blok bölümlemesi (#89): tekrar sayısı modele göre; tohum 0
RASTGELE_BOLUM_TEKRAR = {"lojistik": 300, "rastgele_orman": 100}
N_FOLDS = 5


def random_block_folds(groups, rng, k=N_FOLDS):
    """Blokları rastgele k bölüme dağıtır: aynı bloktaki hücreler hep aynı bölümde."""
    ug = np.unique(groups)
    f = dict(zip(ug, rng.permutation(len(ug)) % k))
    return np.array([f[g] for g in groups])


def model_auc_random(cl, tekrar=RASTGELE_BOLUM_TEKRAR, seed=0, n_jobs=-1):
    """AUC'nin blokların rastgele bölümlemelerine göre dağılımı (#89).

    Tek bir GroupKFold bölümlemesi AUC'yi çok oynatıyor (aynı veride 0,575 ile 0,726 arası). Bu yüzden
    bloklar her tekrarda rastgele 5 bölüme dağıtılır; her model kendi tohum-0 dizisini kullanır.
    Eğitimde ya da sınamada tek sınıf kalan bölüm atlanır. Ormanın n_jobs'u sonucu değiştirmez.
    Döner: auc_<model>_rastgele_bolum = {"ortanca", "aralik95", "tekrar"}.
    """
    X, y, g = cl[["kis", "yaz"]].values, cl["var"].values, spatial_blocks(cl)
    res = {}
    for name, mdl in _models(n_jobs).items():
        rng = np.random.default_rng(seed)
        ort = []
        for _ in range(tekrar[name]):
            fo = random_block_folds(g, rng)
            aucs = [roc_auc_score(y[fo == j], mdl.fit(X[fo != j], y[fo != j]).predict_proba(X[fo == j])[:, 1])
                    for j in range(N_FOLDS)
                    if len(set(y[fo == j])) == 2 and len(set(y[fo != j])) == 2]
            ort.append(np.mean(aucs))
        res[f"auc_{name}_rastgele_bolum"] = {
            "ortanca": round(float(np.median(ort)), 3),
            "aralik95": [round(float(v), 3) for v in np.percentile(ort, [2.5, 97.5])],
            "tekrar": int(tekrar[name])}
    return res


def model_auc(cl, prefix=""):
    X, y = cl[["kis", "yaz"]].values, cl["var"].values
    groups = spatial_blocks(cl)  # 2 derecelik mekânsal bloklar
    models = _models()
    res = {}
    for name, mdl in models.items():
        aucs = []
        for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
            if len(set(y[te])) < 2:
                continue
            mdl.fit(X[tr], y[tr])
            aucs.append(roc_auc_score(y[te], mdl.predict_proba(X[te])[:, 1]))
        res[f"{prefix}auc_{name}"] = round(float(np.mean(aucs)), 3)
    res[f"{prefix}model_hucre_sayisi"] = int(len(cl))
    res[f"{prefix}model_var_hucre"] = int(y.sum())
    return res


# --- Şekiller ---
# --- Şekil 2: cephe, hücre düzeyi bant, yıllık kayıt (#16) ---
BAND_FILE = "yayilim_bandi.csv"  # scripts/yayilim_bandi.py üretir (bootstrap burada yapılmaz)
# yayilim.ORMEF_IDS ile aynı (testle korunur); burada içe aktarılamaz, yayilim bu dosyayı yükler
ORMEF_IDS_FIG = ("8ce8e762-1ebd-4b8c-9b4b-3810e6b19b68", "e054ac7c-f865-4969-a38d-81f732b58565")
# Renk körlüğüne uygun (Okabe–Ito); siyah-beyazda işaret ve çizgi türüyle de ayrılır
FRONT_STYLE = {"kuzey_oncu": ("#D55E00", "o", "-", "Öncü kenar: kayıtlı hücrelerin en kuzeydeki 5'i",
                              "Leading edge: the 5 northernmost cells with records"),
               "kuzey_yerlesik": ("#0072B2", "s", "--",
                                  "Yerleşik kenar: ≥ 2 ayrı yılda kayıtlı hücrelerin en kuzeydeki 5'i",
                                  "Established edge: the 5 northernmost cells with records in ≥ 2 years")}


def load_front_band(rec, sea, data_dir=DATA):
    """Şekil 2'nin bandı; yalnız dosyanın girdi izi bugünkü girdiyle aynıysa (yoksa None, uyarı)."""
    path = data_dir / BAND_FILE
    if not path.exists():
        print(f"UYARI: {BAND_FILE} yok; Şekil 2 bantsız çizildi. Önce: python scripts/yayilim_bandi.py")
        return None
    band = pd.read_csv(path)
    if (band.girdi_izi.astype(str) != input_fingerprint(rec, sea)).any():
        print(f"UYARI: {BAND_FILE} bayat (girdi değişti); Şekil 2 bantsız çizildi. "
              "Önce: python scripts/yayilim_bandi.py")
        return None
    return band


DIL = "tr"  # şekil yazılarının dili; İngilizce şekiller `with ingilizce():` içinde çizilir


def D(tr, en):
    """Seçili dildeki yazı."""
    return en if DIL == "en" else tr


@contextmanager
def ingilizce():
    global DIL
    onceki, DIL = DIL, "en"
    try:
        yield
    finally:
        DIL = onceki


def virgul(fig):
    """Türkçe şekilde ondalık noktaları virgüle çevirir (eksen sayıları ve yazılar); 1.832 gibi binlik nokta
    kalır. İngilizce şekle dokunmaz."""
    if DIL == "en":
        return
    bicim = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    for ax in fig.axes:
        for eksen in (ax.xaxis, ax.yaxis):
            if isinstance(eksen.get_major_formatter(), matplotlib.ticker.ScalarFormatter):
                eksen.set_major_formatter(bicim)
    for y in fig.findobj(matplotlib.text.Text):
        y.set_text(re.sub(r"(\d)\.(\d{1,2})(?!\d)", r"\1,\2", y.get_text()))


def fig_front(rec, front, fits, band, fig_dir=FIG):
    """Üstte iki panel (öncü, yerleşik): yıllık cephe, eğim doğrusu ve doğrunun hücre düzeyi %95 bandı;
    altta yıllık kayıt sayısı (ORMEF ayrı). Bant: hücreler 1.000 kez yeniden örneklenip (tohum 0) her
    tekrarda uydurulan doğrunun yıl yıl 2,5–97,5. yüzdeliği; hız aralığıyla aynı çekilişler.
    Noktalardaki çubuklar: aynı tekrarlarda o yılın cephe enleminin %95 aralığı."""
    f = front[front.yil >= 2010]
    fig = plt.figure(figsize=(7.2, 8.2))
    gs = fig.add_gridspec(3, 1, height_ratios=[3, 3, 2], hspace=0.12)
    axes = [fig.add_subplot(gs[0])]
    axes += [fig.add_subplot(gs[1], sharex=axes[0]), fig.add_subplot(gs[2], sharex=axes[0])]
    incomplete = f.yil[~f.tam_yil].tolist()
    for ax, name in zip(axes[:2], FRONT_STYLE):
        color, marker, ls, *lab = FRONT_STYLE[name]
        col = MEASURES[name][0]
        lr, win = fits[name]
        b = band[band.olcum == name] if band is not None else None
        if b is not None:
            ax.fill_between(b.yil, b.dogru_alt, b.dogru_ust, color=color, alpha=0.18, lw=0,
                            label=D("Eğim doğrusunun %95 bandı (hücre düzeyi bootstrap)",
                                    "95% band of the trend line (cell-level bootstrap)"))
            ok = f[f.yil.isin(b.yil)].set_index("yil")
            bb = b.set_index("yil").loc[ok.index]
            ax.errorbar(ok.index, ok[col], yerr=[ok[col] - bb.cephe_alt, bb.cephe_ust - ok[col]],
                        fmt="none", ecolor=color, elinewidth=0.7, capsize=2, alpha=0.7)
            ar = f"{b.hiz_alt.iloc[0]:.1f}–{b.hiz_ust.iloc[0]:.1f}"
            sp = f"{b.hiz.iloc[0]:.1f} " + D(f"km/yıl (%95: {ar})", f"km/year (95%: {ar})")
        else:
            sp = f"{lr.slope * KM_PER_DEG_LAT:.1f} " + D("km/yıl (bant dosyası yok)", "km/year (no band file)")
        ax.plot(f.yil, f[col], marker=marker, ls=ls, ms=4, lw=1, color=color, label=D(*lab))
        xx = np.arange(win[0], win[1] + 1)
        ax.plot(xx, lr.intercept + lr.slope * xx, color="k", lw=1.1, ls="-.",
                label=D("Doğrusal eğim", "Linear trend") + f" {win[0]}–{win[1]}: {sp}")
        ax.plot(f.yil, f.kuzey_cephe, ":", lw=0.9, color="0.55", 
                label=D("Kayıtlı hücrelerin %95'i bunun güneyinde", "95% of cells with records lie south of this"))
        ax.set_ylabel(D("Enlem (°K)", "Latitude (°N)"))
        ax.grid(alpha=0.25)
        ax.legend(fontsize=6.8, loc="upper left", frameon=True, framealpha=0.9)
        ax.tick_params(labelbottom=False)
    axes[0].set_title(D("Kuzey yayılım cephesi ve yıllık kayıt sayısı", "Northern invasion front and records per year"),
                      fontsize=10)
    axes[0].text(0.99, 0.03, D("Çubuk: o yılın cephe enleminin %95 aralığı (aynı tekrarlar)",
                               "Bar: 95% interval of that year's front latitude (same resamples)"),
                 transform=axes[0].transAxes, ha="right", va="bottom", fontsize=6.5, color="0.3")
    axes[0].text(0.99, 0.11, D("2021 sonrası kayıt azaldı (alt panel). Öncünün düzlüğü duruş mu,\n"
                               "gözlem eksikliği mi: bu veriyle ayırt edilemedi.",
                               "Fewer records after 2021 (bottom panel). These data cannot tell whether\n"
                               "the flat leading edge is a real halt or a lack of observations."), transform=axes[0].transAxes,
                 ha="right", va="bottom", fontsize=6.6,
                 bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.6", lw=0.6))
    # Alt panel: yıllık kayıt (o yıl tarihli), ORMEF ve öbür kaynaklar
    years = np.arange(int(f.yil.min()), int(f.yil.max()) + 1)
    by = rec[rec.yil.between(years[0], years[-1])]
    orm = by[by.veri_seti.astype(str).isin(ORMEF_IDS_FIG)].groupby("yil").size().reindex(years, fill_value=0)
    oth = by[~by.veri_seti.astype(str).isin(ORMEF_IDS_FIG)].groupby("yil").size().reindex(years, fill_value=0)
    ax = axes[2]
    ax.bar(years, orm, width=0.75, color="0.35", label=D("ORMEF derlemesi", "ORMEF compilation"))
    ax.bar(years, oth, width=0.75, bottom=orm, color="white", edgecolor="0.2", hatch="///", lw=0.6,
           label=D("Öbür kaynaklar (iNaturalist, GBIF, OBIS, literatür)",
                   "Other sources (iNaturalist, GBIF, OBIS, literature)"))
    ax.set_ylabel(D("Kayıt sayısı\n(o yıl, adet)", "Records\n(that year)"))
    ax.set_xlabel(D("Yıl", "Year"))
    ax.legend(fontsize=6.8, loc="upper left")
    ax.grid(alpha=0.25, axis="y")
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(2))
    ax.text(2023, ax.get_ylim()[1] * 0.9, D("ORMEF'in kapsamı\n2021–2022'de bitiyor", "ORMEF coverage\nends in 2021–2022"),
            fontsize=6.6,
            va="top", ha="center", color="0.25")
    for ax in axes:
        for y in incomplete:
            ax.axvspan(y - 0.5, y + 0.5, color="0.9", zorder=0)
    if incomplete:
        axes[2].text(incomplete[0], axes[2].get_ylim()[1] * 0.5, D("eksik yıl,\nhıza girmez", "partial year,\nnot in the rate"), rotation=90,
                     ha="center", va="center", fontsize=6.2, color="0.35")
    fig.subplots_adjust(left=0.11, right=0.98, top=0.95, bottom=0.07)
    virgul(fig)
    fig.savefig(fig_dir / "2_yayilim_cephesi.png")
    plt.close(fig)


# --- Şekil 6: kış minimumu ve "o yıla kadar ulaşmış olma" olasılığı (#16; veri #15) ---
OLCUT_FILE = "olcut_karsilastirma.json"  # scripts/olcutler.py üretir
GUVENILMEZ_ORAN = 0.05  # yıl yıl eşikte geçersiz ya da tanımsız tekrar oranı bunu geçerse aralık güvenilmez


def fig_threshold(data_dir=DATA, fig_dir=FIG):
    """Üst panel: ana modelin eğrisi P = 1 / (1 + exp(−b1·(x − eşik))) (ölçüt merkezlendiği için eşik ve
    eğim eğriyi belirler) ve 0,5 noktasının 2°'lik blok bootstrap %95 aralığı. Alt panel: yıl yıl eşik
    (sonradan eklenen denetim). Bootstrap burada yapılmaz; sayılar olcut_karsilastirma.json'dan."""
    path = data_dir / OLCUT_FILE
    if not path.exists():
        print(f"UYARI: {OLCUT_FILE} yok; Şekil 6 çizilmedi. Önce: python scripts/olcutler.py")
        return False
    d = json.loads(path.read_text(encoding="utf-8"))
    ana = d["tanimlar"]["ana"]
    m, h = ana["modeller"]["kis_min"], ana["hedefler"]
    esik, (lo, hi), b1 = m["esik"], h["kis_min_blok_aralik_95"], m["b1"]
    fig, axes = plt.subplots(2, 1, figsize=(7, 7), gridspec_kw={"height_ratios": [3, 2.4], "hspace": 0.42})
    ax = axes[0]
    x = np.linspace(12, 21, 400)
    ax.axvspan(lo, hi, color="#0072B2", alpha=0.15, lw=0,
               label=D(f"0,5 noktasının %95 aralığı: {lo:.2f}–{hi:.2f} °C (2°'lik blok bootstrap)",
                       f"95% interval of the 0.5 point: {lo:.2f}–{hi:.2f} °C (2° block bootstrap)"))
    ax.plot(x, 1 / (1 + np.exp(-b1 * (x - esik))), color="#0072B2", lw=1.8,
            label=D("Lojistik regresyon, kıyı hücresi × yıl", "Logistic regression, coastal cell × year")
            + f" ({ana['yil_araligi'][0]}–{ana['yil_araligi'][1]})")
    ax.axvline(esik, color="k", ls="--", lw=1, label=D("Olasılık 0,5", "Probability 0.5") + f": {esik:.2f} °C")
    ax.axhline(0.5, color="0.6", ls=":", lw=0.8)
    ax.set_xlim(x[0], x[-1]); ax.set_ylim(0, 1)
    ax.set_xlabel(D("Kış minimum deniz yüzeyi sıcaklığı (°C)", "Winter minimum sea surface temperature (°C)"))
    ax.set_ylabel(D("Tür o yıla kadar hücreye\nulaşmış olma olasılığı",
                    "Probability that the species\nhas reached the cell by that year"))
    ax.set_title(D("Kış sıcaklığı ve yayılım: o yıla kadar ulaşmış olma olasılığı",
                   "Winter temperature and spread: probability of having been reached by that year"), fontsize=9.5)
    ax.legend(fontsize=6.8, loc="upper left", framealpha=0.95)
    ax.grid(alpha=0.25)
    ax.text(0.99, 0.04, D("0,5 noktası: ulaşılmış olma olasılığının yarıyı geçtiği sıcaklık; dayanma sınırı değildir.\n"
                             "Kayıtlı hücrelerin alt ucu (14,5 °C) ayrı bir ölçüdür.",
                             "0.5 point: temperature at which the probability passes one half; not a tolerance limit.\n"
                             "The lower end of cells with records (14.5 °C) is a separate measure."),
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.6,
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.6", lw=0.6))
    # Alt panel: yıl yıl eşik
    ax = axes[1]
    yy = d["sonradan_eklenen_denetimler"]["yil_yil_kis_min_esigi"]
    first = True
    for y in range(2015, ana["yil_araligi"][1] + 1):
        v = yy.get(str(y), {})
        if v.get("esik") is None:
            continue
        bad = (not v.get("gecerli", False) or v.get("gecersiz_tekrar_orani", 1) > GUVENILMEZ_ORAN
               or v.get("tanimsiz_orani", 1) > GUVENILMEZ_ORAN)
        ar = v.get("blok_aralik_95")
        if ar:
            ax.plot([y, y], ar, color="0.55" if bad else "k", lw=1.0, ls=":" if bad else "-")
        ax.plot(y, v["esik"], marker="o", ms=5, mfc="white" if bad else "k", mec="k",
                ls="none", label=(D("Aralık güvenilmez (geçersiz ya da tanımsız tekrar > %5)",
                                    "Interval unreliable (invalid or undefined resamples > 5%)")
                                  if bad and first else None))
        first = first and not bad
    ax.plot([], [], "ko-", ms=5, lw=1, label=D("O yılın 0,5 noktası ve %95 blok bootstrap aralığı",
                                                    "That year's 0.5 point and 95% block bootstrap interval"))
    ax.axhline(esik, color="#0072B2", ls="--", lw=1, label=D("Bütün yıllar birlikte", "All years together") + f": {esik:.2f} °C")
    ax.set_xlabel(D("Yıl", "Year")); ax.set_ylabel(D("Olasılık 0,5 noktası (°C)", "Probability 0.5 point (°C)"))
    ax.set_title(D("Yıl yıl 0,5 noktası (ek kontrol; baştaki planda yoktu)",
                   "0.5 point year by year (extra check; not in the original plan)"), fontsize=9)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
    ax.legend(fontsize=6.6, loc="lower left", framealpha=0.95)
    ax.grid(alpha=0.25)
    fig.subplots_adjust(left=0.13, right=0.98, top=0.95, bottom=0.08)
    virgul(fig)
    fig.savefig(fig_dir / "6_esik.png")
    plt.close(fig)
    return True


def make_figures(rec, mask, front, fits, occ, bg, esik, cell_year, reg, trend_k, trend_y, fig_dir=FIG,
                 band=None):
    fig_dir.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "font.size": 9})
    lats, lons, grid = mask["lats"], mask["lons"], mask["grid"]
    ext = [lons.min(), lons.max(), lats.min(), lats.max()]

    def basemap(ax):
        ax.imshow(np.where(grid == 1, 1, np.nan), origin="lower", extent=ext,
                  cmap="Greys", vmin=0, vmax=3, aspect="auto")
        ax.set_facecolor("#e8f1f8")
        ax.set_xlim(ext[:2]); ax.set_ylim(ext[2:])
        ax.set_xlabel(D("Boylam (°D)", "Longitude (°E)")); ax.set_ylabel(D("Enlem (°K)", "Latitude (°N)"))

    # Şekil 1: kayıtlar yıla göre
    fig, ax = plt.subplots(figsize=(7, 5))
    basemap(ax)
    r = rec.sort_values("yil")
    sc = ax.scatter(r.lon, r.lat, c=r.yil.clip(lower=2005), s=6, cmap="plasma", alpha=0.8)
    fig.colorbar(sc, ax=ax, label=D("Gözlem yılı (2005 ve öncesi birleşik)", "Year of observation (2005 and earlier combined)"),
                 ticks=range(2005, int(r.yil.max()) + 1, 5))
    ax.set_title(D(f"Doğu Akdeniz'de aslan balığı: analize giren {len(rec):,} kayıt".replace(",", "."),
                   f"Lionfish in the Eastern Mediterranean: {len(rec):,} records used in the analysis"))
    fig.tight_layout(); virgul(fig); fig.savefig(fig_dir / "1_kayit_haritasi.png"); plt.close(fig)

    # Şekil 2: kuzey cephesi (batı paneli Karar 2 ile kaldırıldı); ayrıntı fig_front'ta
    fig_front(rec, front, fits, band, fig_dir)

    # Şekil 6: eşik eğrisi (#15'in sonuçlarından)
    fig_threshold(fig_dir=fig_dir)

    # Şekil 3: termal niş
    fig, ax = plt.subplots(figsize=(5.5, 3.2))
    bins = np.arange(12, 21.5, 0.25)
    ax.hist(bg, bins=bins, density=True, alpha=0.5,
            label=D(f"Kıyı hücreleri, {RECENT[0]}–{RECENT[1]} ortalaması", f"Coastal cells, {RECENT[0]}–{RECENT[1]} mean")
            + f" (n = {len(bg)})")
    ax.hist(occ, bins=bins, density=True, alpha=0.6,
            label=D("Kayıtlı kıyı hücreleri, kayıt yıllarında", "Coastal cells with records, in record years")
            + f" (n = {len(occ)})")
    ax.axvline(esik, color="#c33", ls="--", 
               label=D("Kayıtlı hücrelerin ~%95'i bundan ılık", "~95% of cells with records are milder than") + f": {esik} °C")
    ax.set_xlabel(D("Kış minimum deniz yüzeyi sıcaklığı (°C)", "Winter minimum sea surface temperature (°C)")); ax.set_ylabel(D("Yoğunluk", "Density"))
    ax.legend(fontsize=7); fig.tight_layout(); virgul(fig); fig.savefig(fig_dir / "3_termal_nis.png"); plt.close(fig)

    # Şekil 4: eşik izoterminin kayması
    fig, ax = plt.subplots(figsize=(7, 5))
    basemap(ax)
    for period, color in [(EARLY, "#3a6ea5"), (RECENT, "#c33")]:
        p = cell_year[cell_year.yil.between(*period)].groupby(["lat", "lon"]).kis.mean().unstack()
        ax.contour(p.columns, p.index, p.values, levels=[esik], colors=color, linewidths=1.6)
        ax.plot([], [], color=color, label=f"{esik} °C " + D("kış izotermi", "winter isotherm") + f", {period[0]}–{period[1]}")
    ax.scatter(rec.lon, rec.lat, s=3, color="k", alpha=0.3, label=D("Kayıtlar", "Records"))
    ax.legend(loc="lower left", fontsize=7)
    ax.set_title(D("Kış sıcaklığı eşiğinin kuzeye kayması", "Northward shift of the winter temperature threshold"))
    fig.tight_layout(); virgul(fig); fig.savefig(fig_dir / "4_izoterm_kaymasi.png"); plt.close(fig)

    # Şekil 5: bölgesel ısınma (kış ve Ağustos ayrı panelde; aynı eksende eğilim bandı seçilemiyor)
    fig, axes = plt.subplots(2, 1, figsize=(6, 4.8), sharex=True)
    for ax, col, tr, color, lab in [(axes[0], "kis", trend_k, "#1f6fb2", D("Kış minimumu (Şubat–Mart)", "Winter minimum (February–March)")),
                                    (axes[1], "yaz", trend_y, "#c33", D("Ağustos", "August"))]:
        line, low, high = trend_band(tr, reg.index)
        ax.fill_between(reg.index, low, high, color=color, alpha=0.2, lw=0, label=D("Eğilimin %95 güven bandı", "95% confidence band of the trend"))
        ax.plot(reg.index, reg[col], "o-", ms=3, lw=0.8, color=color, alpha=0.7, label=D("Bölge ortalaması", "Regional mean"))
        ax.plot(reg.index, line, color="k", lw=1.2, label=D("Eğilim çizgisi", "Trend line"))
        ax.set_title(f"{lab}: +{tr.slope * 10:.2f} °C / 10 " + D("yıl (%95 güven aralığı", "years (95% confidence interval")
                     + f" {tr.ci[0] * 10:.2f} – {tr.ci[1] * 10:.2f})", fontsize=8.5)
        ax.set_ylabel(D("Sıcaklık (°C)", "Temperature (°C)")); ax.grid(alpha=0.25)
    axes[0].legend(fontsize=7, loc="upper left")
    axes[1].set_xlabel(D("Yıl", "Year"))
    fig.tight_layout(); virgul(fig); fig.savefig(fig_dir / "5_isinma.png"); plt.close(fig)


def filter_records(rec, include_before_first=False):
    """Karar 1: elle_inceleme == "hata" her analizden çıkar (konum_kaba kalır).
    Karar 3: ilk_kayittan_once ana analizde dışarıda; karşılaştırma için include_before_first=True."""
    keep = rec.elle_inceleme.fillna("").ne("hata")
    if not include_before_first:
        keep &= ~rec.ilk_kayittan_once.astype(bool)
    return rec[keep].copy()


def analyze(rec, cell_year, sea, coast):
    """Kayıtlara bağlı bütün sonuçlar (cephe, hız, niş, eşik, model)."""
    res, front, fits = front_results(rec, sea)
    res["analiz_kayit_sayisi"] = int(len(rec))
    res["cephe_hucreleri_kis_sst"] = front_cells_winter(rec, sea, cell_year, res["son_tam_yil"])
    niche, occ, bg, esik = thermal_niche(rec, cell_year, coast)
    res.update(niche)
    res["esik_ustu_alan_erken"] = round(warm_share(cell_year, EARLY, esik) * 100, 1)
    res["esik_ustu_alan_son"] = round(warm_share(cell_year, RECENT, esik) * 100, 1)
    res.update(model_auc(model_table(rec, cell_year, coast)))
    res.update(model_auc(model_table(rec, cell_year), prefix="eski_"))
    return res, (front, fits, occ, bg, esik)


# İşaretli kayıtlarla yapılan ikinci çalıştırmadan sonuclar.json'a yazılan anahtarlar
COMPARE_KEYS = ["analiz_kayit_sayisi", "kuzey_oncu_hiz", "kuzey_yerlesik_hiz", "kuzey_oncu_son_enlem",
                "kuzey_yerlesik_son_enlem", "eski_kuzey_p95_hiz", "hucre_kis_sst_p05", "esik_C",
                "auc_lojistik", "auc_rastgele_orman"]


# --- H-3: yayilim.py'nin sonuçlarını sonuclar.json'a taşıma ---
H3_FILE = "yayilim_belirsizlik.json"
H3_KEY = "h3_hiz_araliklari"
KIRILMA_KEY = "kirilma_yili"


def input_fingerprint(rec, sea):
    """H-3 hesabının girdisinin izi: analize giren kayıtların hücre × yıl × veri seti tablosu, hücre
    koordinatları ve cephe/hız kuralının sabitleri. Bunlardan biri değişirse iz değişir."""
    t = (rec[["cell", "yil", "veri_seti"]].astype({"veri_seti": str}).drop_duplicates()
         .merge(sea[["cell", "lat", "lon"]], on="cell").sort_values(["cell", "yil", "veri_seti"]))
    # satır sonu sabit: iz Windows'ta ve Linux'ta (CI) aynı çıksın
    key = t.to_csv(index=False, lineterminator="\n") + f"|TOP_K={TOP_K}|MIN_CELLS={MIN_CELLS}|son_yil={int(rec.yil.max())}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def h3_keys(bel):
    """yayilim_belirsizlik.json'dan sonuclar.json'a giden kısa özet (H-3 ölçütü ve #14)."""
    hiz = {"tekrar": bel["tekrar"], "tohum": bel["tohum"], "girdi_izi": bel["girdi_izi"],
           "kaynak": f"data/{H3_FILE} (scripts/yayilim.py)"}
    for n, w in bel["pencere"].items():
        hc, vs = bel["hucre"][n], bel["veri_seti"][n]
        hiz[n] = {"km_yil": bel["nokta_km_yil"][n], "yillar": w,
                  "aralik95_hucre": hc["aralik95"], "aralik95_veri_seti": vs["aralik95"],
                  "dusen_tekrar_hucre": hc["dusen"], "dusen_tekrar_veri_seti": vs["dusen"]}
    kir = {}
    for n, k in bel["kirilma"].items():
        kir[n] = {"yil": k["kirilma"], "aralik95": k["aralik95"], "davies_p": k["davies_p"],
                  "p_permutasyon": k["p_permutasyon"]}
        if "permutasyon_gucu" in k:
            kir[n]["permutasyon_gucu_durus"] = k["permutasyon_gucu"]["durus_gercek_artislarla"]
    return {H3_KEY: hiz, KIRILMA_KEY: kir}


def attach_h3(res, rec, sea, data_dir=DATA):
    """H-3 anahtarlarını res'e ekler; yalnız yayilim.py aynı girdiyle çalışmışsa (iz eşleşirse).
    Eşleşmezse ya da dosya yoksa sayı yazılmaz, durum "bayat"/"eksik" olur ve uyarı basılır."""
    path, iz = data_dir / H3_FILE, input_fingerprint(rec, sea)
    bel = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if bel is not None and bel.get("girdi_izi") == iz:
        res.update(h3_keys(bel))
        res[H3_KEY]["durum"] = "güncel"
        return True
    res[H3_KEY] = {"durum": "eksik" if bel is None else "bayat", "girdi_izi": iz}
    res[KIRILMA_KEY] = None
    print(f"UYARI: {H3_KEY} {res[H3_KEY]['durum']}: girdi değişti ya da yayilim.py çalışmadı. "
          "Şunu çalıştırın: python scripts/yayilim.py")
    return False


# --- H-4: olcutler.py'nin sonuçlarını sonuclar.json'a taşıma ---
H4_FILE = "olcut_karsilastirma.json"
H4_KEY = "h4_olcut_karsilastirmasi"
H4_SONRADAN_KEY = "h4_yil_yil_esik_sonradan"
H4_ESIK_NOTU = ("Olasılığın 0,5'i geçtiği kış minimumu (2013–2025 havuzlanmış); dayanma sınırı değil. "
                "Kayıtlı hücrelerin 5. yüzdeliğinden gelen 14,5 °C'lik eşik (esik_C) başka bir ölçü.")
_OLCUTLER = None


def olcutler_modulu():
    """scripts/olcutler.py (girdi izi ve kıyı kümeleri orada tanımlı; yalnız gerektiğinde yüklenir)."""
    global _OLCUTLER
    if _OLCUTLER is None:
        spec = importlib.util.spec_from_file_location("olcutler", Path(__file__).resolve().parent / "olcutler.py")
        _OLCUTLER = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_OLCUTLER)
    return _OLCUTLER


def h4_keys(oc):
    """olcut_karsilastirma.json'dan sonuclar.json'a giden kısa özet (H-4 ve H1)."""
    ana, hed = oc["tanimlar"]["ana"], oc["tanimlar"]["ana"]["hedefler"]
    blok = ana["bootstrap_blok_2_derece"]
    sec = hed["secilen_olcut"]
    ozet = {
        "kaynak": f"data/{H4_FILE} (scripts/olcutler.py)", "yontem": oc["yontem"],
        "girdi_izi": oc["girdi_izi"], "tekrar": oc["bootstrap_tekrar"], "tohum": oc["tohum"],
        "kiyi_hucre": ana["kiyi_hucre_sayisi"], "satir": ana["satir"], "yil_araligi": ana["yil_araligi"],
        "karsilastirilan_olcut_sayisi": len(oc["olcutler"]),
        "karar": ana["karar"], "secilen_olcut": sec, "secim_nedeni": hed["secim_nedeni"],
        "ikinci_olcut": ana["siralama"][1], "ilk_iki_delta_aic": ana["ilk_iki_delta_aic"],
        "delta_aic": {m: v["delta_aic"] for m, v in ana["modeller"].items()},
        "blok_secilen_en_iyi_orani": blok["en_iyi_olcut_orani"][sec],
        "kis_minus_yillik_delta_aic": ana["h1_kis_vs_yillik"]["delta_aic"],
        "kis_minus_yillik_blok_ge2_orani": blok["kis_minus_yillik"]["ge2_orani"],
        "esik_kis_min_C": hed["kis_min_esik"], "esik_blok_aralik95": hed["kis_min_blok_aralik_95"],
        "esik_hucre_aralik95": ana["bootstrap_hucre"]["esik"]["kis_min"]["aralik_95"],
        "esik_notu": H4_ESIK_NOTU,
        "h4_olcut_sayisi_hedefi": "tuttu" if len(oc["olcutler"]) >= 3 else "tutmadı",
        "h4_esik_hedefi": hed["h4_esik_hedefi"],
        "h1_kis_yillik_ortalamadan_iyi": ana["h1_kis_vs_yillik"]["sonuc"],
        "h1_izoterm_15_15_5": hed["h1_izoterm_15_15_5"],
        "kiyi_tanimina_duyarli": oc["tanima_duyarli"],
    }
    son = oc["sonradan_eklenen_denetimler"]
    sonradan = {
        "not": son["not"],
        "yillar": {y: {"esik_C": v["esik"], "blok_aralik95": v.get("blok_aralik_95"),
                       "bant_15_15_5": v.get("bant_15_15_5"), "gecerli": v.get("gecerli")} for y, v in son["yil_yil_kis_min_esigi"].items()},
        "levant_uzakligi": {k: {"karar": son["levant_uzakligi"][k]["karar"],
                                "en_iyi": son["levant_uzakligi"][k]["en_iyi"],
                                "kis_minus_yillik_delta_aic": son["levant_uzakligi"][k]["kis_minus_yillik"]}
                            for k in ("uzaklik", "uzaklik_yil")},
    }
    return {H4_KEY: ozet, H4_SONRADAN_KEY: sonradan}


def attach_h4(res, rec, degiskenler, sea, kiyi, data_dir=DATA):
    """H-4 anahtarlarını res'e ekler; yalnız olcutler.py aynı girdiyle çalışmışsa (iz eşleşirse).
    kiyi: olcutler.kiyi_kumeleri(sea, mask). Eşleşmezse sayı yazılmaz, durum "bayat"/"eksik" olur."""
    path = data_dir / H4_FILE
    iz = olcutler_modulu().girdi_izi(rec, degiskenler, sea, kiyi)
    oc = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if oc is not None and oc.get("girdi_izi") == iz:
        res.update(h4_keys(oc))
        res[H4_KEY]["durum"] = "güncel"
        return True
    res[H4_KEY] = {"durum": "eksik" if oc is None else "bayat", "girdi_izi": iz}
    res[H4_SONRADAN_KEY] = None
    print(f"UYARI: {H4_KEY} {res[H4_KEY]['durum']}: girdi değişti ya da olcutler.py çalışmadı. "
          "Şunu çalıştırın: python scripts/olcutler.py")
    return False


def main():
    rec_all, degiskenler, mask = load_inputs()
    cell_year, sea = cell_climate(degiskenler)
    n_in = len(rec_all)
    rec_all = assign_cells(rec_all, sea)
    rec = filter_records(rec_all)

    res = {
        "girdi_kayit_sayisi": int(n_in),
        "hucreye_baglanamayan_kayit": int(n_in - len(rec_all)),
        "cikarilan_hata_kaydi": int((rec_all.elle_inceleme == "hata").sum()),
        "cikarilan_ilk_kayittan_once": int(rec_all.ilk_kayittan_once.astype(bool).sum()),
        "konum_kaba_kayit_dahil": int((rec.elle_inceleme == "konum_kaba").sum()),
    }
    coast = coastal_cells(sea, mask)
    res["kiyi_hucre_sayisi"] = len(coast)
    res["deniz_hucre_sayisi"] = int(len(sea))
    main_res, (front, fits, occ, bg, esik) = analyze(rec, cell_year, sea, coast)
    main_res.update(model_auc_random(model_table(rec, cell_year, coast)))
    res.update(main_res)
    alt_res, _ = analyze(filter_records(rec_all, include_before_first=True), cell_year, sea, coast)
    res["ilk_kayittan_once_dahil"] = {k: alt_res[k] for k in COMPARE_KEYS}

    res["ege_enlem_kis_sst"] = aegean_profile(cell_year)
    reg, trend_k, trend_y = warming(cell_year)
    res.update(warming_results(reg, trend_k, trend_y))

    cizim = (rec, mask, front, fits, occ, bg, esik, cell_year, reg, trend_k, trend_y)
    band = load_front_band(rec, sea)
    make_figures(*cizim, band=band)
    with ingilizce():
        make_figures(*cizim, fig_dir=FIG / "en", band=band)
    front.round(4).to_csv(DATA / "yayilim_cephesi.csv", index=False)
    attach_h3(res, rec, sea)
    attach_h4(res, rec, degiskenler, sea, olcutler_modulu().kiyi_kumeleri(sea, mask))
    (DATA / "sonuclar.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if res["hucreye_baglanamayan_kayit"]:
        print(f"UYARI: {res['hucreye_baglanamayan_kayit']} kayıt hiçbir deniz hücresine 0,3°'den "
              "yakın değil; analize girmedi.")
    if res["sicakliksiz_kayit"]:
        print(f"UYARI: {res['sicakliksiz_kayit']} kaydın yılı için sıcaklık yok; termal analize "
              f"girmedi (yıllar: {res['sicakliksiz_kayit_yillari']}).")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows'ta yönlendirilmiş çıktıda kodlama hatası vermesin
    main()
