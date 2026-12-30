"""Simülasyondaki yıl yıl yayılma → data/simulasyon_yayilim.csv, data/simulasyon_yayilim.json.

Tasarım (sonuca bakılmadan yazıldı):
- Yer: 351 kıyı hücresi (senaryo_hucre.csv). Kayıtlar en yakın hücreye bağlanır (04_analiz.nearest_cell).
- Başlangıç: 2012'de kaydı olan hücreler (Lübnan). 1991–2009'daki dört tekil kayıt başlangıç sayılmaz.
- Kural: her yıl boş bir i hücresi 1 − exp(−b · s_i · Σ_j exp(−d_ij / L)) olasılıkla dolar; j dolu hücreler, d denizden
  gidilen uzaklık (km; 0,05°'lik kara maskesinde en kısa yol), s_i hücrenin puanı (0–1). Dolan hücre boşalmaz.
- Ayar: b ve L yalnız 2013–2018 kayıtlarıyla (en küçük Brier). Sınama: 2019–2025, ayara hiç girmeyen yıllar.
- Karşılaştırma yalnız bakılmış hücrelerde (arka_plan_hucre.csv: kayıtlı ya da başka türler için dalınmış).
- Rakipler aynı yıllarla ayarlanır: "halka" (Lübnan'dan sabit hızla büyüyen daire, denizden) ve "puansız" (s_i = 1);
  bir de "durgun" (2018'de ne varsa o kalır).
- İleri (2026–2035): 2025'e kadar gerçekten kaydı olan hücrelerden başlar; s_i sürgünün 9 sıcaklık adımından.
- Hücrenin yılı: 200 denemenin en az yarısında dolu olduğu ilk yıl. Tohum 0.
SONRADAN EKLENDİ (ilk sınama görüldükten sonra, tek değişiklik): yukarıdaki kural ("ilk_kural") 2019'dan sonra bakılmış
hücrelerin hepsini dolduruyordu. "model": aynı kural, ama modelin uygun bulmadığı hücreye (orman_uygun = 0) yerleşilemez.
Bu değişiklik sınama yıllarına bakılarak yapıldı; bu yüzden "model"in sınama sayıları iyimserdir.
Çekince: kayıt yılı varış yılı değildir; s_i 2016–2025 kayıtlarıyla kurulan modelden gelir (sınama tam bağımsız değil,
"puansız" satırı bunun için var); yumurta ve yavruları taşıyan akıntılar yok.
"""
import json

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from sklearn.metrics import roc_auc_score

import senaryo as sn
from ayarlar import DATA
from harita import analiz_kayitlari
from simulasyon_isinma import ADIMLAR, adim_adi

BAS, AYAR_SON, SON, ILERI_SON = 2012, 2018, 2025, 2035
DENEME = 200
MENZIL = [15, 25, 40, 60, 90, 130, 200, 300]            # L, km
SIDDET = np.geomspace(0.01, 10, 25)                     # b
HIZLAR = np.arange(20, 401, 10)                         # halka, km/yıl


def deniz_uzakligi(h, mask):
    """Hücreler arasında denizden en kısa yol (km); 8 komşulu 0,05° ızgara. Ulaşılamazsa sonsuz."""
    lats, lons, deniz = np.asarray(mask["lats"]), np.asarray(mask["lons"]), np.asarray(mask["grid"]) != 1
    no = np.full(deniz.shape, -1)
    no[deniz] = np.arange(deniz.sum())
    n, m = deniz.shape
    s, t, w = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        i, j = np.mgrid[0:n - di, max(0, -dj):m - max(0, dj)]
        i, j = i.ravel(), j.ravel()
        a, b = no[i, j], no[i + di, j + dj]
        v = (a >= 0) & (b >= 0)
        s.append(a[v]); t.append(b[v])
        w.append(np.hypot(di * 0.05 * 111, dj * 0.05 * 111 * np.cos(np.radians(lats[i[v]]))))
    s, t, w = map(np.concatenate, (s, t, w))
    g = coo_matrix((w, (s, t)), shape=(deniz.sum(),) * 2).tocsr()
    ii, jj = np.where(deniz)
    _, k = cKDTree(np.c_[lats[ii], lons[jj]]).query(h[["lat", "lon"]].values)
    return dijkstra(g, directed=False, indices=k)[:, k]


def yay(dolu, D, s, b, L, yil, rng_tohum=0, deneme=DENEME):
    """dolu: başlangıç (bool). Döner: yıl × hücre, o yıl sonunda dolu olma payı."""
    rng = np.random.default_rng(rng_tohum)
    K = np.exp(-D / L)
    np.fill_diagonal(K, 0)
    x = np.repeat(dolu[None], deneme, axis=0)
    out = []
    for _ in range(yil):
        p = 1 - np.exp(-b * s * (x.astype(float) @ K))
        x = x | (rng.random(x.shape) < p)
        out.append(x.mean(axis=0))
    return np.array(out)


def ilk_yil(P, bas):
    """Payın 0,5'e ulaştığı ilk yıl; ulaşmazsa 0."""
    v = P >= 0.5
    return np.where(v.any(axis=0), bas + v.argmax(axis=0), 0)


