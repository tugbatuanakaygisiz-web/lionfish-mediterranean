"""Tür dağılım modeli karşılaştırması (#18): MaxEnt eşdeğeri, rastgele orman, lojistik regresyon.

Tasarım: docs/analiz-model.md §2 (AUC'ye bakılmadan yazıldı).
Girdiler: data/temiz_kayitlar.csv, data/sicaklik_degiskenleri.csv, data/kara_maskesi.npz,
          data/arka_plan_hucre.csv ve data/arka_plan.csv (arka_plan.py üretir)
Çıktılar: data/model_sonuclari.json (özet), data/model_tekrarlar.csv (tekrar başına AUC ve TSS)
Hat sırası: 03 → 05 → arka_plan → … → model (sonuclar.json'a dokunmaz).
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ayarlar import DATA

_HERE = Path(__file__).resolve().parent


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, _HERE / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


analiz = _yukle("analiz", "04_analiz.py")
MARMARA = _yukle("olcutler", "olcutler.py").MARMARA

DONEM = analiz.RECENT
DEGISKENLER = ["kis_min", "agustos_ort", "log_sig_nokta_50m"]
TEKRAR = 200
TOHUM = 0
N_FOLDS = analiz.N_FOLDS
ARKA_PLAN_AGIRLIK = 100.0  # maxnet varsayılanı
MAXENT_C = 1.0
MENTESE_YUZDELIK = np.arange(10, 91, 10)
MODELLER = ["maxent", "rastgele_orman", "lojistik"]
N_IS = 4  # paralel tekrar sayısı; bilgisayarı yormasın


# --- Veri ---
def hucre_degiskenleri(degiskenler, sea):
    """Hücre başına 2016–2025 ortalamaları ve sığ nokta sayısının logaritması."""
    d = degiskenler[degiskenler.yil.between(*DONEM)]
    x = d.groupby(["lat", "lon"])[["kis_min", "agustos_ort", "sig_nokta_50m"]].mean().reset_index()
    x["log_sig_nokta_50m"] = np.log1p(x.sig_nokta_50m.fillna(0))
    return sea[["cell", "lat", "lon"]].merge(x[["lat", "lon"] + DEGISKENLER[:2] + ["log_sig_nokta_50m"]],
                                             on=["lat", "lon"])


def marmara_mi(lat, lon):
    return (np.asarray(lat) >= MARMARA["lat_min"]) & (np.asarray(lon) >= MARMARA["lon_min"]) \
        & (np.asarray(lon) <= MARMARA["lon_max"])


def tablolar(hucre, hx, nokta, marmarasiz=False, degiskenler=None):
    """Kıyı hücresi tablosu (eski yöntem: hepsi), ana tablo (çabası olan hücreler) ve arka plan noktaları."""
    degiskenler = DEGISKENLER if degiskenler is None else degiskenler
    t = hucre[["cell", "lat", "lon", "hedef_grup_kayit", "aslan_baligi_kayit"]].merge(
        hx[["cell"] + degiskenler], on="cell")
    t["var"] = (t.aslan_baligi_kayit > 0).astype(int)
    t["blok"] = analiz.spatial_blocks(t)
    if marmarasiz:
        t = t[~marmara_mi(t.lat, t.lon)]
    t = t.sort_values("cell").reset_index(drop=True)
    ana = t[(t["var"] == 1) | (t.hedef_grup_kayit > 0)].reset_index(drop=True)
    bg = nokta[["cell"]].merge(t[["cell", "blok"] + degiskenler], on="cell")  # Marmara'sızda düşenler çıkar
    return t, ana, bg


# --- Modeller ---
def ozellikler(X, knots):
    """MaxEnt öznitelikleri: doğrusal, karesel, menteşe (ölçeklenmiş değişkenlerde)."""
    parca = [X, X ** 2]
    for j in range(X.shape[1]):
        parca.append(np.maximum(0.0, X[:, [j]] - knots[j][None, :]))
    return np.hstack(parca)


class MaxentEsdegeri:
    """Ağırlıklı, L1 cezalı lojistik (Fithian ve Hastie 2013; maxnet yolu). Skor = doğrusal tahmin."""

    def fit(self, Xp, Xb, wb):
        X = np.vstack([Xp, Xb])
        self.sc = StandardScaler().fit(X)
        Z = self.sc.transform(X)
        self.knots = [np.percentile(Z[:, j], MENTESE_YUZDELIK) for j in range(Z.shape[1])]
        y = np.r_[np.ones(len(Xp)), np.zeros(len(Xb))]
        w = np.r_[np.ones(len(Xp)), np.asarray(wb, dtype=float)]
        self.m = LogisticRegression(l1_ratio=1.0, solver="liblinear", C=MAXENT_C, max_iter=1000,
                                    random_state=TOHUM)
        self.m.fit(ozellikler(Z, self.knots), y, sample_weight=w)
        return self

    def skor(self, X):
        return self.m.decision_function(ozellikler(self.sc.transform(X), self.knots))


def _lojistik():
    return make_pipeline(StandardScaler(), LogisticRegression())


def _orman():
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=1)


def tss_esigi(y, s):
    """Eğitim verisinde TSS'yi en büyük yapan eşik."""
    fpr, tpr, thr = roc_curve(y, s)
    return thr[np.argmax(tpr - fpr)]


