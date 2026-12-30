"""ORMEF'in iki sürümü (#82): GBIF'teki eski ve OBIS'teki yeni sürümde yılı farklı satırlar.

İki sürüm aynı gözlemi bazen farklı yılla veriyor. Bu program:
1. Ham veride (data/raw/gbif.csv, data/raw/obis.csv) iki sürümün satırlarını eşleştirir ve yılı
   farklı çiftleri `data/ormef_yil_farki.csv`'ye yazar.
2. İki temiz kayıt tablosu verilirse (`03_temizle.py --ormef-iki-surum` ile iki sürüm ve varsayılan
   hat, yani yalnız OBIS sürümü), hücrelerin ilk yılının ve "yerleşik" (≥ 2 ayrı yılda kayıt) sayılmasının kaç hücrede
   değiştiğini yazdırır.

Eşleştirme kuralı: koordinat 3 ondalığa (~100 m) yuvarlanır. Aynı koordinatta önce tarihi aynı
satırlar eşlenir (aynı gözlem, yıl farkı yok). Kalanlar arasında yılı 1–2 farklı olanlar eşlenir:
önce gün-ay kısmı ve tarih hassasiyeti aynı olan, sonra yılı en yakın olan. Eşlenemeyen GBIF
satırı "OBIS'te yok" sayılır.

Kullanım:
    python scripts/ormef_surum.py
    python scripts/ormef_surum.py <iki_surum_temiz.csv> <obis_temiz.csv>
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ayarlar import DATA, RAW  # noqa: E402

ORMEF_GBIF = "8ce8e762-1ebd-4b8c-9b4b-3810e6b19b68"   # eski sürüm (GBIF datasetKey)
ORMEF_OBIS = "e054ac7c-f865-4969-a38d-81f732b58565"   # yeni sürüm (OBIS dataset_id)
YUVARLAMA = 3          # koordinat ondalığı (~100 m)
MAKS_YIL_FARKI = 2


def ormef_satirlari(gbif, obis):
    """İki sürümün satırları ortak biçimde: kayit_id, k (yuvarlanmış koordinat), tarih, yil."""
    def bicim(d, onek, kimlik, yil):
        t = d.eventDate.fillna("").astype(str).str[:10]
        return pd.DataFrame({"kayit_id": onek + d[kimlik].astype(str),
                             "lat": d.decimalLatitude, "lon": d.decimalLongitude,
                             "k": list(zip(d.decimalLatitude.round(YUVARLAMA),
                                           d.decimalLongitude.round(YUVARLAMA))),
                             "tarih": t, "yil": pd.to_numeric(d[yil], errors="coerce")})
    g = bicim(gbif[gbif.datasetKey == ORMEF_GBIF], "GBIF:", "key", "year")
    o = bicim(obis[obis.dataset_id == ORMEF_OBIS], "OBIS:", "id", "date_year")
    return g.reset_index(drop=True), o.reset_index(drop=True)


def eslestir(g, o, maks=MAKS_YIL_FARKI):
    """GBIF (eski) satırlarını OBIS (yeni) satırlarına eşler.

    Döndürür: GBIF satırı başına bir satır; `obis_kayit_id` (eşi yoksa boş), `obis_tarih`,
    `yil_farki` (OBIS yılı − GBIF yılı; aynı tarihte 0, eşi yoksa NaN).
    """
    o_by_k = {k: list(grp.index) for k, grp in o.groupby("k", sort=False)}
    es = pd.Series(-1, index=g.index)
    for k, gi in g.groupby("k", sort=False).groups.items():
        kalan_o = list(o_by_k.get(k, []))
        kalan_g = []
        for i in gi:                                   # 1) aynı tarih
            j = next((j for j in kalan_o if o.tarih[j] == g.tarih[i]), None)
            if j is None:
                kalan_g.append(i)
            else:
                es[i] = j
                kalan_o.remove(j)
        for i in kalan_g:                              # 2) yılı 1–2 farklı
            aday = [j for j in kalan_o if 1 <= abs(o.yil[j] - g.yil[i]) <= maks]
            if not aday:
                continue
            j = min(aday, key=lambda j: (o.tarih[j][4:] != g.tarih[i][4:], abs(o.yil[j] - g.yil[i]), j))
            es[i] = j
            kalan_o.remove(j)
    var = es >= 0
    out = g[["kayit_id", "lat", "lon", "tarih", "yil"]].rename(
        columns={"kayit_id": "gbif_kayit_id", "tarih": "gbif_tarih", "yil": "gbif_yil"})
    out["obis_kayit_id"] = np.where(var, o.kayit_id.reindex(es.values).values, "")
    out["obis_tarih"] = np.where(var, o.tarih.reindex(es.values).values, "")
    out["obis_yil"] = np.where(var, o.yil.reindex(es.values).values, np.nan)
    out["yil_farki"] = out.obis_yil - out.gbif_yil
    return out


def hucre_etkisi(bugun, obis, sea, assign):
    """İki temiz tabloda hücre ilk yılı ve yerleşik (≥ 2 ayrı yıl) durumunun değiştiği hücreler."""
    def ozet(rec):
        r = assign(rec, sea)
        return r.groupby("cell").yil.agg(ilk="min", yil_sayisi="nunique")
    a, b = ozet(bugun), ozet(obis)
    h = a.join(b, how="outer", lsuffix="_bugun", rsuffix="_obis")
    return {"hucre_bugun": int(len(a)), "hucre_obis": int(len(b)),
            "yalniz_bugun": int(h.ilk_obis.isna().sum()), "yalniz_obis": int(h.ilk_bugun.isna().sum()),
            "ilk_yili_degisen": int((h.ilk_bugun.notna() & h.ilk_obis.notna()
                                     & (h.ilk_bugun != h.ilk_obis)).sum()),
            "yerlesik_bugun": int((a.yil_sayisi >= 2).sum()), "yerlesik_obis": int((b.yil_sayisi >= 2).sum()),
            "yerlesiklik_degisen": int(((h.yil_sayisi_bugun.fillna(0) >= 2)
                                        != (h.yil_sayisi_obis.fillna(0) >= 2)).sum())}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    g, o = ormef_satirlari(pd.read_csv(RAW / "gbif.csv", low_memory=False),
                           pd.read_csv(RAW / "obis.csv", low_memory=False))
    es = eslestir(g, o)
    fark = es[es.yil_farki.fillna(0) != 0]
    fark.to_csv(DATA / "ormef_yil_farki.csv", index=False)
    print(f"ORMEF satırı: GBIF (eski) {len(g)}, OBIS (yeni) {len(o)}")
    print(f"Aynı tarihle eşlenen: {int((es.yil_farki == 0).sum())}; yılı farklı çift: {len(fark)} "
          f"{fark.yil_farki.value_counts().sort_index().to_dict()}")
    print(f"GBIF'te olup OBIS'te eşi bulunmayan: {int(es.obis_kayit_id.eq('').sum())}")
    if len(sys.argv) == 3:
        spec = importlib.util.spec_from_file_location("analiz", Path(__file__).parent / "04_analiz.py")
        analiz = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(analiz)
        _, sea = analiz.cell_climate(pd.read_csv(DATA / "sicaklik_degiskenleri.csv"))
        tablo = [analiz.filter_records(pd.read_csv(p, low_memory=False)) for p in sys.argv[1:]]
        print("Hücre etkisi (analize giren kayıtlar):", hucre_etkisi(*tablo, sea, analiz.assign_cells))


if __name__ == "__main__":
    main()
