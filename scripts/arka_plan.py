"""Hedef-grup arka planı (#17): aslan balığıyla aynı veri setlerinde kaydedilmiş başka kıyı balıkları.

Tanım ve gerekçe: docs/analiz-model.md §1 (sonuçlara bakılmadan yazıldı).
Girdiler: data/temiz_kayitlar.csv (veri seti listesi ve aslan balığı sayıları), data/sicaklik_degiskenleri.csv,
          data/kara_maskesi.npz
Ham veri: data/raw/hedef_grup_gbif.csv, data/raw/hedef_grup_obis.csv (dondurulmuş; yenilemek için --yeniden)
Çıktılar: data/arka_plan_hucre.csv (351 kıyı hücresi ve gözlem çabası), data/arka_plan.csv (10.000 nokta),
          data/arka_plan_ozeti.csv (eleme adımları)
Hat sırası: 03_temizle → 05_degiskenler → arka_plan (04_analiz'in fonksiyonlarını kullanır).
"""
import hashlib
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from ayarlar import DATA, LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, RAW

_HERE = Path(__file__).resolve().parent


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, _HERE / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


temizle = _yukle("temizle", "03_temizle.py")
analiz = _yukle("analiz", "04_analiz.py")

YABANCI = ["Siganus luridus", "Siganus rivulatus", "Fistularia commersonii", "Lagocephalus sceleratus",
           "Torquigener flavimaculosus", "Sargocentron rubrum", "Pempheris rhomboidea",
           "Parupeneus forsskali", "Stephanolepis diaspros"]
YERLI = ["Epinephelus marginatus", "Sparisoma cretense", "Thalassoma pavo", "Coris julis", "Chromis chromis",
         "Serranus scriba", "Diplodus vulgaris", "Sciaena umbra", "Muraena helena", "Scorpaena maderensis"]
HEDEF_GRUP = YABANCI + YERLI
YILLAR = analiz.RECENT  # 2016–2025: modelin "var" penceresiyle aynı
N_NOKTA = 10_000
TOHUM = 0
WKT = (f"POLYGON(({LON_MIN} {LAT_MIN},{LON_MAX} {LAT_MIN},{LON_MAX} {LAT_MAX},"
       f"{LON_MIN} {LAT_MAX},{LON_MIN} {LAT_MIN}))")
GBIF_HAM, OBIS_HAM = RAW / "hedef_grup_gbif.csv", RAW / "hedef_grup_obis.csv"
SUTUNLAR = ["kayit_id", "tur", "veri_seti", "lat", "lon", "tarih_ham", "yil", "kayit_turu", "belirsizlik_m",
            "durum", "gozlemci_ozet"]


def gozlemci_ozet(s):
    """Gözlemci adının kısa özeti (SHA-1, 10 karakter); ad dosyaya yazılmaz. Bilinmeyen ad → boş."""
    ad = temizle.gozlemci_adi(pd.Series(s, dtype=object))
    return ad.map(lambda a: hashlib.sha1(a.encode("utf-8")).hexdigest()[:10] if a else "")


def veri_setleri(rec):
    """Aslan balığının temiz kayıtlarını veren veri setleri, kaynağa göre (literatür hariç)."""
    rec = rec[rec.kaynak.isin(["GBIF", "OBIS"])]
    return {k: sorted(rec.veri_seti[rec.kaynak == k].unique()) for k in ("GBIF", "OBIS")}


def _get(url, params):
    for deneme in range(4):
        try:
            r = requests.get(url, params=params, timeout=120)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if deneme == 3:
                raise
            time.sleep(5 * (deneme + 1))


def indir_gbif(setler, turler=HEDEF_GRUP):
    rows = []
    for tur in turler:
        off = 0
        while True:
            p = {"scientificName": tur, "geometry": WKT, "hasCoordinate": "true",
                 "year": f"{YILLAR[0]},{YILLAR[1]}", "datasetKey": setler, "limit": 300, "offset": off}
            j = _get("https://api.gbif.org/v1/occurrence/search", p)
            for o in j["results"]:
                rows.append({"kayit_id": f"GBIF:{o['key']}", "tur": tur, "veri_seti": o.get("datasetKey"),
                             "lat": o.get("decimalLatitude"), "lon": o.get("decimalLongitude"),
                             "tarih_ham": o.get("eventDate"), "yil": o.get("year"),
                             "kayit_turu": o.get("basisOfRecord"),
                             "belirsizlik_m": o.get("coordinateUncertaintyInMeters"),
                             "durum": o.get("occurrenceStatus"), "gozlemci_ozet": o.get("recordedBy")})
            off += 300
            if j.get("endOfRecords", True) or off >= 100_000:
                break
    return rows