def tss(y, s, esik):
    p = s >= esik
    return p[y == 1].mean() + (~p[y == 0]).mean() - 1


def egit(yontem, tr, bg_tr):
    """Üç modeli eğitim hücreleriyle kurar. Döner: {model: skor fonksiyonu}."""
    X, y = tr[DEGISKENLER].values, tr["var"].values
    lj = _lojistik().fit(X, y)
    rf = _orman().fit(X, y)
    Xp = X[y == 1]
    if yontem == "ana":
        mx = MaxentEsdegeri().fit(Xp, bg_tr[DEGISKENLER].values, np.full(len(bg_tr), ARKA_PLAN_AGIRLIK))
    else:  # eski: her kıyı hücresinden bir arka plan noktası
        mx = MaxentEsdegeri().fit(Xp, X, np.full(len(X), ARKA_PLAN_AGIRLIK))
    return {"maxent": mx.skor,
            "rastgele_orman": lambda Z: rf.predict_proba(Z)[:, 1],
            "lojistik": lambda Z: lj.predict_proba(Z)[:, 1]}


def _iki_sinif(*ys):
    return all(len(set(y)) == 2 for y in ys)


def bir_tekrar(t, ana, bg, fold_of_blok):
    """Bir rastgele blok bölümlemesi. Döner: {(yontem, test, model): (auc, tss)} bölüm ortalamaları."""
    f_t, f_a, f_b = (np.array([fold_of_blok[b] for b in d.blok]) for d in (t, ana, bg))
    birikim = {}
    for j in range(N_FOLDS):
        a_tr, a_te = ana[f_a != j], ana[f_a == j]
        t_tr, t_te = t[f_t != j], t[f_t == j]
        isler = []
        if _iki_sinif(a_tr["var"], a_te["var"]):
            isler.append(("ana", a_tr, bg[f_b != j], [("ana", a_te)]))
        if _iki_sinif(t_tr["var"], t_te["var"]):
            testler = [("kendi", t_te)] + ([("ana", a_te)] if _iki_sinif(a_te["var"]) else [])
            isler.append(("eski", t_tr, None, testler))
        for yontem, tr, bg_tr, testler in isler:
            sk = egit(yontem, tr, bg_tr)
            for ad, s in sk.items():
                esik = tss_esigi(tr["var"].values, s(tr[DEGISKENLER].values))
                for test_ad, te in testler:
                    st, yt = s(te[DEGISKENLER].values), te["var"].values
                    birikim.setdefault((yontem, test_ad, ad), []).append(
                        (roc_auc_score(yt, st), tss(yt, st, esik)))
    return {k: tuple(np.mean(v, axis=0)) for k, v in birikim.items()}


def degerlendir(t, ana, bg, tekrar=TEKRAR, seed=TOHUM, n_jobs=N_IS):
    """Bütün tekrarlar; bölümlemeler tohum 0'lı tek diziden önceden çekilir (paralellik sonucu değiştirmez)."""
    rng = np.random.default_rng(seed)
    bloklar = np.unique(t.blok)
    folds = [dict(zip(bloklar, rng.permutation(len(bloklar)) % N_FOLDS)) for _ in range(tekrar)]
    sonuc = Parallel(n_jobs=n_jobs)(delayed(bir_tekrar)(t, ana, bg, f) for f in folds)
    rows = [{"tekrar": i, "yontem": k[0], "test": k[1], "model": k[2], "auc": v[0], "tss": v[1]}
            for i, r in enumerate(sonuc) for k, v in r.items()]
    return pd.DataFrame(rows)


