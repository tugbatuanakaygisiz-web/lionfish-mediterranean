"""H2 testi: literatür hücreleri (#21).

Tasarım: docs/analiz-model.md §6 (sonuca bakılmadan yazıldı ve itildi, commit 65ea894).
Model yalnız GBIF ve OBIS kayıtlarıyla kurulur (LITERATUR kayıtları `var`'dan çıkar); ikinci denemenin rastgele
ormanı (§3), düzeltilmiş (hedef-grup yokluğu) ve düzeltilmemiş (eski: bütün kıyı hücreleri) yan yana.
Puan: hücrenin kendi bloğunu görmemiş modelin tahmini, 200 bölümlemede ortanca (§4, §5 ile aynı yol).
Test: tek yönlü Mann–Whitney, literatür hücreleri > öteki Türkiye kıyı hücreleri; ölçüt p < 0,05.
Girdiler: data/temiz_kayitlar.csv, data/sicaklik_degiskenleri.csv, data/kara_maskesi.npz, data/ek_degiskenler.csv,
          data/arka_plan_hucre.csv, data/arka_plan.csv, data/uygunluk_hucre.csv (denetim)
Çıktılar: data/h2_hucre.csv (Türkiye kıyı hücreleri), data/h2_sonuclari.json
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import mannwhitneyu

from ayarlar import DATA

_HERE = Path(__file__).resolve().parent


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, _HERE / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sn = _yukle("senaryo", "senaryo.py")
md = sn.md
analiz = md.analiz

LITERATUR = "LITERATUR"
OLCUT = 0.05
MODEL = {"duzeltilmis": "ana", "duzeltilmemis": "eski"}
KUMELER = ["bagimsiz", "tumu"]
KARSILASTIRMA = ["marmarasiz", "marmarali"]
ANA = ("duzeltilmis", "bagimsiz", "marmarasiz")  # önceden yazılan ana satır (§6)


# --- Kayıtlar ---
def donem_kayitlari(rec_raw, sea, donem=md.DONEM):
    """arka_plan.py'deki yol: hücreye bağla, filter_records, 2016–2025."""
    rec = analiz.filter_records(analiz.assign_cells(rec_raw, sea))
    return rec[rec.yil.between(*donem)].copy()


def kayit_sayisi(hucre, rec, literatursuz=True):
    """Hücre tablosunda aslan_baligi_kayit'ı yeniden sayar; literatursuz ise LITERATUR kayıtları sayılmaz."""
    r = rec[rec.kaynak != LITERATUR] if literatursuz else rec
    h = hucre.copy()
    h["aslan_baligi_kayit"] = h.cell.map(r.cell.value_counts()).fillna(0).astype(int)
    return h


def literatur_hucreleri(rec, hucreler):
    """Veri tabanında eşi olmayan literatür kayıtlarının düştüğü hücreler (hucreler içinden).

    Döner: (hücre → bu kayıtların sayısı, hücre → GBIF/OBIS kaydı sayısı) iki Series.
    """
    esi_yok = rec[(rec.kaynak == LITERATUR) & ~rec.veritabaninda_esi.astype(bool)]
    esi_yok = esi_yok[esi_yok.cell.isin(hucreler)]
    lit = esi_yok.cell.value_counts().sort_index()
    db = rec[rec.kaynak != LITERATUR].cell.value_counts()
    return lit, db.reindex(lit.index).fillna(0).astype(int)


def bagimsiz_mi(literatur_kayit, gbif_obis_kayit):
    """Bağımsız literatür hücresi: veri tabanında eşi olmayan literatür kaydı var VE aynı dönemde
    (2016–2025, model dönemi) GBIF/OBIS kaydı yok. Dönem dışındaki GBIF/OBIS kaydına bakılmaz (#43)."""
    return (np.asarray(literatur_kayit) > 0) & (np.asarray(gbif_obis_kayit) == 0)


# --- Puan ---
def _tek_bolumleme(X, t_blok, tr_X, tr_y, tr_blok, folds):
    p, _ = sn.bolum_tahmini({"bugun": X}, t_blok, tr_X, tr_y, tr_blok, folds, md._orman)
    return p["bugun"]


def blok_disi_puan(t, ana, degiskenler, yontem, folds, n_jobs=md.N_IS):
    """Her kıyı hücresi için, kendi bloğunu görmemiş ormanın tahmini; bölümlemelerde ortanca.

    yontem "ana": eğitim = model hücreleri (hedef-grup yokluğu); "eski": eğitim = bütün kıyı hücreleri.
    Döner: (ortanca, tahmin sayısı) hücre başına.
    """
    tr = ana if yontem == "ana" else t
    args = (t[degiskenler].values, t.blok.values, tr[degiskenler].values, tr["var"].values, tr.blok.values)
    P = np.vstack(Parallel(n_jobs=n_jobs)(delayed(_tek_bolumleme)(*args, f) for f in folds))
    return np.nanmedian(P, axis=0), np.isfinite(P).sum(axis=0)