def indir_obis(setler):
    rows = []
    for tur in HEDEF_GRUP:
        after = None
        while True:
            p = {"scientificname": tur, "geometry": WKT, "size": 5000,
                 "startdate": f"{YILLAR[0]}-01-01", "enddate": f"{YILLAR[1]}-12-31", "datasetid": ",".join(setler)}
            if after:
                p["after"] = after
            res = _get("https://api.obis.org/v3/occurrence", p)["results"]
            for o in res:
                if o.get("dataset_id") not in setler:
                    continue
                rows.append({"kayit_id": f"OBIS:{o['id']}", "tur": tur, "veri_seti": o.get("dataset_id"),
                             "lat": o.get("decimalLatitude"), "lon": o.get("decimalLongitude"),
                             "tarih_ham": o.get("eventDate"), "yil": o.get("date_year"),
                             "kayit_turu": o.get("basisOfRecord"),
                             "belirsizlik_m": o.get("coordinateUncertaintyInMeters"),
                             "durum": o.get("occurrenceStatus"), "gozlemci_ozet": o.get("recordedBy")})
            if len(res) < 5000:
                break
            after = res[-1]["id"]
    return rows


def ham_yaz(rows, yol):
    df = pd.DataFrame(rows, columns=SUTUNLAR)
    df["gozlemci_ozet"] = gozlemci_ozet(df.gozlemci_ozet).values
    df.sort_values("kayit_id", kind="mergesort").to_csv(yol, index=False)
    return df


def indir(rec, yeniden=False):
    setler = veri_setleri(rec)
    if yeniden or not GBIF_HAM.exists():
        print(f"GBIF: {len(ham_yaz(indir_gbif(setler['GBIF']), GBIF_HAM))} kayıt indirildi")
    if yeniden or not OBIS_HAM.exists():
        print(f"OBIS: {len(ham_yaz(indir_obis(setler['OBIS']), OBIS_HAM))} kayıt indirildi")


def ortak_bicim(g, o):
    df = pd.concat([g.assign(kaynak="GBIF"), o.assign(kaynak="OBIS")], ignore_index=True)
    df["tarih"] = temizle.clean_date(df.tarih_ham.astype(object))
    df["tarih_hassasiyeti"] = df.tarih.str.len().map({4: "yil", 7: "ay", 10: "gun"}).fillna("yok")
    df["kayit_turu"] = df.kayit_turu.astype(str).str.upper().str.replace(
        r"(?<=[A-Z])(?=OBSERVATION|SPECIMEN|SAMPLE)", "_", regex=True)
    df["durum"] = np.where(df.durum.astype(str).str.lower() == "absent", "ABSENT", "PRESENT")
    df["gozlemci"] = df.gozlemci_ozet.fillna("")
    return df.drop(columns=["tarih_ham", "gozlemci_ozet"])


def temizle_hedef(df, lats, lons, grid):
    """03_temizle.py'deki kurallar; kopya ayıklama tür tür. Döner: (temiz kayıtlar, adım özeti)."""
    log = [{"adim": "Ham kayıt (GBIF + OBIS)", "elenen": 0, "kalan": len(df)}]
    df = temizle.step(log, df, "Yokluk (absent) kaydı", df.durum == "PRESENT")
    df = temizle.step(log, df, "Yılı eksik", df.yil.notna())
    df = temizle.location_steps(log, df)
    df = temizle.land_step(log, df, lats, lons, grid)
    dup = pd.Series(False, index=df.index)
    for _, grp in df.groupby("tur", sort=True):
        is_dup, sirali = temizle.duplicates(grp)
        dup[sirali.index[is_dup]] = True
    df = temizle.step(log, df, "Tekrar eden kayıt (tür tür; aynı yıl, ~500 m, uyumlu tarih)", ~dup)
    df = df.drop(columns="gozlemci")
    df["yil"] = df.yil.astype(int)
    df = temizle.step(log, df, f"{YILLAR[0]}–{YILLAR[1]} dışı", df.yil.between(*YILLAR))
    ozet = pd.DataFrame(log)[["adim", "elenen", "kalan"]]
    return df.sort_values("kayit_id", kind="mergesort").reset_index(drop=True), ozet


