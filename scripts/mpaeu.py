"""OBIS mpaeu modeliyle karşılaştırma (#106): iki modelin uygun bulduğu kıyılar örtüşüyor mu?

Kural sonuçlardan önce yazıldı: docs/analiz-mpaeu.md (commit f11f012). Kendi modelimiz değişmez.

Kullanım:
  python scripts/mpaeu.py --indir   # mpaeu dosyalarını data/raw/mpaeu/ altına indirir (~12 MB, .gitignore'da)
  python scripts/mpaeu.py           # hesap: data/mpaeu_hucre.csv, data/mpaeu_karsilastirma.json, sekiller/10_...png

Girdiler: data/senaryo_hucre.csv (bizim 351 kıyı hücresi ve bugünkü uygunluk, senaryo.py), data/kara_maskesi.npz,
data/raw/mpaeu/ (ensemble tahmini, maske, eşikler, log). Raster okumak için tifffile, parquet için pyarrow gerekir.
"""
import argparse
import hashlib
import json
import sys

import numpy as np
import pandas as pd

from ayarlar import DATA, FIG, RAW

TAXON = 218077
KAYNAK = f"https://obis-maps.s3.amazonaws.com/sdm/species/taxonid={TAXON}/model=mpaeu"
DOSYALAR = {
    "tahmin": f"predictions/taxonid={TAXON}_model=mpaeu_method=ensemble_scen=current_cog.tif",
    "maske": f"predictions/taxonid={TAXON}_model=mpaeu_what=mask_cog.tif",
    "esikler": f"metrics/taxonid={TAXON}_model=mpaeu_what=thresholds.parquet",
    "log": f"taxonid={TAXON}_model=mpaeu_what=log.json",
    "onem": f"metrics/taxonid={TAXON}_model=mpaeu_method=ensemble_what=varimportance.parquet",
    "cv": f"metrics/taxonid={TAXON}_model=mpaeu_method=ensemble_what=cvmetrics.parquet",
}
HAM = RAW / "mpaeu"
CSV = DATA / "mpaeu_hucre.csv"
JSON = DATA / "mpaeu_karsilastirma.json"
SEKIL = FIG / "10_mpaeu_karsilastirma.png"

PIKSEL = 0.05            # mpaeu ızgarası (derece); kenarlar −180 ve 90
LON0, LAT0 = -180.0, 90.0
YARIM_HUCRE = 0.125      # bizim 0,25° hücrenin yarısı
VERI_YOK = 255
MASKE_BANDI = 3          # fit_region_max_depth (0'dan sayılınca 4. bant)
MASKE_ADI = "fit_region_max_depth"
UC_ORAN = 0.90           # §6: mpaeu hücrelerin %90'ından fazlasını (ya da %10'undan azını) uygun bulursa


def indir(hedef=HAM):
    import requests
    hedef.mkdir(parents=True, exist_ok=True)
    for ad, yol in DOSYALAR.items():
        r = requests.get(f"{KAYNAK}/{yol}", timeout=120)
        r.raise_for_status()
        (hedef / yol.split("/")[-1]).write_bytes(r.content)
        print(f"{ad}: {len(r.content) / 1e6:.1f} MB")


