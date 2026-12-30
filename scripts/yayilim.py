"""Kuzey yayılım hızının bootstrap güven aralıkları (#13) ve cephenin parçalı regresyonu (#14).

Cephe ve hız scripts/04_analiz.py'deki fonksiyonlarla hesaplanır (spread_front, speed_window,
front_speed); burada yalnız çağrılır. Yöntem ve kararlar: docs/analiz-yayilim.md §1.

Girdiler: 04_analiz.py ile aynı (data/temiz_kayitlar.csv, data/sicaklik_degiskenleri.csv, ...)
Çıktı:    data/yayilim_belirsizlik.json; özeti data/sonuclar.json'a eklenir (h3_hiz_araliklari, kirilma_yili)
Hat sırası: 03_temizle → 05_degiskenler → 04_analiz → yayilim (04 önce çalışmalı: sonuclar.json'u o yazar).
"""
import importlib.util
import json
from concurrent.futures import ProcessPoolExecutor
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import f as f_dist, t as student_t
from scipy.special import gammaln

from ayarlar import DATA

_spec = importlib.util.spec_from_file_location("analiz", Path(__file__).with_name("04_analiz.py"))
analiz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analiz)

KM = analiz.KM_PER_DEG_LAT
N_BOOT = 1000
N_PERM = 10000
SEED = 0
NAMES = ("kuzey_oncu", "kuzey_yerlesik")
# ORMEF aynı derlemenin iki sürümü: GBIF'teki eski ve OBIS'teki yeni kimlik (K-3, #82)
ORMEF_IDS = ("8ce8e762-1ebd-4b8c-9b4b-3810e6b19b68", "e054ac7c-f865-4969-a38d-81f732b58565")
BIAS_SHARE = 0.10   # ortanca − nokta farkı yarı genişliğin bu payını geçerse "yanlı" (K-5)
DROP_SHARE = 0.05   # düşen tekrar oranı bunu geçerse uyarı (K-4)
MIN_SIDE = 3        # parçalı regresyonda kırılmanın iki yanında en az bu kadar yıl
DAVIES_K = 10       # Davies testinde aday kırılma sayısı
NORTH_BAND = 1.0    # çaba tablosunda kuzey şerit: son öncü enleminin 1° güneyinden kuzeyi
SEED_CHECK = (1, 2, 3, 4)  # veri seti aralığının tohuma duyarlılığı için (ana sonuç tohum 0)
CABA_K = (20, 40, 80, 150)  # çaba eşitleme: yıl başına en çok K kayıt (#43; docs/analiz-yayilim.md §1.5)
CABA_TEKRAR = 200
# Bootstrap'ler ayrı süreçlerde aynı anda: 3 yardımcı süreç + ana süreç (kırılma, güç) = en fazla 4.
# Her iş kendi tohumuyla kendi üreticisini kurar; sonuç tek süreçli çalıştırmayla aynıdır.
WORKERS = 3


# --- Hız (04'ün fonksiyonlarıyla) ---
def speeds(front, last_full, windows=None):
    """Bir cephe tablosundan öncü ve yerleşik hızı (km/yıl). windows verilirse pencere sabit,
    verilmezse kural (speed_window) uygulanır. Hesaplanamazsa nan."""
    out = {}
    for name in NAMES:
        col, count_col = analiz.MEASURES[name]
        out[name] = np.nan
        if front.empty:
            continue
        try:
            win = windows[name] if windows else analiz.speed_window(front, count_col, last_full)
        except ValueError:
            continue
        if len(front[front.yil.between(*win)].dropna(subset=[col])) < 3:
            continue
        out[name] = float(analiz.front_speed(front, col, win).slope * KM)
    return out


def observed(rec, sea):
    front = analiz.spread_front(rec, sea)
    last_full = analiz.last_full_year(rec)
    windows = {n: analiz.speed_window(front, analiz.MEASURES[n][1], last_full) for n in NAMES}
    return front, last_full, windows, speeds(front, last_full, windows)


