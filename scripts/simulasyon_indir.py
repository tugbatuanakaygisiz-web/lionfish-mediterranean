"""GBIF'teki aslan balığı kayıtlarından fotoğraf ve dip türü → data/raw/gbif_foto_dip.csv (simülasyon haritası).

Giriş gerekmez. Yalnız Creative Commons ya da kamu malı izni açıkça yazan ve çekeni belli fotoğraflar alınır;
fotoğraf dosyası indirilmez, adresi, çekeni, izni ve kayıt sayfası saklanır. Dip türü yalnız `habitat` alanından.
Analizde kullanılmaz. GBIF değiştikçe çıktı değişir; depodaki dosya son çekilen hâlidir.
"""
import json
import re
import urllib.parse
import urllib.request

import pandas as pd

from ayarlar import DATA, LAT_MAX, LAT_MIN, LON_MAX, LON_MIN

API = "https://api.gbif.org/v1/"
CIKTI = DATA / "raw" / "gbif_foto_dip.csv"
SUTUN = ["kayit_id", "lat", "lon", "tarih", "dip", "foto", "ceken", "lisans"]
FOTO_EN_COK = 3  # kayıt başına
DIP = [("mağara", r"\bcaves?\b"), ("kayalık", r"\brock|\breef|\bboulder"),
       ("kum ya da çamur", r"\bsand|\bmud|mobile substrate"), ("yapay yapı", r"artificial|wreck")]


def dip_turu(habitat):
    """GBIF `habitat` metninden dip türü; tanınmıyorsa boş."""
    for ad, kalip in DIP:
        if re.search(kalip, str(habitat or ""), re.I):
            return ad
    return ""


def lisans_kodu(metin):
    """Creative Commons adresinden kısa ad (CC BY-NC 4.0, CC0 1.0); açık izin yoksa boş."""
    m = re.search(r"creativecommons\.org/(licenses|publicdomain)/([a-z-]+)/([\d.]+)", str(metin or ""))
    if not m:
        return ""
    return f"CC0 {m[3]}" if m[2] == "zero" else f"CC {m[2].upper()} {m[3]}"


def fotograflar(kayit):
    """Kayıttaki izinli fotoğraflar: (küçültülmüş adres, çeken, lisans)."""
    out = []
    for m in kayit.get("media", []):
        adres, lisans = str(m.get("identifier") or ""), lisans_kodu(m.get("license"))
        ceken = re.sub(r"\s+", " ", str(m.get("rightsHolder") or m.get("creator") or "")).strip()
        if m.get("type") != "StillImage" or not lisans or not ceken or not re.match(r"https?://", adres):
            continue
        adres = re.sub(r"^http://", "https://", adres)
        if "inaturalist" in adres:
            adres = re.sub(r"/original\.", "/medium.", adres)
        out.append((adres, ceken, lisans))
    return out[:FOTO_EN_COK]


def satirlar(kayitlar):
    for k in kayitlar:
        ortak = (f"GBIF:{k['key']}", round(k["decimalLatitude"], 6), round(k["decimalLongitude"], 6),
                 str(k.get("eventDate", ""))[:10], dip_turu(k.get("habitat")))
        f = fotograflar(k)
        for x in f or ([("", "", "")] if ortak[4] else []):
            yield ortak + x


def iste(yol, **p):
    with urllib.request.urlopen(API + yol + "?" + urllib.parse.urlencode(p), timeout=60) as y:
        return json.loads(y.read())


def main():
    p = dict(taxonKey=iste("species/match", name="Pterois miles")["usageKey"], limit=300,
             decimalLatitude=f"{LAT_MIN},{LAT_MAX}", decimalLongitude=f"{LON_MIN},{LON_MAX}")
    kayitlar, bitti = [], False
    while not bitti:
        y = iste("occurrence/search", offset=len(kayitlar), **p)
        kayitlar += y["results"]
        bitti = y["endOfRecords"] or not y["results"]
    d = pd.DataFrame(satirlar(kayitlar), columns=SUTUN)
    d = d.sort_values(["kayit_id", "foto"], kind="mergesort")
    d.to_csv(CIKTI, index=False, encoding="utf-8", lineterminator="\n")
    print(len(kayitlar), "kayıt;", (d.foto != "").sum(), "fotoğraf;", d[d.dip != ""].kayit_id.nunique(), "dip türü")


if __name__ == "__main__":
    main()