# --- Ek koşular (sonradan, #18): duyarlılık (A, B) ve ikinci deneme (§3) ---
# Bölümlemeler degerlendir() ile aynı diziden çekilir: aynı tohum ve aynı bloklar → aynı bölümler.
EK_KOSULAR = {
    "maxent_bg_hucre": "MaxEnt eşdeğeri; var hücre başına bir, arka plan hedef-grup hücresi başına bir (duyarlılık A)",
    "maxent_var_kayit": "MaxEnt eşdeğeri; var kayıt başına, arka plan 10.000 nokta (duyarlılık A; ikinci denemenin MaxEnt'i)",
    "yalniz_caba": "Yalnız gözlem çabası: log(1 + hedef-grup kaydı) ile lojistik (duyarlılık B)",
    "rastgele_orman": "Rastgele orman (ayarlar ilk denemeyle aynı)",
    "lojistik": "Lojistik regresyon (ayarlar ilk denemeyle aynı)",
}


def ek_skorlar(tr, bg_tr, degiskenler, kosular):
    """Eğitim hücreleriyle istenen koşuları kurar. Döner: {koşu: skor fonksiyonu (test tablosu → skor)}."""
    X, y = tr[degiskenler].values, tr["var"].values
    out = {}
    if "maxent_bg_hucre" in kosular:
        Xb = tr.loc[tr.hedef_grup_kayit > 0, degiskenler].values
        m = MaxentEsdegeri().fit(X[y == 1], Xb, np.full(len(Xb), ARKA_PLAN_AGIRLIK))
        out["maxent_bg_hucre"] = lambda d, m=m: m.skor(d[degiskenler].values)
    if "maxent_var_kayit" in kosular:
        Xp = np.repeat(X[y == 1], tr.aslan_baligi_kayit.values[y == 1], axis=0)
        m = MaxentEsdegeri().fit(Xp, bg_tr[degiskenler].values, np.full(len(bg_tr), ARKA_PLAN_AGIRLIK))
        out["maxent_var_kayit"] = lambda d, m=m: m.skor(d[degiskenler].values)
    if "yalniz_caba" in kosular:
        c = lambda d: np.log1p(d[["hedef_grup_kayit"]].values.astype(float))
        m = _lojistik().fit(c(tr), y)
        out["yalniz_caba"] = lambda d, m=m: m.predict_proba(c(d))[:, 1]
    if "rastgele_orman" in kosular:
        m = _orman().fit(X, y)
        out["rastgele_orman"] = lambda d, m=m: m.predict_proba(d[degiskenler].values)[:, 1]
    if "lojistik" in kosular:
        m = _lojistik().fit(X, y)
        out["lojistik"] = lambda d, m=m: m.predict_proba(d[degiskenler].values)[:, 1]
    return out


def ek_tekrar(ana, bg, fold_of_blok, degiskenler, kosular):
    """Bir bölümleme, yalnız ana yöntem ve ana test hücreleri. Döner: {koşu: (auc, tss)} bölüm ortalamaları."""
    f_a, f_b = (np.array([fold_of_blok[b] for b in d.blok]) for d in (ana, bg))
    birikim = {}
    for j in range(N_FOLDS):
        tr, te = ana[f_a != j], ana[f_a == j]
        if not _iki_sinif(tr["var"], te["var"]):
            continue
        for ad, s in ek_skorlar(tr, bg[f_b != j], degiskenler, kosular).items():
            esik = tss_esigi(tr["var"].values, s(tr))
            st, yt = s(te), te["var"].values
            birikim.setdefault(ad, []).append((roc_auc_score(yt, st), tss(yt, st, esik)))
    return {k: tuple(np.mean(v, axis=0)) for k, v in birikim.items()}


def ek_degerlendir(t, ana, bg, degiskenler, kosular, tekrar=TEKRAR, seed=TOHUM, n_jobs=N_IS):
    rng = np.random.default_rng(seed)
    bloklar = np.unique(t.blok)
    folds = [dict(zip(bloklar, rng.permutation(len(bloklar)) % N_FOLDS)) for _ in range(tekrar)]
    sonuc = Parallel(n_jobs=n_jobs)(delayed(ek_tekrar)(ana, bg, f, degiskenler, kosular) for f in folds)
    return pd.DataFrame([{"tekrar": i, "yontem": "ana", "test": "ana", "model": k, "auc": v[0], "tss": v[1]}
                         for i, r in enumerate(sonuc) for k, v in r.items()])


def ozet(df):
    out = {}
    for (yontem, test, model), g in df.groupby(["yontem", "test", "model"], sort=False):
        e = {}
        for m in ("auc", "tss"):
            e[m] = {"ortanca": round(float(g[m].median()), 3),
                    "aralik95": [round(float(v), 3) for v in np.percentile(g[m], [2.5, 97.5])]}
        e["tekrar"] = int(len(g))
        out.setdefault(f"{yontem}_{test}", {})[model] = e
    return out