# --- (a) Hücre düzeyinde bootstrap ---
def cell_resample(rec, sea, idx, unique=False):
    """Çekilen hücre sıralarından (idx, kayıtlı hücreler listesine göre) yeni kayıt/hücre tablosu.
    unique=False: her kopya ayrı hücre (K-1); unique=True: kopyalar tek sayılır."""
    cy = rec[["cell", "yil"]].drop_duplicates()
    cells = np.sort(cy.cell.unique())
    picked = cells[np.unique(idx) if unique else idx]
    new = pd.DataFrame({"cell": picked, "yeni": np.arange(len(picked))})
    r = cy.merge(new, on="cell")[["yeni", "yil"]].rename(columns={"yeni": "cell"})
    s = new.merge(sea, on="cell")[["yeni", "lat", "lon"]].rename(columns={"yeni": "cell"})
    return r, s


def boot_cells(rec, sea, last_full, windows, n_boot=N_BOOT, seed=SEED, unique=False):
    rng = np.random.default_rng(seed)
    n_cells = rec.cell.nunique()
    rule, fixed = {n: [] for n in NAMES}, {n: [] for n in NAMES}
    for _ in range(n_boot):
        r, s = cell_resample(rec, sea, rng.integers(0, n_cells, n_cells), unique)
        front = analiz.spread_front(r, s)
        for d, sp in ((rule, speeds(front, last_full)), (fixed, speeds(front, last_full, windows))):
            for n in NAMES:
                d[n].append(sp[n])
    return {n: np.array(v) for n, v in rule.items()}, {n: np.array(v) for n, v in fixed.items()}


# --- (b) Veri seti düzeyinde bootstrap ---
def dataset_units(rec, merge_ormef=True):
    """Yeniden örnekleme birimi: veri seti kimliği; ORMEF'in iki kimliği tek birim (K-3)."""
    unit = rec.veri_seti.astype(str)
    if merge_ormef:
        unit = unit.where(~unit.isin(ORMEF_IDS), "ORMEF")
    return unit


def boot_datasets(rec, sea, last_full, n_boot=N_BOOT, seed=SEED, merge_ormef=True):
    """Dönüş: hızlar (ölçüm -> dizi) ve her tekrarda ORMEF'in (en az bir kimliği) çekilip çekilmediği."""
    rng = np.random.default_rng(seed)
    unit = dataset_units(rec, merge_ormef)
    names = np.sort(unit.unique())
    ormef_units = {u for u in names if u == "ORMEF" or u in ORMEF_IDS}
    out, has_ormef = {n: [] for n in NAMES}, []
    for _ in range(n_boot):
        drawn = set(names[rng.integers(0, len(names), len(names))])
        # Bir setin iki kez çekilmesi cepheyi değiştirmez (cephe yalnız dolu hücre × yıla bakar)
        sp = speeds(analiz.spread_front(rec[unit.isin(drawn)], sea), last_full)
        for n in NAMES:
            out[n].append(sp[n])
        has_ormef.append(bool(drawn & ormef_units))
    return {n: np.array(v) for n, v in out.items()}, np.array(has_ormef)


# --- (c) Çaba eşitleme duyarlılığı (#43, ön kayıt docs/analiz-yayilim.md §1.5) ---
def yil_basina_en_cok(rec, k, rng):
    """Her yıldan en çok k kayıt, yerine koymadan rastgele; k'den az kaydı olan yıl olduğu gibi kalır."""
    secilen = []
    for _, idx in rec.groupby("yil").indices.items():
        secilen.append(idx if len(idx) <= k else rng.choice(idx, k, replace=False))
    return rec.iloc[np.sort(np.concatenate(secilen))]


def caba_esitleme(rec, sea, last_full, ks=CABA_K, n_tekrar=CABA_TEKRAR, seed=SEED):
    """Her K için n_tekrar kez yıl başına en çok K kayıt; pencere kuralı her tekrarda yeniden. Dönüş: K -> {ölçüm: dizi}."""
    out = {}
    for k in ks:
        rng = np.random.default_rng(seed + k)
        d = {n: [] for n in NAMES}
        for _ in range(n_tekrar):
            sp = speeds(analiz.spread_front(yil_basina_en_cok(rec, k, rng), sea), last_full)
            for n in NAMES:
                d[n].append(sp[n])
        out[k] = {n: np.array(v) for n, v in d.items()}
    return out


