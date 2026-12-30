"""Sıcaklık ölçütlerinin karşılaştırması (#15; H1, H-4).

Yöntem sonuçlardan önce yazıldı: docs/analiz-olcutler.md. Kısaca:
- Birim kıyı hücresi × yıl (2013–2025); bağımlı değişken "o yıla kadar ulaşmış mı" (1/0).
- Her sıcaklık ölçütü için ayrı, cezasız, tek değişkenli lojistik regresyon; AIC ile karşılaştırma,
  ΔAIC ≥ 2 kuralı. Eşik: olasılığın 0,5'i geçtiği değer.
- Oynaklık: hücre ve 2°'lik blok bootstrap'i (1.000 tekrar, tohum 0).
Çıktı: data/olcut_karsilastirma.json.

Hat sırası: 03_temizle → 05_degiskenler → 04_analiz → (yayilim) → olcutler. Bu program kendi dosyasını
yazar ve H-4 özetini sonuclar.json'a 04'ün attach_h4'ü ile ekler. 04 yeniden çalışınca özet, girdi izi
(kayıtlar, sıcaklık ölçütleri, kıyı kümeleri, sabitler) eşleşirse korunur, eşleşmezse "bayat" yazılır.

Çalıştırma: python scripts/olcutler.py  (önce 03_temizle.py, 05_degiskenler.py ve 04_analiz.py)
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
_spec = importlib.util.spec_from_file_location("analiz", ROOT / "scripts" / "04_analiz.py")
analiz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analiz)

OLCUTLER = ["kis_min", "yillik_ort", "agustos_ort", "ay_ustu_14c", "ay_ustu_15c", "ay_ustu_16c"]
AY_OLCUTLERI = ["ay_ustu_14c", "ay_ustu_15c", "ay_ustu_16c"]
YIL_ARALIGI = (2013, 2025)       # yayılımın Levant dışına taşması (Kıbrıs 2013) → son tam yıl
DUYARLILIK_YILI = (1991, 2025)   # türün bölgedeki ilk kaydından başlayarak
DELTA_AIC = 2.0
N_BOOT = 1000
SEED = 0
H1_BANT = (15.0, 15.5)           # H1'in izoterm kısmı, °C
H4_YARI_GENISLIK = 0.5           # H-4: eşik ±0,5 °C aralıkla
TANIMSIZ_SINIR = 0.05            # bootstrap'te tanımsız eşik oranı bunu aşarsa H-4 tutmadı
P_UC = 1e-8                      # uç olasılık işareti (ön kayıtta "ayrışma denetimi"): bir tahmin olasılığı
#   bundan uçsa model geçersiz sayılır. Gerçek ayrışmayı kanıtlamaz: sınıflar örtüşürken dik ama sonlu bir
#   eğim de en soğuk hücrelerde (ör. 6–9 °C Marmara) bu kadar küçük olasılık verir. Kural ön kayıttaki gibi.
MARMARA = dict(lat_min=40.2, lon_min=26.6, lon_max=30.0)
# Sonradan eklenen denetimler (yöntemde yoktu; ana kararı değiştirmez)
LEVANT = (33.9, 35.5)            # uzaklık karıştırıcısı için başlangıç noktası (Lübnan kıyısı)
DUNYA_YARICAPI_KM = 6371.0


# --- Model ---
def _sigmoid(eta):
    """Lojistik fonksiyon; ayrışan bootstrap tekrarlarında taşma uyarısı vermesin."""
    with np.errstate(over="ignore"):
        return 1 / (1 + np.exp(-eta))


def fit_logit(X, y, maxiter=50, tol=1e-10):
    """Cezasız lojistik regresyon, Newton–Raphson (adım yarılamalı).

    X: kesişim sütunu dahil tasarım matrisi. Döner: katsayılar, logL, yakınsadı mı, uç olasılık işareti (ayrışma şüphesi; bkz. P_UC).
    """
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    b = np.zeros(X.shape[1])

    def loglik(b):
        eta = X @ b
        return float(np.sum(y * eta - np.logaddexp(0, eta)))

    ll = loglik(b)
    yakinsadi = False
    for _ in range(maxiter):
        p = _sigmoid(X @ b)
        grad = X.T @ (y - p)
        H = X.T @ (X * (p * (1 - p))[:, None])
        try:
            step = np.linalg.solve(H, grad)
        except np.linalg.LinAlgError:
            break
        t = 1.0
        while True:
            b_new = b + t * step
            ll_new = loglik(b_new)
            if ll_new >= ll - 1e-12 or t < 1e-6:
                break
            t /= 2
        fark = ll_new - ll
        b, ll = b_new, ll_new
        if abs(fark) < tol:
            yakinsadi = True
            break
    p = _sigmoid(X @ b)
    uc_olasilik = bool(np.any(p < P_UC) or np.any(p > 1 - P_UC)) or not np.all(np.isfinite(b))
    return {"b": b, "ll": ll, "yakinsadi": yakinsadi, "uc_olasilik": uc_olasilik}


def aic(ll, k):
    return 2 * k - 2 * ll


def olcut_modeli(x, y, ek=()):
    """Tek ölçütün modeli: kesişim + merkezlenmiş ölçüt (+ isteğe bağlı ek değişkenler: yıl, uzaklık).

    Ek değişkenler sayısal kararlılık için standartlaştırılır (AIC'yi değiştirmez).
    Döner: AIC, ölçütün eğimi, eşik (olasılık 0,5; yalnız eksiz modelde), geçerlilik.
    """
    x = np.asarray(x, float)
    ort = x.mean()
    sutunlar = [np.ones_like(x), x - ort]
    for e in ek:
        e = np.asarray(e, float)
        sd = e.std()
        sutunlar.append((e - e.mean()) / (sd if sd > 0 else 1.0))
    f = fit_logit(np.column_stack(sutunlar), y)
    k = len(sutunlar)
    gecerli = f["yakinsadi"] and not f["uc_olasilik"]
    b0, b1 = f["b"][0], f["b"][1]
    out = {"aic": aic(f["ll"], k), "ll": f["ll"], "b1": float(b1), "gecerli": bool(gecerli),
           "yakinsadi": f["yakinsadi"], "uc_olasilik": f["uc_olasilik"]}
    if not len(ek):
        out["esik"] = esik(b0, b1, ort, x.min(), x.max())
    return out


def esik(b0, b1, ort, xmin, xmax):
    """Olasılığın 0,5'i geçtiği ölçüt değeri; eğim ≤ 0 ya da veri aralığı dışında ise None (tanımsız)."""
    if not np.isfinite(b1) or b1 <= 0:
        return None
    x = ort - b0 / b1
    return float(x) if xmin <= x <= xmax else None


def karar(aicler, gecerli=None):
    """ΔAIC ≥ 2 kuralı. aicler: {ölçüt: AIC}. Yalnız geçerli modeller yarışır.

    Döner: (en iyi ölçüt, ilk ikisi arasındaki fark, 'en_iyi' ya da 'ayirt_edilemedi', sıralama).
    """
    adaylar = {m: a for m, a in aicler.items() if gecerli is None or gecerli[m]}
    sira = sorted(adaylar, key=adaylar.get)
    if len(sira) < 2:
        return (sira[0] if sira else None), None, "gecersiz", sira
    delta = adaylar[sira[1]] - adaylar[sira[0]]
    return sira[0], float(delta), ("en_iyi" if delta >= DELTA_AIC else "ayirt_edilemedi"), sira


# --- Tablo ---
def ilk_yillar(rec):
    """Hücrenin ilk kayıt yılı (süzülmüş kayıtların en küçük yılı)."""
    return rec.groupby("cell").yil.min()


def hucre_yil_tablosu(degiskenler, sea, hucreler, ilk, yillar=YIL_ARALIGI):
    """Seçilen hücrelerin yıl aralığındaki satırları; 'ulasti' = ilk kayıt yılı ≤ yıl.

    Aynı satır kuralı: altı ölçütten biri boşsa satır bütün modellerden çıkar.
    """
    t = degiskenler[degiskenler.yil.between(*yillar)][["yil", "lat", "lon"] + OLCUTLER]
    t = t.merge(sea[["lat", "lon", "cell"]], on=["lat", "lon"])
    t = t[t.cell.isin(hucreler)]
    t = t.dropna(subset=OLCUTLER).reset_index(drop=True)
    ilk_yil = t.cell.map(ilk)
    t["ulasti"] = (ilk_yil <= t.yil).astype(int)
    t["blok"] = analiz.spatial_blocks(t)
    return t


def tum_modeller(t, ek=()):
    """Altı ölçüt modeli; ek: tablodaki ek değişken sütunlarının adları (ör. ("yil",))."""
    sonuc = {}
    for m in OLCUTLER:
        sonuc[m] = olcut_modeli(t[m].values, t.ulasti.values, [t[e].values for e in ek])
    n = {len(t[m]) for m in OLCUTLER}
    if len(n) != 1:  # aynı satır kuralı
        raise RuntimeError("ölçüt modelleri farklı sayıda satırla kuruldu")
    return sonuc


# --- Bootstrap ---
def bootstrap(t, grup, n_boot=N_BOOT, seed=SEED, ek=()):
    """Grupları (hücre ya da blok) yerine koyarak seçer; her tekrarda altı model yeniden kurulur."""
    rng = np.random.default_rng(seed)
    gruplar = t[grup].values
    benzersiz = np.unique(gruplar)
    indeks = {g: np.flatnonzero(gruplar == g) for g in benzersiz}
    kayit = []
    for _ in range(n_boot):
        secim = rng.choice(benzersiz, len(benzersiz), replace=True)
        idx = np.concatenate([indeks[g] for g in secim])
        tb = t.iloc[idx]
        if tb.ulasti.nunique() < 2:
            kayit.append(None)
            continue
        kayit.append(tum_modeller(tb, ek))
    return kayit


def bootstrap_ozeti(kayit, secilen):
    gecerli_tekrar = [r for r in kayit if r is not None and all(r[m]["gecerli"] for m in OLCUTLER)]
    n = len(kayit)
    en_iyi, delta_ge2, kis_yillik, kis_yillik_ge2 = {m: 0 for m in OLCUTLER}, 0, [], 0
    kis_egim_pozitif = 0
    for r in gecerli_tekrar:
        b, d, _, _ = karar({m: r[m]["aic"] for m in OLCUTLER})
        en_iyi[b] += 1
        delta_ge2 += d >= DELTA_AIC
        fark = r["yillik_ort"]["aic"] - r["kis_min"]["aic"]
        kis_yillik.append(fark)
        kis_yillik_ge2 += fark >= DELTA_AIC
        kis_egim_pozitif += r["kis_min"]["b1"] > 0
    ng = len(gecerli_tekrar)
    esikler = {}
    for m in OLCUTLER:
        e = [r[m].get("esik") for r in gecerli_tekrar]
        tanimli = np.array([v for v in e if v is not None])
        esikler[m] = {
            "tanimsiz_orani": round(1 - len(tanimli) / ng, 4) if ng else None,
            "aralik_95": ([round(float(np.quantile(tanimli, q)), 3) for q in (0.025, 0.975)]
                          if len(tanimli) else None),
            "medyan": round(float(np.median(tanimli)), 3) if len(tanimli) else None,
        }
    return {
        "tekrar": n,
        "gecersiz_tekrar_orani": round(1 - ng / n, 4),
        "en_iyi_olcut_orani": {m: round(c / ng, 4) for m, c in en_iyi.items()} if ng else None,
        "ilk_iki_delta_aic_ge2_orani": round(delta_ge2 / ng, 4) if ng else None,
        "kis_minus_yillik": {
            "aciklama": "AIC(yıllık ortalama) − AIC(kış minimumu); pozitif = kış daha iyi",
            "yuzdelik_2_5_50_97_5": [round(float(np.quantile(kis_yillik, q)), 2)
                                     for q in (0.025, 0.5, 0.975)] if ng else None,
            "ge2_orani": round(kis_yillik_ge2 / ng, 4) if ng else None,
        },
        "kis_min_egim_pozitif_orani": round(kis_egim_pozitif / ng, 4) if ng else None,
        "esik": esikler,
        "secilen_olcut": secilen,
    }


# --- Bir tanım için bütün analiz ---
def _yuvarla(d):
    return {"aic": round(d["aic"], 2), "b1": round(d["b1"], 4),
            "esik": None if d.get("esik") is None else round(d["esik"], 3),
            "gecerli": d["gecerli"], "yakinsadi": d["yakinsadi"], "uc_olasilik": d["uc_olasilik"]}


def nokta_analizi(t):
    mod = tum_modeller(t)
    aicler = {m: mod[m]["aic"] for m in OLCUTLER}
    gec = {m: mod[m]["gecerli"] for m in OLCUTLER}
    en_iyi, delta, etiket, sira = karar(aicler, gec)
    en_kucuk = min(aicler.values())
    h1_fark = aicler["yillik_ort"] - aicler["kis_min"]
    return mod, {
        "hucre": int(t.cell.nunique()),
        "satir": int(len(t)),
        "ulasti_satir": int(t.ulasti.sum()),
        "ulasan_hucre_son_yil": int(t[t.yil == t.yil.max()].ulasti.sum()),
        "yil_araligi": [int(t.yil.min()), int(t.yil.max())],
        "modeller": {m: {**_yuvarla(mod[m]), "delta_aic": round(aicler[m] - en_kucuk, 2)}
                     for m in OLCUTLER},
        "siralama": sira,
        "karar": etiket,
        "en_iyi": en_iyi if etiket == "en_iyi" else None,
        "ilk_iki_delta_aic": None if delta is None else round(delta, 2),
        "h1_kis_vs_yillik": {"delta_aic": round(h1_fark, 2),
                             "sonuc": "desteklendi" if h1_fark >= DELTA_AIC else "desteklenmedi"},
    }


def h4_ve_h1(nokta, blok):
    secilen = nokta["en_iyi"] or "kis_min"
    e = blok["esik"][secilen]
    if secilen in AY_OLCUTLERI:
        h4 = "tutmadı (ölçüt °C değil)"
    elif e["aralik_95"] is None or e["tanimsiz_orani"] > TANIMSIZ_SINIR:
        h4 = "tutmadı (eşik çoğu tekrarda tanımsız)"
    else:
        yari = (e["aralik_95"][1] - e["aralik_95"][0]) / 2
        h4 = "tuttu" if yari <= H4_YARI_GENISLIK else "tutmadı"
    k = blok["esik"]["kis_min"]["aralik_95"]
    if k is None:
        h1 = "değerlendirilemedi (eşik tanımsız)"
    elif H1_BANT[0] <= k[0] and k[1] <= H1_BANT[1]:
        h1 = "uyumlu"
    elif k[1] < H1_BANT[0] or k[0] > H1_BANT[1]:
        h1 = "tutmadı"
    else:
        h1 = "dışlanamadı"
    yari = None if e["aralik_95"] is None else round((e["aralik_95"][1] - e["aralik_95"][0]) / 2, 3)
    return {
        "secilen_olcut": secilen,
        "secim_nedeni": "ΔAIC ≥ 2 ile en iyi" if nokta["en_iyi"] else "ayırt edilemedi → kış minimumu",
        "esik": nokta["modeller"][secilen]["esik"],
        "blok_aralik_95": e["aralik_95"],
        "blok_yari_genislik": yari,
        "blok_tanimsiz_orani": e["tanimsiz_orani"],
        "h4_esik_hedefi": h4,
        "h1_izoterm_15_15_5": h1,
        "kis_min_esik": nokta["modeller"]["kis_min"]["esik"],
        "kis_min_blok_aralik_95": k,
    }


def tanim_analizi(t, n_boot=N_BOOT, seed=SEED):
    _, nokta = nokta_analizi(t)
    secilen = nokta["en_iyi"] or "kis_min"
    blok = bootstrap_ozeti(bootstrap(t, "blok", n_boot, seed), secilen)
    hucre = bootstrap_ozeti(bootstrap(t, "cell", n_boot, seed), secilen)
    out = dict(nokta)
    out["bootstrap_blok_2_derece"] = blok
    out["bootstrap_hucre"] = hucre
    out["hedefler"] = h4_ve_h1(nokta, blok)
    out["hedefler"]["hucre_aralik_95"] = hucre["esik"][secilen]["aralik_95"]
    return out


# --- Sonradan eklenen denetimler (yöntemde yoktu; ana karar, eşik ve H-4/H1 sonucu değişmez) ---
def levant_uzakligi(lat, lon, nokta=LEVANT):
    """Levant noktasına kuş uçuşu (büyük daire) uzaklık, km. Deniz yolu değil."""
    la1, lo1 = np.radians(nokta[0]), np.radians(nokta[1])
    la2, lo2 = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2
    return 2 * DUNYA_YARICAPI_KM * np.arcsin(np.sqrt(h))


def bant_durumu(aralik, bant=H1_BANT):
    """Bir aralığın 15–15,5 °C bandına göre durumu (H1 kararı değildir, yalnız betimleme)."""
    if aralik is None:
        return "tanımsız"
    lo, hi = aralik
    if hi < bant[0]:
        return "bandın altında"
    if lo > bant[1]:
        return "bandın üstünde"
    return "bandı içeriyor" if lo <= bant[0] and hi >= bant[1] else "bantla örtüşüyor"


def yil_yil_esik(t, olcut="kis_min", n_boot=N_BOOT, seed=SEED):
    """Her yıl ayrı kurulan tek ölçüt modelinin eşiği ve 2°'lik blok bootstrap aralığı."""
    out = {}
    for y, g in t.groupby("yil"):
        g = g.reset_index(drop=True)
        satir = {"satir": int(len(g)), "ulasti": int(g.ulasti.sum())}
        if g.ulasti.nunique() < 2:
            out[int(y)] = {**satir, "esik": None, "not": "tek sınıf"}
            continue
        m = olcut_modeli(g[olcut].values, g.ulasti.values)
        x1, x0 = g[olcut].values[g.ulasti.values == 1], g[olcut].values[g.ulasti.values == 0]
        # gerçek ayrışma denetimi: ulaşılmamış hücrelerden en soğuk ulaşılmış hücreden sıcak olanlar
        satir["ortusen_ulasilmamis"] = int((x0 >= x1.min()).sum())
        satir["uc_olasilik"] = m["uc_olasilik"]
        rng = np.random.default_rng(seed)
        bloklar = g.blok.values
        benzersiz = np.unique(bloklar)
        indeks = {b: np.flatnonzero(bloklar == b) for b in benzersiz}
        es, gecersiz = [], 0
        for _ in range(n_boot):
            idx = np.concatenate([indeks[b] for b in rng.choice(benzersiz, len(benzersiz))])
            yb, xb = g.ulasti.values[idx], g[olcut].values[idx]
            if len(np.unique(yb)) < 2:
                gecersiz += 1
                continue
            mb = olcut_modeli(xb, yb)
            if not mb["gecerli"]:
                gecersiz += 1
                continue
            es.append(mb["esik"])
        tanimli = np.array([e for e in es if e is not None])
        aralik = ([round(float(np.quantile(tanimli, q)), 3) for q in (0.025, 0.975)]
                  if len(tanimli) else None)
        out[int(y)] = {**satir, "esik": None if m["esik"] is None else round(m["esik"], 3),
                       "gecerli": m["gecerli"], "blok_aralik_95": aralik,
                       "tanimsiz_orani": round(1 - len(tanimli) / max(len(es), 1), 4),
                       "gecersiz_tekrar_orani": round(gecersiz / n_boot, 4),
                       "bant_15_15_5": bant_durumu(aralik)}
    return out


def _aic_ozeti(mod):
    aicler = {m: mod[m]["aic"] for m in OLCUTLER}
    en_iyi, delta, etiket, sira = karar(aicler, {m: mod[m]["gecerli"] for m in OLCUTLER})
    en_kucuk = min(aicler.values())
    return {"delta_aic": {m: round(aicler[m] - en_kucuk, 2) for m in OLCUTLER},
            "kis_min_egim": round(mod["kis_min"]["b1"], 4),
            "gecerli": all(mod[m]["gecerli"] for m in OLCUTLER),
            "siralama": sira, "karar": etiket, "en_iyi": en_iyi if etiket == "en_iyi" else None,
            "ilk_iki_delta_aic": None if delta is None else round(delta, 2),
            "kis_minus_yillik": round(aicler["yillik_ort"] - aicler["kis_min"], 2)}


def uzaklik_denetimi(t, n_boot=N_BOOT, seed=SEED):
    """Levant'a uzaklık karıştırıcısı: ölçüt + uzaklık, ölçüt + uzaklık + yıl (blok bootstrap'li);
    yalnız 2025 kesiti, uzaklıksız ve uzaklıklı (bootstrap'siz)."""
    t = t.copy()
    t["uzaklik_km"] = levant_uzakligi(t.lat, t.lon)
    out = {"nokta": {"lat": LEVANT[0], "lon": LEVANT[1]},
           "aciklama": "kuş uçuşu (büyük daire) uzaklık; deniz yolu değil"}
    for ad, ek in (("uzaklik", ("uzaklik_km",)), ("uzaklik_yil", ("uzaklik_km", "yil"))):
        r = _aic_ozeti(tum_modeller(t, ek))
        oz = bootstrap_ozeti(bootstrap(t, "blok", n_boot, seed, ek), "kis_min")
        r["bootstrap_blok"] = {k: oz[k] for k in ("tekrar", "gecersiz_tekrar_orani", "en_iyi_olcut_orani",
                                                  "ilk_iki_delta_aic_ge2_orani", "kis_minus_yillik",
                                                  "kis_min_egim_pozitif_orani")}
        out[ad] = r
    son = t[t.yil == t.yil.max()]
    out["kesit_2025"] = {"satir": int(len(son)), "ulasti": int(son.ulasti.sum()),
                         "uzakliksiz": _aic_ozeti(tum_modeller(son)),
                         "uzaklik": _aic_ozeti(tum_modeller(son, ("uzaklik_km",)))}
    return out


def marmarasiz(sea, hucreler):
    s = sea[sea.cell.isin(hucreler)]
    m = (s.lat >= MARMARA["lat_min"]) & s.lon.between(MARMARA["lon_min"], MARMARA["lon_max"])
    return set(s.cell[~m])


def kiyi_kumeleri(sea, mask):
    """Dört kıyı tanımının hücre kümeleri: ana karar yalnız 'ana'dan; diğerleri yan yana."""
    ana = analiz.coastal_cells(sea, mask)
    return {
        "ana": ana,
        "yalniz_25km": analiz.coastal_cells(sea, mask, sig_min=None),
        "ilk_tanim_yuzde5": analiz.coastal_cells(sea, mask, sig_min=analiz.ILK_SIG_PAY_MIN,
                                                 sig_col=analiz.ILK_SIG_SUTUN),
        "marmarasiz": marmarasiz(sea, ana),
    }


def girdi_izi(rec, degiskenler, sea, kiyi, n_boot=N_BOOT):
    """H-4 hesabının girdisinin izi. Kapsar: analize giren kayıtların hücre × yıl × tarih hassasiyeti
    tablosu, hücre koordinatları, 1991–2025 sıcaklık ölçütleri, dört kıyı kümesi ve yöntemin sabitleri.
    Satır sonu sabit ("\n"): iz Windows'ta ve Linux'ta (CI) aynı çıkar."""
    r = (rec[["cell", "yil", "tarih_hassasiyeti"]].astype({"tarih_hassasiyeti": str}).drop_duplicates()
         .sort_values(["cell", "yil", "tarih_hassasiyeti"]))
    d = (degiskenler[degiskenler.yil.between(*DUYARLILIK_YILI)][["yil", "lat", "lon"] + OLCUTLER]
         .round(6).sort_values(["yil", "lat", "lon"]))
    parcalar = [r.to_csv(index=False, lineterminator="\n"),
                sea[["cell", "lat", "lon"]].sort_values("cell").to_csv(index=False, lineterminator="\n"),
                d.to_csv(index=False, lineterminator="\n", na_rep="NA")]
    parcalar += [f"{ad}:" + ",".join(map(str, sorted(int(c) for c in kiyi[ad]))) for ad in sorted(kiyi)]
    parcalar.append(f"|OLCUTLER={OLCUTLER}|YIL={YIL_ARALIGI}|DUYARLILIK={DUYARLILIK_YILI}|N_BOOT={n_boot}"
                    f"|SEED={SEED}|DELTA={DELTA_AIC}|MARMARA={sorted(MARMARA.items())}|LEVANT={LEVANT}")
    return hashlib.sha256("\n".join(parcalar).encode("utf-8")).hexdigest()[:16]


def write_into_results(rec, degiskenler, sea, kiyi, data_dir=DATA):
    """sonuclar.json'a H-4 özetini 04'ün attach_h4'ü ile ekler (tek yol; 04 yeniden çalışınca da aynısı)."""
    path = data_dir / "sonuclar.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} yok. Önce şunu çalıştırın: python scripts/04_analiz.py")
    res = json.loads(path.read_text(encoding="utf-8"))
    if not analiz.attach_h4(res, rec, degiskenler, sea, kiyi, data_dir):
        raise RuntimeError(f"girdi izi eşleşmedi; {analiz.H4_FILE} yazılamamış olabilir")
    path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")


