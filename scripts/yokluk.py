"""Yokluk ziyaretleriyle betimleyici karşılaştırma (#19). Doğrulama ya da test değildir; p değeri ve AUC yok.

Model: ikinci denemenin rastgele ormanı (docs/analiz-model.md §3; ana yöntem, Marmara'lı, 5 değişken), ayarlar aynı.
Uygunluk: hücrenin bloğu eğitim dışındayken verilen tahmin; 200 rastgele blok bölümlemesinde (tohum 0,
model.py ile aynı bölümlemeler) ortanca. Ziyaret hücreleri ve kayıtlı hücreler aynı yolla.
Girdiler: data/yokluk_kayitlari.csv, data/ek_degiskenler.csv, data/arka_plan_hucre.csv, data/arka_plan.csv, …
Çıktılar: data/yokluk_uygunluk.csv (9 ziyaret), data/uygunluk_hucre.csv (kıyı hücreleri), sekiller/7_yokluk.png
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from ayarlar import DATA, FIG

_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("model", _HERE / "model.py")
md = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(md)
analiz = md.analiz

# ClimateFish (GBIF 04036f89-…, DOI 10.15468/wphfqt) kayıtlarındaki derinlik alanı (depth ± depthAccuracy, m);
# GBIF occurrence API, 2026-12-28. Yunan yerlerinde her ziyaret 4 derinlik bandında sayılmış, Kıbrıs'ta yalnız 1.
DERINLIK = {"Yunanistan": "1–3, 5–10, 11–20, 21–30 m (4 bant)", "Kıbrıs": "1–3 m"}
YER = [  # (enlem, boylam) ~ 1 km içinde; ClimateFish yer adı (GBIF locality)
    (39.9543, 23.6848, "Halkidiki", "Kakia Skala"), (39.9675, 23.6797, "Halkidiki", "Xenia"),
    (39.9586, 23.6823, "Halkidiki", "Dokos"), (37.6788, 24.1225, "Kea / Makronisos", "Makronissi A"),
    (37.6817, 24.1266, "Kea / Makronisos", "Makronissi B"), (37.6922, 24.1283, "Kea / Makronisos", "Makronissi C"),
    (34.9489, 34.0728, "Kıbrıs (Cavo Greco)", "Konnos Beach"), (34.9645, 34.0831, "Kıbrıs (Cavo Greco)", "E Cavo Greco"),
    (34.9623, 34.0806, "Kıbrıs (Cavo Greco)", "W Cavo Greco"),
]


def yer_adi(lat, lon):
    d = [np.hypot(lat - a, lon - b) for a, b, _, _ in YER]
    i = int(np.argmin(d))
    return (YER[i][2], YER[i][3]) if d[i] < 0.01 else ("?", "?")


def tek_bolumleme(t, ana, degiskenler, fold_of_blok):
    """Bir bölümleme: her kıyı hücresi için, bloğu eğitim dışındayken ormanın verdiği uygunluk."""
    f_t = np.array([fold_of_blok[b] for b in t.blok])
    f_a = np.array([fold_of_blok[b] for b in ana.blok])
    out = np.full(len(t), np.nan)
    for j in range(md.N_FOLDS):
        tr, te_a = ana[f_a != j], ana[f_a == j]
        if not md._iki_sinif(tr["var"], te_a["var"]):  # model.py'deki atlama kuralı
            continue
        m = md._orman().fit(tr[degiskenler].values, tr["var"].values)
        sec = f_t == j
        if sec.any():
            out[sec] = m.predict_proba(t.loc[sec, degiskenler].values)[:, 1]
    return out


def blok_disi_uygunluk(t, ana, degiskenler, tekrar=md.TEKRAR, seed=md.TOHUM, n_jobs=md.N_IS):
    rng = np.random.default_rng(seed)
    bloklar = np.unique(t.blok)
    folds = [dict(zip(bloklar, rng.permutation(len(bloklar)) % md.N_FOLDS)) for _ in range(tekrar)]
    p = np.vstack(Parallel(n_jobs=n_jobs)(delayed(tek_bolumleme)(t, ana, degiskenler, f) for f in folds))
    return np.nanmedian(p, axis=0), np.isfinite(p).sum(axis=0)


def yuzdelik_sira(deger, dagilim):
    """Değerin dağılımdaki yüzdelik sırası (değerden küçük ya da eşit olanların oranı, %)."""
    return round(float((np.asarray(dagilim) <= deger).mean() * 100), 1)


def main():
    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    ek = pd.read_csv(DATA / "ek_degiskenler.csv")
    hx = md.hucre_degiskenleri(degiskenler, sea).merge(ek[["lat", "lon", "tuzluluk", "log_klorofil"]],
                                                        on=["lat", "lon"], how="left")
    hucre, nokta = pd.read_csv(DATA / "arka_plan_hucre.csv"), pd.read_csv(DATA / "arka_plan.csv")
    secilen, _ = md.degisken_sec(hucre[["cell"]].merge(hx, on="cell"))
    t, ana, _ = md.tablolar(hucre, hx, nokta, degiskenler=secilen)
    uyg, n = blok_disi_uygunluk(t, ana, secilen)
    t = t.assign(uygunluk=uyg.round(4), tahmin_sayisi=n)
    t["model_hucresi"] = t.cell.isin(ana.cell).astype(int)
    t[["lat", "lon", "var", "model_hucresi", "hedef_grup_kayit", "uygunluk", "tahmin_sayisi"]].to_csv(
        DATA / "uygunluk_hucre.csv", index=False)

    kayitli = t.loc[(t["var"] == 1), "uygunluk"].values
    rec = analiz.filter_records(analiz.assign_cells(rec_raw, sea))
    ab = analiz.assign_cells(pd.read_csv(DATA / "yokluk_kayitlari.csv"), sea)
    rows = []
    for _, z in ab.sort_values(["tarih", "lat"]).iterrows():
        bolge, yer = yer_adi(z.lat, z.lon)
        c = t[t.cell == z.cell]
        r = rec[rec.cell == z.cell]
        sonra = r[r.yil > z.yil]
        u = float(c.uygunluk.iloc[0]) if len(c) else np.nan
        hc = sea[sea.cell == z.cell].iloc[0]
        rows.append({"bolge": bolge, "yer": yer, "tarih": z.tarih, "lat": z.lat, "lon": z.lon,
                     "hucre_lat": hc.lat, "hucre_lon": hc.lon, "kiyi_hucresi": int(len(c) > 0),
                     "derinlik": DERINLIK["Kıbrıs" if bolge.startswith("Kıbrıs") else "Yunanistan"],
                     "uygunluk": round(u, 3), "kayitli_yuzdelik": yuzdelik_sira(u, kayitli) if len(c) else np.nan,
                     "hucrede_aslan_kaydi": int(len(r)), "ilk_kayit_yili": int(r.yil.min()) if len(r) else pd.NA,
                     "ziyaretten_sonra_kayit": int(len(sonra))})
    z = pd.DataFrame(rows)
    z.to_csv(DATA / "yokluk_uygunluk.csv", index=False)
    sekil(kayitli, z)
    q = np.percentile(kayitli, [5, 25, 50, 75, 95]).round(3)
    print(z[["bolge", "yer", "tarih", "uygunluk", "kayitli_yuzdelik", "hucrede_aslan_kaydi", "ilk_kayit_yili",
             "ziyaretten_sonra_kayit"]].to_string(index=False))
    print(f"Ayrı hücre: {z[['hucre_lat', 'hucre_lon']].drop_duplicates().shape[0]}; kayıtlı hücre {len(kayitli)}, "
          f"uygunluk yüzdelikleri 5/25/50/75/95: {q.tolist()}")


def sekil(kayitli, z, fig_dir=FIG):
    fig, ax = plt.subplots(figsize=(7, 2.8))
    ax.hist(kayitli, bins=20, range=(0, 1), color="#bbbbbb", edgecolor="white", label="Kayıtlı hücreler (172)")
    renk = {"Halkidiki": "#0072B2", "Kea / Makronisos": "#D55E00", "Kıbrıs (Cavo Greco)": "#009E73"}
    for (b, hl), g in z.groupby(["bolge", "hucre_lat"], sort=False):
        ax.axvline(g.uygunluk.iloc[0], color=renk.get(b, "k"), lw=2,
                   label=f"{b}, {g.tarih.str[:4].iloc[0]} ({len(g)} ziyaret)")
    ax.set_xlabel("Uygunluk (blok dışı tahmin, 200 bölümlemede ortanca)")
    ax.set_ylabel("Hücre sayısı")
    ax.set_title("Yokluk ziyaretleri ve kayıtlı hücreler (betimleyici)", fontsize=10)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(fig_dir / "7_yokluk.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