def leave_one_out(rec, sea, last_full, min_records=10):
    """En az min_records kayıtlı her birim tek tek çıkarılınca hız (kural yeniden uygulanır)."""
    unit = dataset_units(rec)
    out = {}
    for u, n_rec in unit.value_counts().items():
        if n_rec < min_records:
            continue
        sp = speeds(analiz.spread_front(rec[unit != u], sea), last_full)
        out[u] = {"kayit": int(n_rec), **{n: _r(sp[n]) for n in NAMES}}
    # En büyük iki birim birlikte dışarıda (veri seti bootstrap'inin alt kuyruğunu açıklar)
    top2 = list(unit.value_counts().index[:2])
    sp = speeds(analiz.spread_front(rec[~unit.isin(top2)], sea), last_full)
    out[" + ".join(top2)] = {"kayit": int(unit.isin(top2).sum()), **{n: _r(sp[n]) for n in NAMES}}
    return out


# --- Özet ---
def _r(v, d=1):
    return None if v is None or not np.isfinite(v) else round(float(v), d)


def summarize(draws, point):
    """Yüzdelik aralık, ortanca, ortalama, düşen tekrar; ortanca−nokta farkı ve yanlılık işareti (K-5)."""
    ok = draws[np.isfinite(draws)]
    res = {"tekrar": int(len(draws)), "dusen": int(len(draws) - len(ok))}
    res["dusen_orani"] = round(res["dusen"] / len(draws), 3)
    if len(ok) == 0:
        return res
    lo, hi = np.percentile(ok, [2.5, 97.5])
    med = float(np.median(ok))
    half = (hi - lo) / 2
    res.update({"nokta": _r(point), "aralik95": [_r(lo), _r(hi)], "ortanca": _r(med),
                "ortalama": _r(float(ok.mean())), "ortanca_eksi_nokta": _r(med - point),
                "yanli": bool(half > 0 and abs(med - point) > BIAS_SHARE * half)})
    return res


# --- #14: parçalı regresyon ---
def hinge_fit(x, y, tau):
    """y = a + b·x + d·(x−τ)₊ ; dönüş: (RSS, katsayılar, d'nin t istatistiği)."""
    xc = x - x.mean()
    X = np.c_[np.ones_like(x), xc, np.maximum(x - tau, 0.0)]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    rss = float(e @ e)
    dof = len(x) - 3
    cov = np.linalg.pinv(X.T @ X) * rss / dof
    se = np.sqrt(cov[2, 2])
    return rss, beta, float(beta[2] / se) if se > 0 else 0.0


def davies_grid(x, k=DAVIES_K):
    return np.linspace(x.min(), x.max(), k + 2)[1:-1]


def hinge_t_batch(x, Y, grid):
    """Her satır (seri) ve her aday τ için (x−τ)₊ katsayısının t istatistiği; hinge_fit ile aynı sayı,
    ama QR ile vektörleştirilmiş: doğrusal kısım çıkarılır, kalan hinge yönüne izdüşüm alınır."""
    x = np.asarray(x, float)
    Y = np.atleast_2d(np.asarray(Y, float))
    Q, _ = np.linalg.qr(np.c_[np.ones_like(x), x - x.mean()])
    H = np.maximum(x[None, :] - np.asarray(grid, float)[:, None], 0.0)   # aday × yıl
    H = H - (H @ Q) @ Q.T
    H = H / np.linalg.norm(H, axis=1, keepdims=True)
    E = Y - (Y @ Q) @ Q.T                       # düz doğru artıkları
    c = E @ H.T                                 # hinge katsayısı (ölçekli)
    rss = (E ** 2).sum(1)[:, None] - c ** 2     # hinge eklenince kalan kareler toplamı
    return c / np.sqrt(np.maximum(rss, 1e-300) / (len(x) - 3))


def sup_t(x, y, grid):
    return hinge_t_batch(x, y, grid)[0]


def sup_abs_t(x, Y, grid):
    return np.abs(hinge_t_batch(x, Y, grid)).max(1)


