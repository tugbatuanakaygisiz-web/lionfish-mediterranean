"""Simülasyondaki puanın nedenleri: her kıyı hücresinde beş değişkenin tahmine katkısı → data/simulasyon_neden.csv.

Puanın kendisi burada hesaplanmaz; data/senaryo_hucre.csv'deki orman_uygunluk_bugun'dür (#20).
Katkı = Shapley değeri: değişkenin bilinmesinin tahmini ortalama ne kadar değiştirdiği (bütün 32 alt küme, tam hesap;
bilinmeyen değişkenler rastgele REFERANS kıyı hücresinden doldurulur). Puandaki gibi, her hücreye kendi bloğunu
görmemiş modeller bakar (senaryo.py'nin ilk BOLUMLEME bölümlemesi, tohum 0). Katkıların toplamı + taban, bu
modellerin ortalama tahminidir; 200 bölümlemenin ortancası olan puandan biraz sapar (denetim: ORTALAMA_SAPMA).
"""
from itertools import combinations
from math import factorial

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import senaryo as sn
from ayarlar import DATA

CIKTI = DATA / "simulasyon_neden.csv"
BOLUMLEME = 10
REFERANS = 80
ORTALAMA_SAPMA = 0.03


def shapley(f, X, ref):
    """X'in her satırı için değişken katkıları ve taban değer; f: satırlar → tahmin."""
    n, p = X.shape
    v = {}
    for k in range(p + 1):
        for s in combinations(range(p), k):
            Z = np.repeat(ref[None], n, axis=0)
            Z[:, :, list(s)] = X[:, None, list(s)]
            v[s] = f(Z.reshape(-1, p)).reshape(n, -1).mean(axis=1)
    phi = np.zeros((n, p))
    for j in range(p):
        for s in v:
            if j not in s:
                w = factorial(len(s)) * factorial(p - len(s) - 1) / factorial(p)
                phi[:, j] += w * (v[tuple(sorted(s + (j,)))] - v[s])
    return phi, v[()]


def _bolum(X, blok, ana_X, ana_y, ana_blok, ref, folds, j):
    hucre = np.array([folds[b] for b in blok]) == j
    sec = np.array([folds[b] for b in ana_blok]) != j
    if not hucre.any() or not sn.md._iki_sinif(ana_y[sec]):
        return None
    m = sn.md._orman().fit(ana_X[sec], ana_y[sec])
    return np.flatnonzero(hucre), *shapley(lambda Z: m.predict_proba(Z)[:, 1], X[hucre], ref)


def main():
    v = sn.hazirla()
    t, ana, ad = v["t"], v["ana"], v["secilen"]
    X = v["X_iklim"]["bugun"]
    ref = X[np.random.default_rng(0).choice(len(X), REFERANS, replace=False)]
    ana_X, ana_y, ana_blok = ana[ad].values, ana["var"].values, ana.blok.values
    isler = [(f, j) for f in sn.bolumlemeler(np.unique(t.blok), tekrar=BOLUMLEME) for j in range(sn.md.N_FOLDS)]
    sonuc = Parallel(n_jobs=sn.md.N_IS)(delayed(_bolum)(X, t.blok.values, ana_X, ana_y, ana_blok, ref, f, j)
                                        for f, j in isler)
    phi, taban, say = np.zeros(X.shape), np.zeros(len(X)), np.zeros(len(X))
    for r in filter(None, sonuc):
        phi[r[0]] += r[1]
        taban[r[0]] += r[2]
        say[r[0]] += 1
    phi, taban = phi / say[:, None], taban / say
    puan = t[["lat", "lon"]].merge(pd.read_csv(DATA / "senaryo_hucre.csv"), on=["lat", "lon"]).orman_uygunluk_bugun
    sapma = np.abs(phi.sum(axis=1) + taban - puan.values)
    print(f"puandan sapma: ortalama {sapma.mean():.3f}, en büyük {sapma.max():.3f}")
    assert sapma.mean() < ORTALAMA_SAPMA
    out = t[["lat", "lon"]].copy()
    for j, a in enumerate(ad):
        out[a] = X[:, j].round(4)
    for j, a in enumerate(ad):
        out["katki_" + a] = phi[:, j].round(4)
    out["taban"] = taban.round(4)
    out.to_csv(CIKTI, index=False, lineterminator="\n")


if __name__ == "__main__":
    main()
