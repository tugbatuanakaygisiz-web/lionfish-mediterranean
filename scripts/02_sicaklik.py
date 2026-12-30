"""NOAA Coral Reef Watch CoralTemp v3.1 aylık deniz yüzeyi sıcaklığını (5 km, 1985-) indirir.

Her yılın 12 ayı, 0.25 derecelik ızgaraya seyreltilerek alınır. Kaynak: NOAA PIFSC OceanWatch
ERDDAP (`CRW_sst_v3_1_monthly`); coastwatch.pfeg.noaa.gov'dan alınan eski aylarla değerler birebir
aynıdır (bkz. docs/veri-kaynaklari.md).
İnen her ay data/raw/sst_aylik/ altında saklanır; yarıda kalan indirme kaldığı yerden sürer.
Çıktı: data/raw/sst.csv  (yil, ay, lat, lon, sst)
"""
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from ayarlar import LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, RAW

STRIDE = 5  # 0.05 x 5 = 0.25 derece
FIRST = (1985, 1)
LAST = (2026, 11)  # sabit: yeniden çalıştırınca aynı dosya çıksın (kaynakta 2026-12-25'te son tam ay)
BASE = "https://oceanwatch.pifsc.noaa.gov/erddap/griddap/CRW_sst_v3_1_monthly.csv"
# Kaynak ızgarasının hücre merkezleri; sınırlar ayarlar.py'den (kuzeyden güneye, batıdan doğuya)
LAT0, LAT1 = LAT_MAX + 0.025, LAT_MIN + 0.025
LON0, LON1 = LON_MIN + 0.025, LON_MAX + 0.025
WORKERS = 4  # sunucuya aynı anda en çok bu kadar istek


CACHE = RAW / "sst_aylik"


def fetch(url, tries=5):
    for i in range(tries):
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            return r.text
        except requests.RequestException:
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def months():
    return [(y, m) for y in range(FIRST[0], LAST[0] + 1) for m in range(1, 13)
            if FIRST <= (y, m) <= LAST]


def one(year, month):
    path = CACHE / f"{year}_{month:02d}.csv"
    if not path.exists():
        t = f"{year}-{month:02d}-28"  # ay sonu damgalı seri; en yakın damga aynı ayın sonu
        q = (f"?sea_surface_temperature[({t}):1:({t})]"
             f"[({LAT0}):{STRIDE}:({LAT1})][({LON0}):{STRIDE}:({LON1})]")
        text = fetch(BASE + q)
        part = path.with_suffix(".part")
        part.write_text(text, encoding="utf-8")
        part.replace(path)  # yarım dosya önbelleğe girmez
    df = pd.read_csv(path, skiprows=[1])
    if not str(df.time.iloc[0]).startswith(f"{year}-{month:02d}"):
        raise ValueError(f"{path.name}: beklenmeyen ay {df.time.iloc[0]}")
    df = df.rename(columns={"latitude": "lat", "longitude": "lon",
                            "sea_surface_temperature": "sst"})
    df["yil"], df["ay"] = year, month
    return df[["yil", "ay", "lat", "lon", "sst"]]


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as pool:
        parts = list(pool.map(lambda ym: one(*ym), months()))
    out = pd.concat(parts)
    out.to_csv(RAW / "sst.csv", index=False)
    print(f"SST: {len(out)} satır, {len(parts)} ay")


if __name__ == "__main__":
    main()