def davies_p(t, dof):
    """Davies üst sınırı, t istatistikleriyle (Davies 2002, doğrusal model; s = 2, p = 1), iki yönlü:
    p = 2·P(T_q > M) + (1 + M²/q)^(−(q−1)/2) · Γ((q+1)/2) / (√π·Γ(q/2)) · V,  1'de kesilir;
    q = n − 3, M = en büyük |t|, V = Σ |arctan(|t_i|/√q) − arctan(|t_(i−1)|/√q)|.
    Ön baskı s. 4, denklem (12)'nin p = 1 hâli (F = t², pr(F_1,q > M²) = 2·P(T_q > M)); #41 E5.
    q büyüdükçe normal biçime (Davies 1987) iner. Normal biçim bu kısa serilerde yanlış alarmı şişirir."""
    t = np.asarray(t, float)
    m = float(np.max(np.abs(t)))
    v = float(np.sum(np.abs(np.diff(np.arctan(np.abs(t) / np.sqrt(dof))))))
    sabit = np.exp(gammaln((dof + 1) / 2) - gammaln(dof / 2)) / np.sqrt(np.pi)
    tail = (1 + m * m / dof) ** (-(dof - 1) / 2) * sabit * v
    return min(1.0, 2 * float(student_t.sf(m, dof)) + tail), m