def h5(oz):
    ana = oz["marmarali"]["ana_ana"]
    en_iyi = max(MODELLER, key=lambda m: ana[m]["auc"]["ortanca"])
    v = ana[en_iyi]["auc"]["ortanca"]
    return {"en_iyi_model": en_iyi, "auc_ortanca": v, "esik": 0.75, "tuttu": bool(v >= 0.75)}


def main():
    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    hx = hucre_degiskenleri(degiskenler, sea)
    hucre = pd.read_csv(DATA / "arka_plan_hucre.csv")
    nokta = pd.read_csv(DATA / "arka_plan.csv")
    res, tum = {"degiskenler": DEGISKENLER, "tekrar": TEKRAR, "tohum": TOHUM}, []
    for ad, mz in (("marmarali", False), ("marmarasiz", True)):
        t, ana, bg = tablolar(hucre, hx, nokta, marmarasiz=mz)
        df = degerlendir(t, ana, bg).assign(veri=ad)
        tum.append(df)
        res[ad] = {"kiyi_hucre": int(len(t)), "kiyi_var": int(t["var"].sum()),
                   "ana_hucre": int(len(ana)), "ana_var": int(ana["var"].sum()),
                   "arka_plan_nokta": int(len(bg)), **ozet(df)}
    res["h5"] = h5(res)
    tum = pd.concat(tum, ignore_index=True)
    tum[["auc", "tss"]] = tum[["auc", "tss"]].round(4)
    tum[["veri", "yontem", "test", "model", "tekrar", "auc", "tss"]].to_csv(DATA / "model_tekrarlar.csv", index=False)
    (DATA / "model_sonuclari.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    for ad in ("marmarali", "marmarasiz"):
        for k in ("ana_ana", "eski_ana", "eski_kendi"):
            for m in MODELLER:
                e = res[ad][k][m]
                print(f"{ad:10s} {k:10s} {m:15s} AUC {e['auc']['ortanca']:.3f} {e['auc']['aralik95']} "
                      f"TSS {e['tss']['ortanca']:.3f} {e['tss']['aralik95']}")
    print("H-5:", res["h5"])


EK_DOSYA = "model_ek_tekrarlar.csv"


def _ek_kaydet(df, deneme, anahtar, ozet_ek):
    """Ek koşuları model_ek_tekrarlar.csv'ye (aynı deneme yeniden yazılır) ve model_sonuclari.json'a ekler."""
    yol = DATA / EK_DOSYA
    df = df.assign(deneme=deneme)
    df[["auc", "tss"]] = df[["auc", "tss"]].round(4)
    if yol.exists():
        eski = pd.read_csv(yol)
        df = pd.concat([eski[eski.deneme != deneme], df], ignore_index=True)
    df[["deneme", "veri", "yontem", "test", "model", "tekrar", "auc", "tss"]].to_csv(yol, index=False)
    res = json.loads((DATA / "model_sonuclari.json").read_text(encoding="utf-8"))
    res[anahtar] = ozet_ek
    (DATA / "model_sonuclari.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")


def _ek_ozet(df):
    out = {}
    for (veri, model), g in df.groupby(["veri", "model"], sort=False):
        out.setdefault(veri, {})[model] = {
            m: {"ortanca": round(float(g[m].median()), 3),
                "aralik95": [round(float(v), 3) for v in np.percentile(g[m], [2.5, 97.5])]} for m in ("auc", "tss")}
        out[veri][model]["tekrar"] = int(len(g))
    return out


def duyarlilik():
    """Sonradan duyarlılık (#18, A ve B): ilk denemenin değişkenleriyle, ilk sonucu değiştirmez."""
    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    hx = hucre_degiskenleri(degiskenler, sea)
    hucre, nokta = pd.read_csv(DATA / "arka_plan_hucre.csv"), pd.read_csv(DATA / "arka_plan.csv")
    parca = []
    for ad, mz, kos in (("marmarali", False, ["maxent_bg_hucre", "maxent_var_kayit", "yalniz_caba"]),
                        ("marmarasiz", True, ["yalniz_caba"])):
        t, ana, bg = tablolar(hucre, hx, nokta, marmarasiz=mz)
        parca.append(ek_degerlendir(t, ana, bg, DEGISKENLER, kos).assign(veri=ad))
    df = pd.concat(parca, ignore_index=True)
    oz = _ek_ozet(df)
    _ek_kaydet(df, "duyarlilik", "duyarlilik", {"aciklama": {k: EK_KOSULAR[k] for k in df.model.unique()}, **oz})
    print(json.dumps(oz, indent=1, ensure_ascii=False))


ADAYLAR_IKINCI = ["kis_min", "agustos_ort", "log_sig_nokta_50m", "tuzluluk", "log_klorofil"]  # önem sırası (§3)
KORELASYON_SINIRI = 0.7


def degisken_sec(tablo, adaylar=ADAYLAR_IKINCI, sinir=KORELASYON_SINIRI):
    """Önem sırasıyla: aday, kalan her değişkenle |Spearman| < sinir ise kalır. Döner: (kalanlar, korelasyon)."""
    r = tablo[adaylar].corr("spearman")
    kalan = []
    for a in adaylar:
        if all(abs(r.loc[a, k]) < sinir for k in kalan):
            kalan.append(a)
    return kalan, r


def eslestirilmis_fark(ikinci, ilk):
    """Aynı bölümlemelerde ikinci − ilk (tekrar numarasıyla eşleşir). Döner: ortanca ve %95 aralık."""
    d = ikinci.set_index("tekrar").auc - ilk.set_index("tekrar").auc
    d = d.dropna()
    return {"ortanca": round(float(d.median()), 3),
            "aralik95": [round(float(v), 3) for v in np.percentile(d, [2.5, 97.5])],
            "ikinci_daha_iyi_pay": round(float((d > 0).mean()), 3), "tekrar": int(len(d))}


def ikinci():
    """İkinci, önceden yazılmış deneme (§3). İlk sonucu yeniden hesaplamaz; ondan eşleştirilmiş fark alır."""
    rec_raw, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    ek = pd.read_csv(DATA / "ek_degiskenler.csv")
    hx = hucre_degiskenleri(degiskenler, sea).merge(ek[["lat", "lon", "tuzluluk", "log_klorofil"]],
                                                     on=["lat", "lon"], how="left")
    hucre, nokta = pd.read_csv(DATA / "arka_plan_hucre.csv"), pd.read_csv(DATA / "arka_plan.csv")
    kiyi = hucre[["cell"]].merge(hx, on="cell")
    secilen, r = degisken_sec(kiyi)
    kos = ["maxent_var_kayit", "rastgele_orman", "lojistik"]
    parca = []
    for ad, mz in (("marmarali", False), ("marmarasiz", True)):
        t, ana, bg = tablolar(hucre, hx, nokta, marmarasiz=mz, degiskenler=secilen)
        parca.append(ek_degerlendir(t, ana, bg, secilen, kos).assign(veri=ad))
    df = pd.concat(parca, ignore_index=True)
    df["model"] = df.model.replace({"maxent_var_kayit": "maxent"})
    oz = _ek_ozet(df)
    ilk = pd.read_csv(DATA / "model_tekrarlar.csv")
    ilk = ilk[(ilk.yontem == "ana") & (ilk.test == "ana")]
    duy = pd.read_csv(DATA / EK_DOSYA)
    duy = duy[duy.deneme == "duyarlilik"]
    fark = {}
    for veri in ("marmarali", "marmarasiz"):
        for m in MODELLER:
            fark.setdefault(veri, {})[m] = eslestirilmis_fark(
                df[(df.veri == veri) & (df.model == m)], ilk[(ilk.veri == veri) & (ilk.model == m)])
        a2 = duy[(duy.veri == veri) & (duy.model == "maxent_var_kayit")]
        if len(a2):
            fark[veri]["maxent_a2_karsi"] = eslestirilmis_fark(df[(df.veri == veri) & (df.model == "maxent")], a2)
    en_iyi = max(MODELLER, key=lambda m: oz["marmarali"][m]["auc"]["ortanca"])
    v = oz["marmarali"][en_iyi]["auc"]["ortanca"]
    res = {"adaylar": ADAYLAR_IKINCI, "degiskenler": secilen,
           "korelasyon_spearman": r.round(3).to_dict(), **oz, "fark_ikinci_eksi_ilk": fark,
           "h5": {"en_iyi_model": en_iyi, "auc_ortanca": v, "esik": 0.75, "tuttu": bool(v >= 0.75)}}
    _ek_kaydet(df, "ikinci", "ikinci_deneme", res)
    print("Değişkenler:", secilen)
    print(json.dumps({k: res[k] for k in ("marmarali", "marmarasiz", "fark_ikinci_eksi_ilk", "h5")},
                     indent=1, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--duyarlilik" in sys.argv[1:]:
        duyarlilik()
    elif "--ikinci" in sys.argv[1:]:
        ikinci()
    else:
        main()