def main(n_boot=N_BOOT):
    rec_all, degiskenler, mask = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    rec = analiz.filter_records(analiz.assign_cells(rec_all, sea))
    ilk = ilk_yillar(rec)

    tanimlar = kiyi_kumeleri(sea, mask)
    ana = tanimlar["ana"]
    res = {"yontem": "docs/analiz-olcutler.md", "olcutler": OLCUTLER, "yil_araligi": list(YIL_ARALIGI),
           "bootstrap_tekrar": n_boot, "tohum": SEED, "tanimlar": {}}
    for ad, hucreler in tanimlar.items():
        print(f"{ad}: {len(hucreler)} hücre", flush=True)
        t = hucre_yil_tablosu(degiskenler, sea, hucreler, ilk)
        r = tanim_analizi(t, n_boot)
        r["kiyi_hucre_sayisi"] = len(hucreler)
        res["tanimlar"][ad] = r

    # Duyarlılıklar (yalnız ana tanım, bootstrap'siz)
    t91 = hucre_yil_tablosu(degiskenler, sea, ana, ilk, DUYARLILIK_YILI)
    res["duyarlilik_1991_2025"] = nokta_analizi(t91)[1]
    hassas = rec[rec.tarih_hassasiyeti.isin(["gun", "ay"])]
    t_h = hucre_yil_tablosu(degiskenler, sea, ana, ilk_yillar(hassas))
    res["duyarlilik_gun_ay_hassasiyeti"] = nokta_analizi(t_h)[1]
    t = hucre_yil_tablosu(degiskenler, sea, ana, ilk)
    yilli = tum_modeller(t, ek=("yil",))
    aic_y = {m: yilli[m]["aic"] for m in OLCUTLER}
    b, d, et, sira = karar(aic_y, {m: yilli[m]["gecerli"] for m in OLCUTLER})
    res["duyarlilik_yil_eklenmis"] = {
        "aciklama": "her ölçüt + doğrusal yıl (k = 3); eşik verilmez",
        "modeller": {m: {"aic": round(aic_y[m], 2), "b1": round(yilli[m]["b1"], 4),
                         "gecerli": yilli[m]["gecerli"]} for m in OLCUTLER},
        "siralama": sira, "karar": et, "en_iyi": b if et == "en_iyi" else None,
        "ilk_iki_delta_aic": None if d is None else round(d, 2),
        "h1_kis_vs_yillik_delta_aic": round(aic_y["yillik_ort"] - aic_y["kis_min"], 2),
    }
    res["sonradan_eklenen_denetimler"] = {
        "not": "Yöntemde yoktu, sonradan eklendi; ana karar, eşik ve H-4/H1 sonuçları değişmez.",
        "yil_yil_kis_min_esigi": yil_yil_esik(t, n_boot=n_boot),
        "levant_uzakligi": uzaklik_denetimi(t, n_boot=n_boot),
    }
    ana_en_iyi = {ad: (r["en_iyi"] or "ayirt_edilemedi") for ad, r in res["tanimlar"].items()}
    res["tanima_duyarli"] = len(set(ana_en_iyi.values())) > 1
    res["tanimlara_gore_karar"] = ana_en_iyi
    res["girdi_izi"] = girdi_izi(rec, degiskenler, sea, tanimlar, n_boot)
    (DATA / analiz.H4_FILE).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    write_into_results(rec, degiskenler, sea, tanimlar)
    return res


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(), indent=2, ensure_ascii=False))