def segmented(x, y, step=0.01, min_side=MIN_SIDE):
    """Tek kırılmalı sürekli parçalı doğru: τ, RSS'i en küçük yapan değer (iki yanda ≥ min_side yıl).
    Profil aralığı: RSS(τ) ≤ RSS_min·(1 + F₀.₉₅(1, n−4)/(n−4)) (bağımsız hata varsayar)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    n = len(x)
    taus = np.round(np.arange(x[min_side - 1], x[-min_side] + step / 2, step), 6)
    rss = np.array([hinge_fit(x, y, t)[0] for t in taus])
    i = int(np.argmin(rss))
    tau = float(taus[i])
    _, beta, _ = hinge_fit(x, y, tau)
    lim = rss[i] * (1 + f_dist.ppf(0.95, 1, n - 4) / (n - 4))
    inside = taus[rss <= lim]
    return {"kirilma": tau, "aralik95": [float(inside.min()), float(inside.max())],
            "aralik_sinira_dayandi": bool(inside.min() <= taus[0] or inside.max() >= taus[-1]),
            "arama_araligi": [float(taus[0]), float(taus[-1])],
            "once_km_yil": float(beta[1] * KM), "sonra_km_yil": float((beta[1] + beta[2]) * KM)}


def residual_dependence(x, y):
    """Düz doğru artıklarının 1 yıllık özilişkisi ve Durbin–Watson değeri."""
    b = np.polyfit(x, y, 1)
    e = y - np.polyval(b, x)
    e = e - e.mean()
    return float(e[1:] @ e[:-1] / (e @ e)), float(np.sum(np.diff(e) ** 2) / (e @ e))


TIE = 1e-9  # eşit istatistikler kayan nokta farkıyla kaçmasın


def p_iid_sim(x, y, grid, m_obs, n_sim=N_PERM, seed=SEED):
    """Bağımsız normal hatalı yokluk modelinden benzetim p'si (Davies formülünün bu n'de denetimi)."""
    rng = np.random.default_rng(seed)
    b = np.polyfit(x, y, 1)
    fit = np.polyval(b, x)
    sd = np.sqrt(np.sum((y - fit) ** 2) / (len(x) - 2))
    hits = int((sup_abs_t(x, fit + rng.normal(0, sd, (n_sim, len(x))), grid) >= m_obs - TIE).sum())
    return (hits + 1) / (n_sim + 1)


def p_permutation(x, y, grid, m_obs, n_perm=N_PERM, seed=SEED, rng=None):
    """Bağımlılığı koruyan p: yıllık artışlar karıştırılır, birikimli seri yeniden kurulur."""
    rng = np.random.default_rng(seed) if rng is None else rng
    dy = np.diff(y)
    perm = rng.permuted(np.tile(dy, (n_perm, 1)), axis=1)
    ys = y[0] + np.c_[np.zeros(n_perm), np.cumsum(perm, axis=1)]
    hits = int((sup_abs_t(x, ys, grid) >= m_obs - TIE).sum())
    return (hits + 1) / (n_perm + 1)


def permutation_power(x, y, n_flat=4, n_sim=1000, n_perm=999, seed=SEED, alpha=0.05):
    """Permütasyon testinin gücü (sonradan eklendi; docs/analiz-yayilim.md §2.2).
    Üç yapay senaryo, her biri n_sim seri; sonuç = p < alpha oranı:
    - durus_gercek_artislarla: ilk yılların gerçek artışlarından yerine koyarak çekilir, son n_flat yıl 0
    - durus_duzgun_artislarla: ilk yıllar ortalama artış × (1 + 0,3·N(0,1)), son n_flat yıl 0
    - kirilma_yok: bütün gerçek artışlardan yerine koyarak çekilir (yanlış alarm oranı)"""
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x, float), np.asarray(y, float)
    grid = davies_grid(x)
    d = np.diff(y)
    pre = d[:len(d) - n_flat]
    scen = {"durus_gercek_artislarla": lambda: np.r_[rng.choice(pre, len(pre)), np.zeros(n_flat)],
            "durus_duzgun_artislarla": lambda: np.r_[pre.mean() * (1 + 0.3 * rng.normal(size=len(pre))),
                                                     np.zeros(n_flat)],
            "kirilma_yok": lambda: rng.choice(d, len(d))}
    out = {"n_benzetim": n_sim, "n_permutasyon": n_perm, "duz_son_yil": n_flat}
    for name, make in scen.items():
        hits = 0
        for _ in range(n_sim):
            ys = y[0] + np.r_[0.0, np.cumsum(make())]
            m = float(sup_abs_t(x, ys, grid)[0])
            hits += p_permutation(x, ys, grid, m, n_perm, rng=rng) < alpha
        out[name] = round(hits / n_sim, 3)
    return out


def break_analysis(x, y, n_sim=N_PERM, seed=SEED):
    x, y = np.asarray(x, float), np.asarray(y, float)
    seg = segmented(x, y)
    grid = davies_grid(x)
    p_dav, m = davies_p(sup_t(x, y, grid), len(x) - 3)
    r1, dw = residual_dependence(x, y)
    return {**{k: (round(v, 2) if isinstance(v, float) else
                   [round(a, 2) for a in v] if isinstance(v, list) else v) for k, v in seg.items()},
            "davies_p": round(p_dav, 4), "en_buyuk_t": round(m, 2),
            "p_bagimsiz_benzetim": round(p_iid_sim(x, y, grid, m, n_sim, seed), 4),
            "p_permutasyon": round(p_permutation(x, y, grid, m, n_sim, seed), 4),
            "artik_ozilisk_1": round(r1, 2), "durbin_watson": round(dw, 2), "n_yil": int(len(x))}


def effort_table(rec, sea, front, last_full):
    """Yıllık gözlem çabası: kayıt, ORMEF payı, yeni hücre, kuzey şeritteki kayıt ve hücre."""
    # hücre enlemi kullanılır (kaydın kendi lat/lon'u atılır)
    r = rec.drop(columns=["lat", "lon"], errors="ignore").merge(sea[["cell", "lat"]], on="cell")
    band = float(front.loc[front.yil == last_full, "kuzey_oncu"].iloc[0]) - NORTH_BAND
    first = r.groupby("cell").yil.min()
    north = r[r.lat >= band]
    rows = []
    for y in range(2013, int(r.yil.max()) + 1):
        ry, ny = r[r.yil == y], north[north.yil == y]
        rows.append({"yil": y, "kayit": int(len(ry)),
                     "ormef_kayit": int(ry.veri_seti.isin(ORMEF_IDS).sum()),
                     "yeni_hucre": int((first == y).sum()),
                     "kuzey_kayit": int(len(ny)), "kuzey_hucre": int(ny.cell.nunique()),
                     "kuzey_yeni_hucre": int(first[first.index.isin(north.cell)].eq(y).sum())})
    return {"kuzey_serit_alt_enlem": round(band, 3), "yillar": rows}


def write_into_results(rec, sea, data_dir=DATA):
    """sonuclar.json'a H-3 özetini 04'ün attach_h3'ü ile ekler (tek yol; 04 yeniden çalışınca da aynısı)."""
    path = data_dir / "sonuclar.json"
    if not path.exists():
        raise FileNotFoundError(f"{path} yok. Önce şunu çalıştırın: python scripts/04_analiz.py")
    res = json.loads(path.read_text(encoding="utf-8"))
    if not analiz.attach_h3(res, rec, sea, data_dir):
        raise RuntimeError("girdi izi eşleşmedi; yayilim_belirsizlik.json yazılamamış olabilir")
    path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    rec_all, degiskenler, _ = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    rec = analiz.filter_records(analiz.assign_cells(rec_all, sea))
    front, last_full, windows, point = observed(rec, sea)
    res = {"tekrar": N_BOOT, "tohum": SEED, "son_tam_yil": last_full,
           "pencere": {n: f"{w[0]}–{w[1]}" for n, w in windows.items()},
           "nokta_km_yil": {n: _r(point[n]) for n in NAMES}}

    jobs = {"hucre": (boot_cells, dict(windows=windows)),
            "hucre_tek": (boot_cells, dict(windows=windows, unique=True)),
            "veri_seti": (boot_datasets, {}),
            "veri_seti_ayri": (boot_datasets, dict(merge_ormef=False)),
            **{f"tohum_{sd}": (boot_datasets, dict(seed=sd)) for sd in SEED_CHECK},
            "caba_esitleme": (caba_esitleme, {})}
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        fut = {k: pool.submit(fn, rec, sea, last_full, **kw) for k, (fn, kw) in jobs.items()}
        # Bootstrap'ler çalışırken ana süreç kırılma ve çaba tablosunu hesaplar
        res["kirilma"] = {}
        for n in NAMES:
            col = analiz.MEASURES[n][0]
            f = front[front.yil.between(*windows[n])]
            res["kirilma"][n] = break_analysis(f.yil.values, f[col].values)
        f = front[front.yil.between(*windows["kuzey_oncu"])]
        res["kirilma"]["kuzey_oncu"]["permutasyon_gucu"] = permutation_power(f.yil.values, f.kuzey_oncu.values)
        res["caba"] = effort_table(rec, sea, front, last_full)
        loo = leave_one_out(rec, sea, last_full)
        print("kırılma ve çaba tablosu hazır; bootstrap'ler bekleniyor", flush=True)
        out = {k: f.result() for k, f in fut.items()}

    rule, fixed = out["hucre"]
    uniq, _ = out["hucre_tek"]
    ds, has_ormef = out["veri_seti"]
    ds_sep, has_ormef_sep = out["veri_seti_ayri"]
    res["hucre"] = {n: summarize(rule[n], point[n]) for n in NAMES}
    res["hucre_duyarlilik_sabit_pencere"] = {n: summarize(fixed[n], point[n]) for n in NAMES}
    res["hucre_duyarlilik_kopyalar_tek"] = {n: summarize(uniq[n], point[n]) for n in NAMES}
    res["veri_seti"] = {n: summarize(ds[n], point[n]) for n in NAMES}
    res["veri_seti_birim_sayisi"] = int(dataset_units(rec).nunique())
    res["veri_seti_ormef_cekilen_tekrar"] = int(has_ormef.sum())
    res["veri_seti_ormef_icinde"] = {n: summarize(ds[n][has_ormef], point[n]) for n in NAMES}
    res["veri_seti_ormef_disinda"] = {n: summarize(ds[n][~has_ormef], point[n]) for n in NAMES}
    res["veri_seti_duyarlilik_ormef_iki_birim"] = {n: summarize(ds_sep[n], point[n]) for n in NAMES}
    res["veri_seti_duyarlilik_ormef_iki_birim_ormef_hic_yok"] = int((~has_ormef_sep).sum())
    res["biri_disarida"] = loo
    # Tohum duyarlılığı: ana tohum 0 kalır; başka tohumlarla aralığın uçları ne kadar oynuyor
    res["veri_seti_tohum_duyarliligi"] = {}
    for sd in SEED_CHECK:
        d, _ = out[f"tohum_{sd}"]
        res["veri_seti_tohum_duyarliligi"][str(sd)] = {
            n: summarize(d[n], point[n])["aralik95"] + [int(np.isnan(d[n]).sum())] for n in NAMES}

    # Çaba eşitleme (#43): ana hız değişmez; ortanca ve aralık, nokta = tam veriyle hız
    res["caba_esitleme"] = {"k": list(CABA_K), "tekrar": CABA_TEKRAR,
                            **{str(k): {n: summarize(v[n], point[n]) for n in NAMES}
                               for k, v in out["caba_esitleme"].items()}}
    res["girdi_izi"] = analiz.input_fingerprint(rec, sea)
    (DATA / analiz.H3_FILE).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    write_into_results(rec, sea)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return res


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