# --- Test ---
def mw_satiri(puan_lit, puan_kars):
    """Tek yönlü Mann–Whitney (literatür > karşılaştırma) ve etki büyüklüğü."""
    x, y = np.asarray(puan_lit, float), np.asarray(puan_kars, float)
    r = mannwhitneyu(x, y, alternative="greater")
    n1, n2 = len(x), len(y)
    return {"n_literatur": n1, "n_karsilastirma": n2, "U": float(r.statistic), "p": float(r.pvalue),
            "auc": float(r.statistic) / (n1 * n2), "ortanca_literatur": float(np.median(x)),
            "ortanca_karsilastirma": float(np.median(y)), "ortanca_farki": float(np.median(x) - np.median(y)),
            "p_olcutu_gecti": bool(r.pvalue < OLCUT)}


def satirlar(tr, puanlar):
    """tr: Türkiye kıyı hücreleri (literatur, bagimsiz, marmara sütunlarıyla). puanlar: {model: dizi, tr sırasıyla}.

    Döner: sekiz satırlık liste (model × küme × karşılaştırma).
    """
    kume = {"bagimsiz": tr.bagimsiz.values.astype(bool), "tumu": tr.literatur.values.astype(bool)}
    kars = ~tr.literatur.values.astype(bool)
    marm = tr.marmara.values.astype(bool)
    out = []
    for m in MODEL:
        p = np.asarray(puanlar[m])
        for k in KUMELER:
            for kd in KARSILASTIRMA:
                sec_l = kume[k] & (~marm if kd == "marmarasiz" else True)
                sec_k = kars & (~marm if kd == "marmarasiz" else True)
                out.append({"model": m, "kume": k, "karsilastirma": kd, "ana": (m, k, kd) == ANA,
                            **mw_satiri(p[sec_l], p[sec_k])})
    return out


def karar(satir_listesi):
    a = next(s for s in satir_listesi if s["ana"])
    return {"h2": "desteklendi" if a["p_olcutu_gecti"] else "desteklenmedi",
            "yon_h2_ile_uyumlu": bool(a["auc"] > 0.5), "betimleyici": True,
            "ana_satir": {"model": ANA[0], "kume": ANA[1], "karsilastirma": ANA[2]}}


def yuzdelik_sira(deger, dagilim):
    return float((np.asarray(dagilim) <= deger).mean() * 100)