def main():
    h = pd.read_csv(DATA / "senaryo_hucre.csv")
    isi = h[["lat", "lon"]].merge(pd.read_csv(DATA / "simulasyon_isinma.csv"), on=["lat", "lon"], validate="1:1")
    ap = h[["lat", "lon"]].merge(pd.read_csv(DATA / "arka_plan_hucre.csv"), on=["lat", "lon"], validate="1:1")
    r = analiz_kayitlari()
    c, yakin = sn.analiz.nearest_cell(h[["lat", "lon"]].assign(cell=np.arange(len(h))), r.lat.values, r.lon.values)
    r = pd.DataFrame({"cell": c[yakin], "yil": r.yil.values[yakin]})
    r = r[r.yil.between(BAS, SON)]
    gercek = r.groupby("cell").yil.min().reindex(range(len(h))).fillna(0).astype(int).values
    bakilan = ((ap.arka_plan == 1) | (gercek > 0)).values
    yillar = np.arange(BAS + 1, SON + 1)
    Y = (gercek > 0) & (gercek <= yillar[:, None])
    ayar, sina = yillar <= AYAR_SON, yillar > AYAR_SON
    D = deniz_uzakligi(h, np.load(DATA / "kara_maskesi.npz"))
    bas = gercek == BAS
    puan = h.orman_uygunluk_bugun.values
    s = puan * h.orman_uygun_bugun.values

    def brier(P, yil):
        return float(((P - Y)[yil][:, bakilan] ** 2).mean())

    def ayarla(s_):
        return min(((brier(yay(bas, D, s_, b, L, len(yillar)), ayar), b, L) for L in MENZIL for b in SIDDET))[1:]

    ad = {}
    for isim, s_ in (("model", s), ("ilk_kural", puan), ("puansiz", np.ones(len(h)))):
        b, L = ayarla(s_)
        ad[isim] = (dict(b=round(float(b), 4), L_km=L), yay(bas, D, s_, b, L, len(yillar)))
    d0 = D[bas].min(axis=0)
    halka = lambda v: (d0 <= v * (yillar - BAS)[:, None]).astype(float)
    v = min((brier(halka(v), ayar), v) for v in HIZLAR)[1]
    ad["halka"] = (dict(km_yil=int(v)), halka(v))
    ad["durgun"] = ({}, np.where(sina[:, None], Y[ayar][-1], Y).astype(float))

    yeni = bakilan & ~Y[ayar][-1]          # 2018'e kadar kaydı olmayanlar
    sonuc = {"baslangic_hucre": int(bas.sum()), "bakilan": int(bakilan.sum()), "gercek_2018": int(Y[ayar][-1][bakilan].sum()),
             "gercek_2025": int(Y[-1][bakilan].sum()), "yontemler": {}}
    for isim, (par, P) in ad.items():
        m = ilk_yil(P, BAS + 1)
        ikisi = bakilan & (gercek > BAS) & (m > 0)
        e = {**par, "brier_ayar": round(brier(P, ayar), 4), "brier_sinama": round(brier(P, sina), 4),
             "dolu_2018": int((P[ayar][-1] >= .5)[bakilan].sum()), "dolu_2025": int((P[-1] >= .5)[bakilan].sum()),
             "dogru_2025_yuzde": round(100 * float(((P[-1] >= .5) == Y[-1])[bakilan].mean()), 1),
             "yil_farki_ortanca": float(np.median(np.abs(m - gercek)[ikisi])) if ikisi.any() else None}
        if isim != "durgun":               # 2018'den sonra ilk kez görülen yerleri sıralayabiliyor mu?
            e["auc_yeni"] = round(float(roc_auc_score(Y[-1][yeni], P[sina].mean(axis=0)[yeni] if isim != "halka" else -d0[yeni])), 3)
        sonuc["yontemler"][isim] = e
    sonuc["hepsi_dolu_2025_yuzde"] = round(100 * float(Y[-1][bakilan].mean()), 1)

    out = h[["lat", "lon"]].assign(gercek=np.where(bas, BAS, gercek), model=np.where(bas, BAS, ilk_yil(ad["model"][1], BAS + 1)),
                                 bakilan=bakilan.astype(int))
    b, L = ad["model"][0]["b"], ad["model"][0]["L_km"]
    dolu = gercek > 0
    ileri = {}
    for a in ADIMLAR:
        P = yay(dolu, D, isi["puan_" + adim_adi(a)].values / 100 * isi["uygun_" + adim_adi(a)].values, b, L, ILERI_SON - SON)
        out["ileri_" + adim_adi(a)] = np.where(dolu, SON, ilk_yil(P, SON + 1))
        ileri[adim_adi(a)] = int((P[-1] >= .5).sum())
    sonuc["ileri_dolu_2035"] = {"bugun_dolu": int(dolu.sum()), **ileri}
    out.to_csv(DATA / "simulasyon_yayilim.csv", index=False, lineterminator="\n")
    (DATA / "simulasyon_yayilim.json").write_text(json.dumps(sonuc, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(json.dumps(sonuc, indent=1, ensure_ascii=False))
    print("yıl: gerçek / model / ilk kural / halka", *[(int(y), int(Y[i][bakilan].sum()), *(int((ad[k][1][i] >= .5)[bakilan].sum())
          for k in ("model", "ilk_kural", "halka"))) for i, y in enumerate(yillar)], sep="\n")


if __name__ == "__main__":
    main()
