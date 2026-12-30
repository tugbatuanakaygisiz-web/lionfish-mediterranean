"""Simülasyondaki ısınma/soğuma sürgüsü: −1,0 … +1,0 °C, 0,25'lik adımlar → data/simulasyon_isinma.csv.

Hesap senaryo.py'nin (#20) aynısı: ikinci denemenin rastgele ormanı bugünkü iklimle eğitilir, her kıyı hücresi kendi
bloğunu görmemiş modelden tahmin alır (200 bölümleme, tohum 0). Kış minimumu ve Ağustos ortalamasına aynı fark eklenir;
sığ alan, tuzluluk ve klorofil değişmez. 0, +0,5 ve +1,0 adımları data/senaryo_hucre.csv ile aynı çıkmalı (denetlenir).
Sütunlar: puan_<adım> (0–100), uygun_<adım> (0/1), disi_<adım>: hücrenin sıcaklığı modelin gördüğü aralığın dışında.
Adım adı: farkın 100 katı (e: eksi, a: artı); ör. e050 = −0,50 °C.
"""
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import senaryo as sn
from ayarlar import DATA

CIKTI = DATA / "simulasyon_isinma.csv"
ADIMLAR = [-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0]


def adim_adi(d):
    return ("e" if d < 0 else "a") + f"{abs(round(d * 100)):03d}"


def main():
    v = sn.hazirla()
    t, ana, ad = v["t"], v["ana"], v["secilen"]
    sicak = np.array([a in sn.SICAK for a in ad])
    X = {d: v["X_iklim"]["bugun"] + d * sicak for d in ADIMLAR}
    ana_X, ana_y, ana_blok = ana[ad].values, ana["var"].values, ana.blok.values
    sonuc = Parallel(n_jobs=sn.md.N_IS)(
        delayed(sn.bolum_tahmini)(X, t.blok.values, ana_X, ana_y, ana_blok, f, sn.md._orman)
        for f in sn.bolumlemeler(np.unique(t.blok)))
    E = np.vstack([e for _, e in sonuc])
    out = t[["lat", "lon"]].copy()
    enk, enb = ana[sn.SICAK].min().values, ana[sn.SICAK].max().values
    for d in ADIMLAR:
        P, a = np.vstack([p[d] for p, _ in sonuc]), adim_adi(d)
        s = X[d][:, sicak]
        out["puan_" + a] = np.round(100 * np.nanmedian(P, axis=0).round(4)).astype(int)
        out["uygun_" + a] = (sn.uygun_payi(P, E) >= 0.5).astype(int)
        out["disi_" + a] = ((s < enk) | (s > enb)).any(axis=1).astype(int)
    h = out.merge(pd.read_csv(DATA / "senaryo_hucre.csv"), on=["lat", "lon"], validate="1:1")
    for a, ik in (("a000", "bugun"), ("a050", "isinma_05"), ("a100", "isinma_10")):
        assert (h["uygun_" + a] == h["orman_uygun_" + ik]).all(), ik
        assert (h["puan_" + a] - 100 * h["orman_uygunluk_" + ik]).abs().max() <= 0.51, ik
    out.to_csv(CIKTI, index=False, lineterminator="\n")
    print(pd.DataFrame({"adim": ADIMLAR, "uygun": [out["uygun_" + adim_adi(d)].sum() for d in ADIMLAR],
                        "ortalama": [out["puan_" + adim_adi(d)].mean() for d in ADIMLAR],
                        "disi": [out["disi_" + adim_adi(d)].sum() for d in ADIMLAR]}))


if __name__ == "__main__":
    main()
