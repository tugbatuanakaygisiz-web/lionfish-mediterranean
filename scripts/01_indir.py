"""GBIF ve OBIS'ten Doğu Akdeniz aslan balığı (Pterois miles) kayıtlarını indirir.

Çıktılar: data/raw/gbif.csv (GBIF resmi indirmesi, DOI 10.15468/dl.8yec2h), data/raw/obis.csv

Veri dondurulmuştur: data/raw/obis.csv varsa OBIS yeniden indirilmez (OBIS'te DOI yok,
her indirme farklı sonuç verebilir). Yeniden indirmek için: python scripts/01_indir.py --yeniden
"""
import csv
import sys
import zipfile

import pandas as pd
import requests

from ayarlar import LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, RAW

RAW.mkdir(parents=True, exist_ok=True)

# GBIF resmi indirmesi: Pterois miles, koordinatlı, POLYGON((22 30,37 30,37 41,22 41,22 30))
# Ayrıntı ve atıf: docs/veri-kaynaklari.md
GBIF_DOWNLOAD_KEY = "0019936-261023074918325"
GBIF_DOI = "10.15468/dl.8yec2h"
OBIS_SCIENTIFIC_NAME = "Pterois miles"


def gbif():
    """GBIF resmi indirmesini (DOI'li, Simple CSV) okur; ilk çalıştırmada zip'i indirir."""
    zip_yolu = RAW / f"gbif_{GBIF_DOWNLOAD_KEY}.zip"
    if not zip_yolu.exists():
        try:
            r = requests.get(
                f"https://api.gbif.org/v1/occurrence/download/request/{GBIF_DOWNLOAD_KEY}.zip",
                timeout=300,
            )
            r.raise_for_status()
            zip_yolu.write_bytes(r.content)
        except requests.RequestException as e:
            # GBIF zip'i 2027-04-30'da sunucudan siliyor; sonrası için repodaki kopya kullanılır
            if not (RAW / "gbif.csv").exists():
                raise
            print(f"UYARI: GBIF zip'i indirilemedi ({e}); repodaki data/raw/gbif.csv kullanılıyor "
                  f"(DOI {GBIF_DOI})")
            return
    with zipfile.ZipFile(zip_yolu) as z:
        with z.open(f"{GBIF_DOWNLOAD_KEY}.csv") as f:
            df = pd.read_csv(f, sep="	", quoting=csv.QUOTE_NONE, dtype=str)
    # Sütun adlarını önceki API çıktısıyla aynı tut; 03_temizle.py bunları bekliyor
    df = df.rename(columns={"gbifID": "key", "issue": "issues"})
    keep = ["key", "datasetKey", "decimalLatitude", "decimalLongitude", "eventDate",
            "year", "month", "basisOfRecord", "coordinateUncertaintyInMeters",
            "countryCode", "occurrenceStatus", "issues", "institutionCode", "recordedBy"]
    # Sırayı sabitle: aynı indirme her seferinde aynı dosyayı versin
    df = df[keep].sort_values("key", key=lambda k: k.astype("int64"), ignore_index=True)
    df.to_csv(RAW / "gbif.csv", index=False)
    print(f"GBIF: {len(df)} kayıt (DOI {GBIF_DOI})")


def obis(yeniden=False):
    if (RAW / "obis.csv").exists() and not yeniden:
        n = len(pd.read_csv(RAW / "obis.csv"))
        print(f"OBIS: {n} kayıt (dondurulmuş kopya, 2026-10-31; yenilemek için --yeniden)")
        return
    wkt = (f"POLYGON(({LON_MIN} {LAT_MIN},{LON_MAX} {LAT_MIN},{LON_MAX} {LAT_MAX},"
           f"{LON_MIN} {LAT_MAX},{LON_MIN} {LAT_MIN}))")
    rows, after = [], None
    while True:
        params = {"scientificname": OBIS_SCIENTIFIC_NAME, "geometry": wkt, "size": 5000}
        if after:
            params["after"] = after
        r = requests.get("https://api.obis.org/v3/occurrence", params=params, timeout=120)
        r.raise_for_status()
        res = r.json()["results"]
        if not res:
            break
        rows += res
        after = res[-1]["id"]
        if len(res) < 5000:
            break
    keep = ["id", "dataset_id", "decimalLatitude", "decimalLongitude", "eventDate", "date_year",
            "basisOfRecord", "coordinateUncertaintyInMeters", "occurrenceStatus", "flags",
            "institutionCode", "recordedBy"]
    df = pd.DataFrame(rows)
    df = df[[c for c in keep if c in df.columns]]
    if "flags" in df:
        df["flags"] = df["flags"].apply(lambda x: ";".join(x) if isinstance(x, list) else x)
    df.to_csv(RAW / "obis.csv", index=False)
    print(f"OBIS: {len(df)} kayıt")


if __name__ == "__main__":
    gbif()
    obis(yeniden="--yeniden" in sys.argv[1:])
