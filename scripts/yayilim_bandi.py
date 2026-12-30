"""Şekil 2'nin hücre düzeyi %95 bandı (#16).

yayilim.boot_cells ile aynı çekilişler (tohum 0, 1.000 tekrar, kopyalar ayrı hücre, yıl penceresi her
tekrarda kuralla) yeniden yapılır; her tekrarda iki şey saklanır:
- uydurulan doğrunun gözlenen penceredeki yıllarda aldığı değer (bant türü "dogru"),
- o yılın cephe enlemi (bant türü "cephe").
Her yıl için tekrarların 2,5 ve 97,5. yüzdeliği bandı verir. Her tekrarın hızı da hesaplanır; bunlar
yayilim.boot_cells'in hızlarıyla aynıdır (testle korunur), yani bant 44,6 (33,0–50,3) ve 45,2 (35,8–56,3)
ile aynı çekilişlerden gelir.

Hat sırası: 03_temizle → 05_degiskenler → yayilim_bandi → 04_analiz → yayilim.
04 bandı bu dosyadan okur (bootstrap'i kendisi yapmaz); dosyanın girdi izi uymazsa bandı çizmez.
Çıktı: data/yayilim_bandi.csv
"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import linregress

import yayilim
from ayarlar import DATA

analiz = yayilim.analiz
BAND_FILE = "yayilim_bandi.csv"


def cell_band(rec, sea, last_full, windows, n_boot=yayilim.N_BOOT, seed=yayilim.SEED):
    """Dönüş: hızlar (ölçüm -> dizi), doğru değerleri ve cephe enlemleri (ölçüm -> tekrar × yıl)."""
    rng = np.random.default_rng(seed)
    n_cells = rec.cell.nunique()
    years = {n: np.arange(windows[n][0], windows[n][1] + 1) for n in yayilim.NAMES}
    sp = {n: np.full(n_boot, np.nan) for n in yayilim.NAMES}
    line = {n: np.full((n_boot, len(years[n])), np.nan) for n in yayilim.NAMES}
    level = {n: np.full((n_boot, len(years[n])), np.nan) for n in yayilim.NAMES}
    for i in range(n_boot):
        r, s = yayilim.cell_resample(rec, sea, rng.integers(0, n_cells, n_cells))
        front = analiz.spread_front(r, s)
        if front.empty:
            continue
        for n in yayilim.NAMES:
            col, count_col = analiz.MEASURES[n]
            level[n][i] = front.set_index("yil")[col].reindex(years[n]).values
            try:
                win = analiz.speed_window(front, count_col, last_full)
            except ValueError:
                continue
            f = front[front.yil.between(*win)].dropna(subset=[col])
            if len(f) < 3:
                continue
            lr = linregress(f.yil, f[col])
            sp[n][i] = lr.slope * analiz.KM_PER_DEG_LAT
            line[n][i] = lr.intercept + lr.slope * years[n]
    return sp, line, level, years


def band_table(front, windows, sp, line, level, years, iz):
    rows = []
    for n in yayilim.NAMES:
        h_lo, h_hi = np.nanpercentile(sp[n], [2.5, 97.5])
        col = analiz.MEASURES[n][0]
        f = front[front.yil.between(*windows[n])]
        lr = linregress(f.yil, f[col])
        obs = front.set_index("yil")[col].reindex(years[n]).values
        q = {k: np.nanpercentile(v, [2.5, 50, 97.5], axis=0) for k, v in (("dogru", line[n]), ("cephe", level[n]))}
        for j, y in enumerate(years[n]):
            rows.append({"olcum": n, "yil": int(y),
                         "dogru": lr.intercept + lr.slope * y, "dogru_alt": q["dogru"][0, j],
                         "dogru_ortanca": q["dogru"][1, j], "dogru_ust": q["dogru"][2, j],
                         "cephe": obs[j], "cephe_alt": q["cephe"][0, j],
                         "cephe_ortanca": q["cephe"][1, j], "cephe_ust": q["cephe"][2, j],
                         "hiz": lr.slope * analiz.KM_PER_DEG_LAT, "hiz_alt": h_lo, "hiz_ust": h_hi,
                         "tekrar": yayilim.N_BOOT, "tohum": yayilim.SEED, "girdi_izi": iz})
    return pd.DataFrame(rows).round(4)


def main():
    rec_all, degiskenler, _ = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    rec = analiz.filter_records(analiz.assign_cells(rec_all, sea))
    front, last_full, windows, point = yayilim.observed(rec, sea)
    sp, line, level, years = cell_band(rec, sea, last_full, windows)
    tab = band_table(front, windows, sp, line, level, years, analiz.input_fingerprint(rec, sea))
    tab.to_csv(DATA / BAND_FILE, index=False)
    for n in yayilim.NAMES:
        lo, hi = np.nanpercentile(sp[n], [2.5, 97.5])
        print(f"{n}: {point[n]:.1f} km/yıl, hücre düzeyi %95 {lo:.1f}–{hi:.1f}")
    print(tab.to_string())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
