"""Aslan balığının midesinden çıkan yerli balıkların kayıtları → data/simulasyon_yerli_kayit.csv (simülasyon haritası).

Tür listesi: data/simulasyon_av_turleri.csv. Hedef gruptaki türlerin ham kaydı depoda hazır (hedef_grup_*.csv);
ötekiler GBIF'ten, aslan balığının veri setlerinden çekilip data/raw/yerli_balik_gbif.csv'de dondurulur
(yenilemek için --yeniden). Eleme kuralları arka_plan.py ile aynı. Analizde kullanılmaz.

data/arka_plan.csv kullanılmaz: o dosya yerine koyarak çekilmiş bir örneklem, aynı kayıt birden çok kez geçer.
"""
import sys

import pandas as pd

import arka_plan as ap
from ayarlar import DATA, RAW

HAM = RAW / "yerli_balik_gbif.csv"
CIKTI = DATA / "simulasyon_yerli_kayit.csv"


def main():
    turler = list(dict.fromkeys(pd.read_csv(DATA / "simulasyon_av_turleri.csv").tur))
    yeni = [t for t in turler if t not in ap.HEDEF_GRUP]
    if "--yeniden" in sys.argv[1:] or not HAM.exists():
        setler = ap.veri_setleri(pd.read_csv(DATA / "temiz_kayitlar.csv"))
        print(len(ap.ham_yaz(ap.indir_gbif(setler["GBIF"], yeni), HAM)), "kayıt indirildi")
    g, o, y = (pd.read_csv(d, dtype={"gozlemci_ozet": str}) for d in (ap.GBIF_HAM, ap.OBIS_HAM, HAM))
    df = ap.ortak_bicim(pd.concat([g[g.tur.isin(turler)], y], ignore_index=True), o[o.tur.isin(turler)])
    df, _ = ap.temizle_hedef(df, *ap.temizle.land_mask())
    _, degiskenler, mask = ap.analiz.load_inputs()
    _, sea = ap.analiz.cell_climate(degiskenler)
    df = ap.analiz.assign_cells(df, sea)
    df = df[df.cell.isin(ap.analiz.coastal_cells(sea, mask))]
    df[["kayit_id", "tur", "lat", "lon", "cell"]].to_csv(CIKTI, index=False, lineterminator="\n")
    print(df.tur.value_counts().to_dict())


if __name__ == "__main__":
    main()