def _yol(ad, kok=HAM):
    return kok / DOSYALAR[ad].split("/")[-1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def raster_oku(p):
    """GeoTIFF'in bütün bantları (satır, sütun, bant) ve başlıktaki ızgara bilgisi."""
    import tifffile
    with tifffile.TiffFile(p) as t:
        pg = t.pages[0]
        a = pg.asarray()
        olcek = pg.tags["ModelPixelScaleTag"].value
        nokta = pg.tags["ModelTiepointTag"].value
    if a.ndim == 2:
        a = a[:, :, None]
    if not (np.allclose(olcek[:2], PIKSEL, atol=1e-6) and np.allclose(nokta[3:5], (LON0, LAT0), atol=1e-4)):
        raise ValueError(f"{p.name}: beklenmeyen ızgara {olcek}, {nokta}")
    return a


def pencere(lat, lon):
    """0,25° hücrenin (merkez ± 0,125°) içindeki mpaeu piksellerinin satır ve sütun dilimleri (5 × 5)."""
    s0 = int(np.rint((LAT0 - (lat + YARIM_HUCRE)) / PIKSEL))
    c0 = int(np.rint((lon - YARIM_HUCRE - LON0) / PIKSEL))
    n = int(np.rint(2 * YARIM_HUCRE / PIKSEL))
    return slice(s0, s0 + n), slice(c0, c0 + n)


def hucre_degerleri(tahmin, maske, esik):
    """Bir hücrenin pikselleri → (geçerli piksel, ortalama uygunluk, uygun pay, uygun, en az biri uygun).

    tahmin: 0–100 ya da 255 (veri yok); maske: 0/1 ya da None (maskesiz). Maskede 0 olan geçerli piksel
    uygunluğu 0 sayılır. Uygun piksel: değer / 100 ≥ eşik. Hücre uygun: geçerli piksellerin en az yarısı uygun.
    """
    t = np.asarray(tahmin, dtype=float).ravel()
    gecerli = t != VERI_YOK
    n = int(gecerli.sum())
    if n == 0:
        return 0, np.nan, np.nan, np.nan, np.nan
    u = t[gecerli] / 100.0
    if maske is not None:
        u = np.where(np.asarray(maske).ravel()[gecerli] == 1, u, 0.0)
    uygun = u >= esik - 1e-9
    pay = float(uygun.mean())
    return n, float(u.mean()), pay, float(pay >= 0.5), float(uygun.any())


def hucre_tablosu(hucre, pred, mask, esik):
    """Her kıyı hücresi için mpaeu değerleri (maskeli ana tanım) ve duyarlılık sütunları."""
    satir = []
    for la, lo in zip(hucre.lat, hucre.lon):
        r, c = pencere(la, lo)
        p, m = pred[r, c, 0], mask[r, c, MASKE_BANDI]
        n, ort, pay, uyg, her = hucre_degerleri(p, m, esik["ana"])
        _, ort_m, _, uyg_m, _ = hucre_degerleri(p, None, esik["ana"])
        _, _, _, uyg_p10, _ = hucre_degerleri(p, m, esik["p10"])
        satir.append(dict(mpaeu_gecerli_piksel=n, mpaeu_ort=ort, mpaeu_uygun_pay=pay, mpaeu_uygun=uyg,
                          mpaeu_uygun_maskesiz=uyg_m, mpaeu_ort_maskesiz=ort_m, mpaeu_uygun_gevsek=her,
                          mpaeu_uygun_p10=uyg_p10))
    return pd.concat([hucre.reset_index(drop=True), pd.DataFrame(satir)], axis=1)


def olculer(biz, onlar):
    """İki 0/1 dizisinin örtüşmesi (§4). NaN olan hücreler (karşılaştırılamaz) dışarıda."""
    biz, onlar = np.asarray(biz, float), np.asarray(onlar, float)
    ok = ~(np.isnan(biz) | np.isnan(onlar))
    x, y = biz[ok] == 1, onlar[ok] == 1
    a, b, c, d = int((x & y).sum()), int((x & ~y).sum()), int((~x & y).sum()), int((~x & ~y).sum())
    n = a + b + c + d
    p1, p2 = (a + b) / n, (a + c) / n
    j = a / (a + b + c) if a + b + c else np.nan
    j0 = p1 * p2 / (p1 + p2 - p1 * p2) if p1 + p2 > 0 else np.nan
    po, pe = (a + d) / n, p1 * p2 + (1 - p1) * (1 - p2)
    kappa = (po - pe) / (1 - pe) if pe < 1 else np.nan
    return dict(n=n, ikisi=a, yalniz_biz=b, yalniz_mpaeu=c, hicbiri=d, biz_uygun=a + b, mpaeu_uygun=a + c,
                biz_oran=round(p1, 4), mpaeu_oran=round(p2, 4), jaccard=round(j, 4), jaccard_sans=round(j0, 4),
                kappa=round(kappa, 4), uyum=round(po, 4))


def okuma(o):
    """§6'daki önceden yazılmış okuma kuralı."""
    if o["mpaeu_oran"] > UC_ORAN or o["mpaeu_oran"] < 1 - UC_ORAN:
        return "uç oran: κ ve J bilgi taşımaz; C duyarlılığı ve Spearman ile okunur"
    if o["kappa"] >= 0.4 and o["jaccard"] > o["jaccard_sans"]:
        return "büyük ölçüde aynı yerler"
    if o["kappa"] >= 0.2:
        return "kısmen uyuşuyor"
    return "uyuşmuyor"


def ayni_sayida(skor, biz):
    """C duyarlılığı: skora göre en yüksek k hücre uygun (k = bizim uygun sayımız); NaN skor dışarıda."""
    skor = np.asarray(skor, float)
    k = int(np.nansum(np.asarray(biz, float)[~np.isnan(skor)]))
    out = np.full(len(skor), np.nan)
    ok = np.flatnonzero(~np.isnan(skor))
    sira = ok[np.argsort(-skor[ok], kind="mergesort")]
    out[ok] = 0.0
    out[sira[:k]] = 1.0
    return out


def betimle(t):
    """Uyuşmayan hücreler nerede (§4)."""
    ok = t.mpaeu_uygun.notna()
    out = {}
    for ad, sec in {"turkiye": t.turkiye == 1, "turkiye_disi": t.turkiye == 0, "marmara": t.marmara == 1,
                    "kuzey_39": t.lat >= 39, "guney_39": t.lat < 39}.items():
        s = t[ok & sec]
        out[ad] = dict(hucre=int(len(s)), ikisi=int(((s.orman_uygun_bugun == 1) & (s.mpaeu_uygun == 1)).sum()),
                       yalniz_biz=int(((s.orman_uygun_bugun == 1) & (s.mpaeu_uygun == 0)).sum()),
                       yalniz_mpaeu=int(((s.orman_uygun_bugun == 0) & (s.mpaeu_uygun == 1)).sum()),
                       hicbiri=int(((s.orman_uygun_bugun == 0) & (s.mpaeu_uygun == 0)).sum()))
    v = t[ok & (t["var"] == 1)]
    out["kayitli_hucre"] = dict(hucre=int(len(v)), mpaeu_uygun=int((v.mpaeu_uygun == 1).sum()),
                                biz_uygun=int((v.orman_uygun_bugun == 1).sum()))
    return out


def kategori(t):
    k = np.full(len(t), "karsilastirilamaz", dtype=object)
    ok = t.mpaeu_uygun.notna().values
    b, m = t.orman_uygun_bugun.values == 1, t.mpaeu_uygun.values == 1
    k[ok & b & m], k[ok & b & ~m] = "ikisi", "yalniz_biz"
    k[ok & ~b & m], k[ok & ~b & ~m] = "yalniz_mpaeu", "hicbiri"
    return k


RENK = {"ikisi": "#1b7837", "yalniz_biz": "#2166ac", "yalniz_mpaeu": "#d6604d", "hicbiri": "#bdbdbd",
        "karsilastirilamaz": "#ffffff"}
ETIKET = {"ikisi": "İkisi de uygun", "yalniz_biz": "Yalnız bizim model", "yalniz_mpaeu": "Yalnız mpaeu",
          "hicbiri": "İkisi de uygun değil", "karsilastirilamaz": "Karşılaştırılamaz"}


def sekil(t, ana, yol=SEKIL):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    plt.rcParams.update({"figure.dpi": 150, "font.size": 9})
    m = np.load(DATA / "kara_maskesi.npz")
    lats, lons, grid = m["lats"], m["lons"], m["grid"]
    ext = [lons.min(), lons.max(), lats.min(), lats.max()]
    fig, ax = plt.subplots(figsize=(7.6, 6.0))
    ax.imshow(np.where(grid == 1, 1, np.nan), origin="lower", extent=ext, cmap="Greys", vmin=0, vmax=3,
              aspect="auto")
    ax.set_facecolor("#e8f1f8")
    ax.set_xlim(ext[:2]); ax.set_ylim(ext[2:])
    ax.set_xlabel("Boylam (°D)"); ax.set_ylabel("Enlem (°K)")
    elle = []
    for k in RENK:
        s = t[t.kategori == k]
        if len(s) == 0:
            continue
        ax.scatter(s.lon, s.lat, marker="s", s=22, c=RENK[k], edgecolors="#555555" if k == "karsilastirilamaz"
                   else "none", linewidths=0.5)
        elle.append(Line2D([], [], marker="s", ls="", color=RENK[k], mec="#555555", ms=7,
                           label=f"{ETIKET[k]} ({len(s)})"))
    ax.legend(handles=elle, loc="lower left", fontsize=7, framealpha=0.9)
    ax.set_title("Uygun kıyılar: bizim model (rastgele orman) ve OBIS mpaeu (ensemble)", fontsize=10)
    v = lambda x: f"{x:.2f}".replace(".", ",")
    metin = (f"Karşılaştırılan hücre: {ana['n']}\n"
             f"Jaccard {v(ana['jaccard'])} (şansla {v(ana['jaccard_sans'])}) · κ {v(ana['kappa'])}\n"
             "Bağımsız doğrulama değildir:\nikisi de aynı OBIS/GBIF kayıtlarını kullanıyor.")
    ax.text(0.99, 0.99, metin, transform=ax.transAxes, ha="right", va="top", fontsize=7,
            bbox=dict(boxstyle="round", fc="white", ec="#888888", alpha=0.92))
    fig.tight_layout()
    fig.savefig(yol)
    plt.close(fig)


def calistir(kok=HAM):
    from scipy.stats import spearmanr
    esk = pd.read_parquet(_yol("esikler", kok)).set_index("model").loc["ensemble"]
    esik = {"ana": float(esk.max_spec_sens), "p10": float(esk.p10)}
    log = json.loads(_yol("log", kok).read_text(encoding="utf-8"))
    pred, mask = raster_oku(_yol("tahmin", kok)), raster_oku(_yol("maske", kok))
    sutun = ["lat", "lon", "var", "turkiye", "marmara", "orman_uygunluk_bugun", "orman_uygun_bugun"]
    hucre = pd.read_csv(DATA / "senaryo_hucre.csv")[sutun]
    t = hucre_tablosu(hucre, pred, mask, esik)
    t["mpaeu_uygun_ayni_sayida"] = ayni_sayida(t.mpaeu_ort, t.orman_uygun_bugun)
    t["kategori"] = kategori(t)
    ana = olculer(t.orman_uygun_bugun, t.mpaeu_uygun)
    ana["okuma"] = okuma(ana)
    ok = t.mpaeu_ort.notna()
    rho = spearmanr(t.orman_uygunluk_bugun[ok], t.mpaeu_ort[ok])
    onem = pd.read_parquet(_yol("onem", kok))
    sonuc = {
        "tasarim": "docs/analiz-mpaeu.md (commit f11f012)",
        "mpaeu": {"taxonid": TAXON, "model_tarihi": log["model_date"][0][0], "obissdm": log["obissdm_version"][0][0],
                  "katman": "ensemble, current, 1. bant", "maske": MASKE_ADI, "esik_max_spec_sens": esik["ana"],
                  "esik_p10": esik["p10"], "degiskenler": [v[0] for v in log["model_details"]["variables"]],
                  "derinlik_katmani": log["hab_depth"][0][0], "nokta": log["model_fit_points"][0][0],
                  "blok_derece": log["model_details"]["block_size"][0][0],
                  "degisken_onemi": {r.variable: r.mean for r in onem.itertuples()},
                  "dosyalar": {ad: {"yol": DOSYALAR[ad], "sha256": sha(_yol(ad, kok))} for ad in DOSYALAR}},
        "hucre": {"kiyi": int(len(t)), "karsilastirilabilen": int(ok.sum()),
                  "karsilastirilamaz": int((~ok).sum()),
                  "gecerli_piksel_ortanca": float(t.mpaeu_gecerli_piksel[ok].median())},
        "ana": ana,
        "spearman": {"rho": round(float(rho.statistic), 4), "n": int(ok.sum())},
        "duyarlilik": {ad: {**olculer(t.orman_uygun_bugun, t[s]), "okuma": okuma(olculer(t.orman_uygun_bugun, t[s]))}
                       for ad, s in {"A_maskesiz": "mpaeu_uygun_maskesiz", "B_gevsek": "mpaeu_uygun_gevsek",
                                     "C_ayni_sayida": "mpaeu_uygun_ayni_sayida", "D_p10": "mpaeu_uygun_p10"}.items()},
        "betimleme": betimle(t),
    }
    return t, sonuc


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--indir", action="store_true", help="mpaeu dosyalarını data/raw/mpaeu/ altına indir")
    a = p.parse_args()
    if a.indir:
        indir()
        sys.exit(0)
    t, s = calistir()
    yuvarla = {c: 4 for c in ("mpaeu_ort", "mpaeu_uygun_pay", "mpaeu_ort_maskesiz")}
    t.round(yuvarla).to_csv(CSV, index=False)
    JSON.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    sekil(t, s["ana"])
    print(json.dumps({k: s[k] for k in ("hucre", "ana", "spearman")}, ensure_ascii=False, indent=1))
    for ad, o in s["duyarlilik"].items():
        print(ad, {k: o[k] for k in ("jaccard", "jaccard_sans", "kappa", "mpaeu_oran", "okuma")})