# --- Ana akış ---
def main():
    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    ek = pd.read_csv(DATA / "ek_degiskenler.csv")[["lat", "lon", "tuzluluk", "log_klorofil"]]
    hx = md.hucre_degiskenleri(degiskenler, sea).merge(ek, on=["lat", "lon"], how="left")
    hucre, nokta = pd.read_csv(DATA / "arka_plan_hucre.csv"), pd.read_csv(DATA / "arka_plan.csv")
    secilen, _ = md.degisken_sec(hucre[["cell"]].merge(hx, on="cell"))
    rec = donem_kayitlari(rec_raw, sea)

    # Denetim: literatür dahil sayım arka_plan_hucre.csv ile aynı; dahil puan uygunluk_hucre.csv ile aynı
    dahil = kayit_sayisi(hucre, rec, literatursuz=False)
    assert (dahil.aslan_baligi_kayit.values == hucre.aslan_baligi_kayit.values).all(), "kayıt sayımı farklı"
    t0, ana0, _ = md.tablolar(dahil, hx, nokta, degiskenler=secilen)
    folds = sn.bolumlemeler(np.unique(t0.blok))
    u0, _ = blok_disi_puan(t0, ana0, secilen, "ana", folds)
    u4 = pd.read_csv(DATA / "uygunluk_hucre.csv")
    k = t0[["lat", "lon"]].assign(u=u0).merge(u4, on=["lat", "lon"])
    assert len(k) == len(t0) and np.allclose(k.u, k.uygunluk, atol=1e-4), "§4 ile farklı"

    # Literatürsüz model
    h = kayit_sayisi(hucre, rec, literatursuz=True)
    t, ana, _ = md.tablolar(h, hx, nokta, degiskenler=secilen)
    assert (np.unique(t.blok) == np.unique(t0.blok)).all()
    puan, sayi = {}, {}
    for m, yontem in MODEL.items():
        puan[m], sayi[m] = blok_disi_puan(t, ana, secilen, yontem, folds)

    # Türkiye kıyı hücreleri ve literatür hücreleri
    tr_kara, _ = sn.turkiye_kara(mask)
    t = t.assign(turkiye=sn.turkiye_kiyi_hucreleri(t, mask, tr_kara), marmara=md.marmara_mi(t.lat, t.lon),
                 model_hucresi=t.cell.isin(ana.cell), **{f"puan_{m}": puan[m] for m in MODEL},
                 **{f"tahmin_sayisi_{m}": sayi[m] for m in MODEL})
    lit, db = literatur_hucreleri(rec, t.cell)
    t["literatur_kayit"] = t.cell.map(lit).fillna(0).astype(int)
    t["gbif_obis_kayit"] = t.aslan_baligi_kayit
    t["literatur"] = t.literatur_kayit > 0
    t["bagimsiz"] = bagimsiz_mi(t.literatur_kayit, t.gbif_obis_kayit)
    disari = t[t.literatur & ~t.turkiye]
    tr = t[t.turkiye].reset_index(drop=True)

    sat = satirlar(tr, {m: tr[f"puan_{m}"].values for m in MODEL})
    kr = karar(sat)
    kars = tr[~tr.literatur & ~tr.marmara]
    hucre_tablo = []
    for _, r in tr[tr.literatur].iterrows():
        hucre_tablo.append({"lat": r.lat, "lon": r.lon, "bagimsiz": bool(r.bagimsiz),
                            "literatur_kayit": int(r.literatur_kayit), "gbif_obis_kayit": int(r.gbif_obis_kayit),
                            "hedef_grup_kayit": int(r.hedef_grup_kayit), "model_hucresi": bool(r.model_hucresi),
                            **{f"puan_{m}": round(float(r[f"puan_{m}"]), 4) for m in MODEL},
                            **{f"yuzdelik_{m}_marmarasiz": round(yuzdelik_sira(r[f"puan_{m}"], kars[f"puan_{m}"]), 1)
                               for m in MODEL}})
    lit_tum = rec[(rec.kaynak == LITERATUR) & ~rec.veritabaninda_esi.astype(bool)]
    res = {
        "tasarim": "docs/analiz-model.md §6 (commit 65ea894)", "degiskenler": secilen,
        "bolumleme": len(folds), "tohum": md.TOHUM,
        "kayitlar": {"literatur_2016_2025": int((rec.kaynak == LITERATUR).sum()),
                     "literatur_esi_yok_2016_2025": int(len(lit_tum)),
                     "literatur_esi_yok_kiyi_hucresinde": int(t.literatur_kayit.sum())},
        "model": {"kiyi_hucre": int(len(t)), "kiyi_var_dahil": int(t0["var"].sum()),
                  "kiyi_var_literatursuz": int(t["var"].sum()), "model_hucre_dahil": int(len(ana0)),
                  "model_hucre_literatursuz": int(len(ana)), "model_var_literatursuz": int(ana["var"].sum()),
                  "en_az_tahmin": {m: int(sayi[m].min()) for m in MODEL}},
        "turkiye": {"kiyi_hucre": int(len(tr)), "marmara": int(tr.marmara.sum()),
                    "literatur_hucre": int(tr.literatur.sum()), "bagimsiz_literatur_hucre": int(tr.bagimsiz.sum()),
                    "literatur_hucre_marmara": int((tr.literatur & tr.marmara).sum()),
                    "karsilastirma": int((~tr.literatur).sum()),
                    "karsilastirma_marmarasiz": int((~tr.literatur & ~tr.marmara).sum()),
                    "turkiye_disi_literatur_hucre": int(len(disari))},
        "denetim": {"kayit_sayimi_arka_plan_ile_ayni": True, "dahil_puan_uygunluk_hucre_ile_ayni": True},
        "satirlar": [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()} for s in sat],
        "karar": kr, "literatur_hucreleri": hucre_tablo,
    }
    sut = ["lat", "lon", "marmara", "literatur", "bagimsiz", "literatur_kayit", "gbif_obis_kayit",
           "hedef_grup_kayit", "model_hucresi", "var"] + [f"puan_{m}" for m in MODEL] \
        + [f"tahmin_sayisi_{m}" for m in MODEL]
    out = tr[sut].copy()
    for c in ("marmara", "literatur", "bagimsiz", "model_hucresi"):
        out[c] = out[c].astype(int)
    for m in MODEL:
        out[f"puan_{m}"] = out[f"puan_{m}"].round(4)
    out.sort_values(["lat", "lon"]).to_csv(DATA / "h2_hucre.csv", index=False)
    (DATA / "h2_sonuclari.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("kayitlar", "model", "turkiye", "karar")}, indent=1, ensure_ascii=False))
    for s in res["satirlar"]:
        print(f"{s['model']:14s} {s['kume']:9s} {s['karsilastirma']:10s} n={s['n_literatur']}/{s['n_karsilastirma']} "
              f"AUC {s['auc']:.3f} p {s['p']:.4f} ortanca {s['ortanca_literatur']:.3f}-{s['ortanca_karsilastirma']:.3f}"
              f"{'  ANA' if s['ana'] else ''}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