def bolge(lat, lon):
    """Kaba kıyı bölgesi (yalnız raporlama için; sınırlar yaklaşık). Marmara olcutler.py'deki tanımla aynı."""
    if lat >= 40.2 and 26.6 <= lon <= 30.0:
        return "Marmara"
    if lat >= 39.5:
        return "Kuzey Ege / Çanakkale"
    if lon < 25.2 and lat < 34.0:
        return "Libya"
    if lat < 32.0 and lon < 29.5:
        return "Mısır batı"
    if lat < 31.8 and lon < 34.2:
        return "Mısır (Nil deltası, Sina)"
    if lon >= 34.2 and lat < 33.1:
        return "İsrail / Gazze"
    if lon >= 35.0 and lat < 35.9:
        return "Lübnan / Suriye"
    if 32.0 <= lon < 34.8 and 34.4 <= lat < 35.8:
        return "Kıbrıs"
    if lon >= 29.3 and lat >= 35.9:
        return "Türkiye güney"
    if 23.3 <= lon < 26.5 and 34.6 <= lat < 35.8:
        return "Girit"
    if lon >= 26.5:
        return "Türkiye batı / Doğu Ege adaları"
    return "Yunanistan (Ege, Kiklad, Mora)"


def hucre_tablosu(hg, rec, sea, coast):
    """Kıyı hücresi başına hedef-grup çabası ve aslan balığı kaydı (ikisi de 2016–2025)."""
    h = sea[sea.cell.isin(coast)][["cell", "lat", "lon"]].copy()
    h["bolge"] = [bolge(a, b) for a, b in zip(h.lat, h.lon)]
    h["hedef_grup_kayit"] = h.cell.map(hg.cell.value_counts()).fillna(0).astype(int)
    h["hedef_grup_tur"] = h.cell.map(hg.groupby("cell").tur.nunique()).fillna(0).astype(int)
    h["hedef_grup_yabanci_kayit"] = h.cell.map(hg[hg.tur.isin(YABANCI)].cell.value_counts()).fillna(0).astype(int)
    son = rec[rec.yil.between(*YILLAR)]
    h["aslan_baligi_kayit"] = h.cell.map(son.cell.value_counts()).fillna(0).astype(int)
    h["arka_plan"] = (h.hedef_grup_kayit > 0).astype(int)
    return h.sort_values("cell").reset_index(drop=True)


def noktalar(hg, n=N_NOKTA, seed=TOHUM):
    """Hedef-grup kayıtlarından n nokta; kayıt azsa yerine koyarak. Hücre payı çabayla orantılı."""
    rng = np.random.default_rng(seed)
    i = rng.choice(len(hg), size=n, replace=len(hg) < n)
    return hg.iloc[np.sort(i)][["kayit_id", "tur", "lat", "lon", "cell"]].reset_index(drop=True)


def main():
    rec_all = pd.read_csv(DATA / "temiz_kayitlar.csv")
    indir(rec_all, yeniden="--yeniden" in sys.argv[1:])
    df = ortak_bicim(pd.read_csv(GBIF_HAM, dtype={"gozlemci_ozet": str}),
                     pd.read_csv(OBIS_HAM, dtype={"gozlemci_ozet": str}))
    lats, lons, grid = temizle.land_mask()
    hg, ozet = temizle_hedef(df, lats, lons, grid)

    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    coast = analiz.coastal_cells(sea, mask)
    n = len(hg)
    hg = analiz.assign_cells(hg, sea)
    ozet.loc[len(ozet)] = ["Hiçbir deniz hücresine 0,3°'den yakın değil", n - len(hg), len(hg)]
    n = len(hg)
    hg = hg[hg.cell.isin(coast)].reset_index(drop=True)
    ozet.loc[len(ozet)] = ["Kıyı hücresi dışında (ana tanım, #89)", n - len(hg), len(hg)]
    rec = analiz.filter_records(analiz.assign_cells(rec_raw, sea))

    h = hucre_tablosu(hg, rec, sea, coast)
    h.to_csv(DATA / "arka_plan_hucre.csv", index=False)
    noktalar(hg).to_csv(DATA / "arka_plan.csv", index=False)
    ozet.to_csv(DATA / "arka_plan_ozeti.csv", index=False)
    print(ozet.to_string(index=False))
    print(f"\nKıyı hücresi {len(h)}; hedef-grup kaydı olan {int(h.arka_plan.sum())}; "
          f"aslan balığı var ama hedef grup yok {int(((h.aslan_baligi_kayit > 0) & (h.arka_plan == 0)).sum())}")
    print("Tür başına temiz kayıt:", hg.tur.value_counts().to_dict())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
