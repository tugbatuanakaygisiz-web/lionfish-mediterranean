"""100 kayıtlık elle kontrol (#9, H-2): örneklem seçimi ve kalite raporu.

Üç iş yapar:
  python scripts/06_elle_kontrol.py orneklem  → data/elle_kontrol.csv (75 temiz + 25 kopya diye
                                                silinmiş kayıt, tohum 0; silinen her kayda tutulan
                                                kopyası eklenir). Var olan dosyanın üzerine yazmaz.
  python scripts/06_elle_kontrol.py rapor     → data/elle_kontrol.csv'deki kararlardan
                                                docs/kalite-raporu.md tablosunu ve oranları üretir.
  python scripts/06_elle_kontrol.py kart 11 20 → 11–20 numaralı kayıtların kontrol kartı (Markdown,
                                                ekrana): indirdiğimiz kopyadaki bilgiler + kaynağın
                                                bugünkü halinde aynı yer (±0,001°) ve yılda bulunan
                                                kayıtlar. Kaynaklar yeniden yayımlandığı için eski
                                                bağlantıların bir kısmı açılmıyor (2026-12-24).

Kararlar (`karar` sütunu) Yürütücünün kontrolünden gelir: dogru / hatali / emin_degil.
Kopya eşleşmesi 03_temizle.py'deki kuralların aynısıyla yeniden kurulur: tekrar adımında silinen
kayıt için, kendisinden önce tutulmuş ve tarihi uyumlu ilk kayıt; literatür adımında silinen kayıt
için ölçütü sağlayan ilk GBIF/OBIS kaydı.
"""
import importlib
import math
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from ayarlar import DATA, RAW, ROOT

t = importlib.import_module("03_temizle")

DOSYA = DATA / "elle_kontrol.csv"
RAPOR = ROOT / "docs" / "kalite-raporu.md"
N_TEMIZ, N_SILINEN, TOHUM = 75, 25, 0
KARARLAR = {"dogru", "hatali", "emin_degil"}
# Hatalı kayıtlar için açılan hata kayıtları (bug issue)
HATA_ISSUE = {"56": "#79", "65": "#78", "74": "#78", "80": "#78", "89": "#78"}
BULGULAR = """\
1. **Temiz veri:** 55 kararlı temiz kayıttan 1'i hatalı (56: tarih bizde 2015-10, güncel kaynakta
   2015-09; #79: indirme sabit tutulduğu için kayıt değiştirilmedi, sınırlılık olarak yazıldı). Konumu denizde ya da kıyıda olmayan kayıt bulunmadı (100 noktanın hepsi).
2. **Kopya ayıklama kuralı ayrı gözlemleri birleştirebiliyor (#78).** Aynı yıl, ~500 m ve uyumlu
   tarih ölçütü; aynı gün farklı saatlerde (74: 38 dk; 89: ~6 saat, farklı gözlemci) yapılmış
   gözlemleri ve aynı derlemede farklı yer adıyla listelenen kayıtları (80) tek gözlem sayıyor.
   Yalnız yıl yazan bir kayıt birden çok günlü kayda uyduğunda ilk tutulana bağlanıyor (65).
   **Kontrolden sonra düzeltildi (2026-12-25):** aynı gün farklı gözlemcinin kaydı artık korunuyor
   (89 ve benzerleri); 74 ile 80 elle geri alındı (`data/raw/ayri_gozlem.csv`). Temiz kayıt 2.511 → 2.530;
   hız, cephe, eşik ve AUC değişmedi. 65'te gözlem kaybı yok, yalnız eşleşme yanlış; bırakıldı.
   Gözlemcisi bilinmeyen kayıtlarda benzer birleşmeler kalmış olabilir. Aşağıdaki oranlar ve tablo
   düzeltmeden ÖNCEKİ veriyi ölçer; düzeltilmiş kural için yeni bir örneklem alınmadı.
3. **Kaynaklar indirmeden sonra yeniden yayımlandı.** ORMEF GBIF'te 2026-11-21'de yeni kimliklerle
   yayımlandı; OBIS kimlikleri de değişti. Eski bağlantıların yaklaşık yarısı açılmıyor ve
   doğrulanamayan kayıtların büyük bölümü bu yüzden (ORMEF, çoğunda gün belli). 25 ve 73'te aynı noktada
   gün ve ayı aynı, yılı farklı kayıtlar var: yeni sürümde tarihlerin düzeltilmiş olması **olası
   bir açıklama**, kanıt değil; iki örnek bir desen kanıtlamaz.
4. **İndirdiğimiz kopyada ayrıntı eksik.** Ham dosyalarda balık sayısı, derinlik, yer adı ve kaynak
   kimliği (occurrenceID) yok; bu yüzden bazı eşleşmeler (ör. 68: kopyada o gün o noktada 1 GBIF +
   4 birbirinin aynısı OBIS kaydı) çözülemedi.
5. **Kaynaktaki yer adı ile koordinat çelişkileri** (85: "South Aegean Sea" ama Antalya Körfezi;
   100: "Dbayeh" ~10 km uzak; 95: aynı noktadaki bir ORMEF kaydında "Kalymnos", ~155 km; 2:
   "Zenobia batığı" ama koordinat ~30 km doğuda) bizim veri hatamız değil, kaynağın; kayıtlar
   koordinata göre kullanılıyor.
6. **Örneklem büyüklüğü:** 30 kayıt doğrulanamadığı için kararlı kayıt sayısı 70'e düştü; oranların
   güven aralıkları geniş (temizlerde üst uç %9,6, silinenlerde %45–52).\
"""


def kaynak_url(kayit_id):
    kaynak, kimlik = kayit_id.split(":", 1) if ":" in kayit_id else ("LIT", kayit_id)
    if kaynak == "GBIF":
        return f"https://www.gbif.org/occurrence/{kimlik}"
    if kaynak == "OBIS":
        return f"https://obis.org/occurrence/{kimlik}"
    return ""  # literatür: yayın künyesi ayrı sütunda


def harita_url(lat, lon):
    return f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"


def silme_oncesi():
    """03_temizle.clean() ile aynı sırada, tekrar adımına kadar gelen varlık kayıtları."""
    df = t.load()
    lats, lons, grid = t.land_mask()
    log = []
    df = df[df.durum == "PRESENT"]
    volitans = df.sorunlar.astype(str).str.contains("PTEROIS_VOLITANS_BILDIRIMI")
    df = df[~volitans | t.LITERATUR_VOLITANS_DAHIL]
    df = df[df.yil.notna()]
    df = t.location_steps(log, df)
    return t.land_step(log, df, lats, lons, grid)


def kopya_ciftleri(df):
    """(silinen, tutulan, adım) üçlüleri; 03_temizle.duplicates ve literature_in_databases ile aynı kural."""
    is_dup, s = t.duplicates(df)
    ciftler = []
    for _, grp in s.groupby("yil", sort=False):
        xy, dates = grp[["lat", "lon"]].values, grp.tarih.values
        kisi = t.gozlemci_adi(grp["gozlemci"]).values
        tree, kept = cKDTree(xy), set()
        for n, pt in enumerate(xy):
            eslesen = [m for m in sorted(tree.query_ball_point(pt, t.DUP_RADIUS_DEG))
                       if m in kept and t.ayni_gozlem(xy, dates, kisi, m, n)]
            if eslesen:
                ciftler.append((grp.kayit_id.iloc[n], grp.kayit_id.iloc[eslesen[0]], "tekrar"))
            else:
                kept.add(n)
    assert len(ciftler) == is_dup.sum(), "kopya eşleşmesi 03_temizle ile uyuşmuyor"

    kalan = s[~is_dup]
    db = kalan[kalan.kaynak != "LITERATUR"]
    for _, r in kalan[kalan.kaynak == "LITERATUR"].iterrows():
        esik = max(t.LITERATUR_KOPYA_YARICAP_M, 0 if pd.isna(r.belirsizlik_m) else r.belirsizlik_m)
        aday = db[(db.yil == r.yil) & (np.hypot(db.lat - r.lat, db.lon - r.lon) <= esik / 111_000)]
        aday = aday[[a.startswith(r.tarih) or r.tarih.startswith(a) for a in aday.tarih]]
        if len(aday):
            ciftler.append((r.kayit_id, aday.kayit_id.iloc[0], "literatur"))
    return pd.DataFrame(ciftler, columns=["kayit_id", "tutulan_id", "silme_adimi"]), s


def orneklem():
    if DOSYA.exists():
        sys.exit(f"{DOSYA} zaten var; kararlar silinmesin diye üzerine yazılmadı.")
    temiz = pd.read_csv(DATA / "temiz_kayitlar.csv", dtype={"tarih": str})
    ciftler, hepsi = kopya_ciftleri(silme_oncesi())
    bilgi = hepsi.set_index("kayit_id")[["kaynak", "tarih", "lat", "lon"]]

    a = temiz.sample(N_TEMIZ, random_state=TOHUM)[["kayit_id", "kaynak", "tarih", "lat", "lon"]]
    a.insert(0, "grup", "temiz")
    b = ciftler.sample(N_SILINEN, random_state=TOHUM)
    b = b.join(bilgi, on="kayit_id").join(bilgi.add_prefix("tutulan_"), on="tutulan_id")
    b.insert(0, "grup", "silinen")
    o = pd.concat([a, b], ignore_index=True).sample(frac=1, random_state=TOHUM)
    o.insert(0, "no", range(1, len(o) + 1))

    lit = pd.read_csv(RAW / "literatur_kayitlari.csv").set_index("kayit_id")
    kunye = lambda k: (f"{lit.kaynak_kunye[k]} — {lit.yayindaki_yer[k]} ({lit.yer_adi[k]})"
                       if isinstance(k, str) and k in lit.index else "")
    o["kaynak_url"] = o.kayit_id.map(kaynak_url)
    o["yayin"] = o.kayit_id.map(kunye)
    o["harita_url"] = [harita_url(x, y) for x, y in zip(o.lat, o.lon)]
    o["tutulan_url"] = o.tutulan_id.fillna("").map(lambda k: kaynak_url(k) if k else "")
    o["tutulan_yayin"] = o.tutulan_id.map(kunye)
    o["karar"] = ""
    o["gozlem_kaybi"] = ""
    o["not"] = ""
    sutunlar = ["no", "grup", "kayit_id", "kaynak", "tarih", "lat", "lon", "kaynak_url", "yayin",
                "harita_url", "silme_adimi", "tutulan_id", "tutulan_kaynak", "tutulan_tarih",
                "tutulan_lat", "tutulan_lon", "tutulan_url", "tutulan_yayin", "karar", "gozlem_kaybi", "not"]
    o[sutunlar].to_csv(DOSYA, index=False)
    print(o.grup.value_counts().to_dict(), "→", DOSYA)


def wilson(k, n, z=1.96):
    """%95 Wilson güven aralığı (küçük örneklemde ve 0 hata durumunda da anlamlı)."""
    if n == 0:
        return (float("nan"),) * 2
    p = k / n
    m = z / (1 + z * z / n) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    return max(0.0, c - m), min(1.0, c + m)


def oran_satiri(d, ad, hata=lambda b: b.karar == "hatali"):
    bakilan = d[d.karar.isin(["dogru", "hatali"])]
    k, n = int(hata(bakilan).sum()), len(bakilan)
    alt, ust = wilson(k, n)
    oran = f"{k / n:.1%}" if n else "—"
    ga = f"%{alt * 100:.1f} – %{ust * 100:.1f}" if n else "—"
    return (f"| {ad} | {len(d)} | {n} | {int((d.karar == 'emin_degil').sum())} | {k} | {oran} | {ga} |",
            k, n, ust)


def rapor():
    o = pd.read_csv(DOSYA, dtype=str, keep_default_na=False)
    yanlis = set(o.karar) - KARARLAR - {""}
    if yanlis:
        sys.exit(f"Tanınmayan karar: {sorted(yanlis)}")
    bakildi = (o.karar != "").sum()
    satir_t, k_t, n_t, ust_t = oran_satiri(o[o.grup == "temiz"], "Temiz kayıtlarda hatalı kalan")
    sil = o[o.grup == "silinen"]
    satir_s, *_ = oran_satiri(sil, "Silinenlerde yanlış eşleme (silinen, tutulanla aynı gözlem değil)")
    satir_k, *_ = oran_satiri(sil, "Silinenlerde gözlem kaybı (ayrı gözlem veriden tamamen çıkmış)",
                              hata=lambda b: (b.karar == "hatali") & (b.gozlem_kaybi == "evet"))
    belirsiz = sil[(sil.karar == "hatali") & (sil.gozlem_kaybi == "")]
    if len(belirsiz):
        sys.exit(f"Hatalı silinen kayıtta gozlem_kaybi boş: {list(belirsiz.no)}")
    if n_t == 0:
        h2 = "Henüz karar yok."
    elif bakildi < len(o):
        h2 = f"Ara sonuç ({bakildi}/{len(o)} kayıt kontrol edildi); karar tüm kayıtlar bitince verilir."
    else:
        emin_t = int((o[o.grup == "temiz"].karar == "emin_degil").sum())
        if k_t / n_t > 0.05:
            h2 = f"Temizlerde hatalı oranı {k_t}/{n_t} (%{k_t / n_t * 100:.1f}) > %5: H-2 sağlanmadı."
        elif ust_t <= 0.05:
            h2 = (f"Temizlerde hatalı oranı {k_t}/{n_t}; güven aralığının üst ucu da %{ust_t * 100:.1f} ≤ %5: "
                  "H-2 sağlandı.")
        else:
            # Sonuçlardan önce yazılan ölçüt (72a7778): nokta tahmini ≤ %5 → sağlandı. Koşullar Yürütücü
            # kararıyla (#40, K3) yanına yazılır.
            h2 = (f"Temizlerde hatalı oranı {k_t}/{n_t} (%{k_t / n_t * 100:.1f}), yani nokta tahmini ≤ %5: "
                  "sonuçlardan önce yazılan ölçüte göre **H-2 sağlandı**, iki koşulla: (1) oranlar kopya kuralı "
                  "düzeltilmeden (#78) ÖNCEKİ veriyi ölçer; (2) "
                  f"{emin_t} temiz kayıt doğrulanamadı (emin_degil; çoğu ORMEF derlemesinden) ve orana girmedi. "
                  f"Ayrıca %95 güven aralığının üst ucu %{ust_t * 100:.1f} > %5: bu örneklem büyüklüğüyle oranın "
                  "%5'in altında olduğu istatistiksel olarak gösterilemiyor.")

    def baglanti(url, metin):
        return f"[{metin}]({url})" if url else metin

    satirlar = []
    for _, r in o.iterrows():
        kaynak = baglanti(r.kaynak_url, r.kayit_id) + (f"<br>{r.yayin}" if r.yayin else "")
        tutulan = ""
        if r.grup == "silinen":
            tutulan = (baglanti(r.tutulan_url, r.tutulan_id) + (f"<br>{r.tutulan_yayin}" if r.tutulan_yayin else "")
                       + f"<br>{r.tutulan_tarih}")
        satirlar.append(f"| {r.no} | {r.grup} | {kaynak} | {r.tarih} | "
                        f"[{float(r.lat):.4f}, {float(r.lon):.4f}]({r.harita_url}) | {tutulan} | "
                        f"{r.karar} | {r['not']} |")

    def liste(d):
        return "\n".join(f"- **{r.no}** (`{r.kayit_id}`): {r['not'] or '—'}" for _, r in d.iterrows())

    hatalar = o[o.karar == "hatali"]
    hata_listesi = "\n".join(
        f"- **{r.no}** ({r.grup}; `{r.kayit_id}`"
        + (f"; gözlem kaybı: {r.gozlem_kaybi}" if r.gozlem_kaybi else "") + f") — {HATA_ISSUE.get(r.no, '')}: {r['not']}"
        for _, r in hatalar.iterrows())
    emin = o[o.karar == "emin_degil"]

    metin = f"""# Kalite raporu — 100 kayıtlık elle kontrol (#9, H-2)

Bu dosya `scripts/06_elle_kontrol.py rapor` ile `data/elle_kontrol.csv`'den üretilir; elle düzenlenmez.

## Yöntem
- Örneklem tohum {TOHUM} ile seçildi: `data/temiz_kayitlar.csv`'den {N_TEMIZ} kayıt ve 03_temizle.py'nin
  kopya adımlarında (tekrar eden kayıt; GBIF/OBIS'te zaten olan literatür kaydı) silinen
  kayıtlardan {N_SILINEN} kayıt. İki grup karıştırılıp tek sırada kontrol edildi.
- Her kayıtta Yürütücü kaynak sayfasına (GBIF/OBIS ya da yayın) ve haritaya baktı: konum denizde
  ya da kıyıda ve kaynakla uyumlu mu; tarih kaynakta aynı mı. Silinen kayıtta ayrıca: tutulan
  kayıtla gerçekten aynı gözlem mi (aynı kişi, gün, yer).
- Kaynaklar indirmeden sonra yeniden yayımlandığı için (ör. ORMEF, GBIF'te 2026-11-21) eski
  bağlantıların bir kısmı açılmıyor. Yürütücü kararıyla (2026-12-24) 11. kayıttan başlayarak her
  kayıt için kontrol kartı hazırlandı (`06_elle_kontrol.py kart`): indirdiğimiz kopyadaki bilgiler
  (tarih, veri seti, gözlemci, konum) ve kaynağın bugünkü halinde aynı yıl, ±0,001° içinde bulunan
  kayıtlar. Ölçüt: güncel kaynakta aynı tarih, yer ve ayrıntılarla kayıt varsa **dogru**; bir şey
  açıkça uyuşmuyorsa **hatali**; eşleşme belirsizse **emin_degil**. 1–10 numaralı kayıtlarda
  ölçüt "bağlantıdaki sayfa görüldü" idi; açılmayanlar emin_degil yazıldı.
- Silinen kayıtlarda iki oran ayrı verilir (Yürütücü kararı, 2026-12-25; ölçüt sonuçlardan önce
  "silinen ve tutulan aynı gözlem mi?" idi ve değiştirilmedi): **yanlış eşleme** = hatali kararlar;
  **gözlem kaybı** = bunlardan, ayrı gözlemin temiz veride başka bir kayıtla da bulunmadığı
  (`gozlem_kaybi` = evet) olanlar.
- Karar: **dogru** / **hatali** / **emin_degil**. Oranlar yalnız dogru + hatali kayıtlar üzerinden;
  "emin değil" kayıtlar ayrı sayılır. Güven aralığı: %95 Wilson.

## Sonuç
| Oran | Örneklem | Karar verilen | Emin değil | Hatalı | Oran | %95 güven aralığı |
|---|---|---|---|---|---|---|
{satir_t}
{satir_s}
{satir_k}

**H-2:** {h2}

**#82'den sonra (2026-12-26):** Örneklem eski (iki ORMEF sürümlü) tablodan seçilmişti ve değiştirilmedi; 75 temiz kaydın 39'u yeni tabloda var (düşen 36 kaydın hepsi ORMEF'in eski sürümünden; 22'sinin eşi OBIS'te var), kalanlarda 35 doğru, 1 hatalı, 3 emin değil: hatalı oranı 1/36 (%2,8).

## Hatalı kayıtlar
{hata_listesi or "Yok."}

## Doğrulanamayan kayıtlar (emin_degil; hata sayılmadı)
Temiz ({int((emin.grup == "temiz").sum())}):
{liste(emin[emin.grup == "temiz"])}

Silinen ({int((emin.grup == "silinen").sum())}):
{liste(emin[emin.grup == "silinen"])}

## Bulgular ve sınırlılıklar
{BULGULAR}

## Kontrol tablosu
| No | Grup | Kayıt (kaynak) | Tarih | Konum (harita) | Tutulan kopya | Karar | Not |
|---|---|---|---|---|---|---|---|
""" + "\n".join(satirlar) + "\n"
    RAPOR.write_text(metin, encoding="utf-8")
    print(f"{bakildi}/{len(o)} kayıt kararlı → {RAPOR}")


GBIF_API, OBIS_API = "https://api.gbif.org/v1", "https://api.obis.org/v3"
GBIF_TAKSON = 2334433  # Pterois miles, GBIF omurgası
KUTU = 0.001           # güncel kaynakta arama yarıçapı (°), ~100 m
_veri_seti_adi = {}


def _get(url, **params):
    import requests
    r = requests.get(url, params=params, timeout=60)
    return r.json() if r.status_code == 200 else None


def veri_seti_adi(kaynak, anahtar):
    if (kaynak, anahtar) not in _veri_seti_adi:
        j = (_get(f"{GBIF_API}/dataset/{anahtar}") if kaynak == "GBIF"
             else _get(f"{OBIS_API}/dataset/{anahtar}"))
        ad = (j or {}).get("title") if kaynak == "GBIF" else ((j or {}).get("results") or [{}])[0].get("title")
        _veri_seti_adi[(kaynak, anahtar)] = ad or anahtar
    return _veri_seti_adi[(kaynak, anahtar)]


def kopyamiz(kayit_id):
    """İndirdiğimiz ham dosyadaki satır: tarih, veri seti, gözlemci, kurum."""
    kaynak, kimlik = kayit_id.split(":", 1)
    if kaynak == "GBIF":
        g = pd.read_csv(RAW / "gbif.csv", dtype=str, keep_default_na=False)
        r = g[g.key == kimlik].iloc[0]
        return dict(tarih=r.eventDate, veri_seti=veri_seti_adi("GBIF", r.datasetKey),
                    gozlemci=r.recordedBy, kurum=r.institutionCode, lat=r.decimalLatitude, lon=r.decimalLongitude)
    o = pd.read_csv(RAW / "obis.csv", dtype=str, keep_default_na=False)
    r = o[o.id == kimlik].iloc[0]
    return dict(tarih=r.eventDate, veri_seti=veri_seti_adi("OBIS", r.dataset_id),
                gozlemci=r.recordedBy, kurum=r.institutionCode, lat=r.decimalLatitude, lon=r.decimalLongitude)


def acilir_mi(kayit_id):
    kaynak, kimlik = kayit_id.split(":", 1)
    if kaynak == "GBIF":
        return _get(f"{GBIF_API}/occurrence/{kimlik}") is not None
    return bool((_get(f"{OBIS_API}/occurrence/{kimlik}") or {}).get("total"))


def guncel_kayitlar(kaynak, lat, lon, yil):
    """Kaynağın bugünkü halinde aynı yıl, ±KUTU içindeki Pterois miles kayıtları."""
    lat, lon, yil = float(lat), float(lon), int(yil)
    out = []
    if kaynak == "GBIF":
        j = _get(f"{GBIF_API}/occurrence/search", taxonKey=GBIF_TAKSON, year=yil, limit=20,
                 decimalLatitude=f"{lat - KUTU},{lat + KUTU}", decimalLongitude=f"{lon - KUTU},{lon + KUTU}")
        for r in (j or {}).get("results", []):
            out.append(dict(url=kaynak_url(f"GBIF:{r['key']}"), tarih=r.get("eventDate", ""),
                            veri_seti=r.get("datasetName") or veri_seti_adi("GBIF", r.get("datasetKey")),
                            gozlemci=r.get("recordedBy", ""), sayi=r.get("individualCount", ""),
                            yer=r.get("locality") or r.get("verbatimLocality") or "",
                            derinlik=r.get("depth", ""),
                            lat=r.get("decimalLatitude"), lon=r.get("decimalLongitude")))
    else:
        kutu = (f"POLYGON(({lon - KUTU} {lat - KUTU},{lon + KUTU} {lat - KUTU},{lon + KUTU} {lat + KUTU},"
                f"{lon - KUTU} {lat + KUTU},{lon - KUTU} {lat - KUTU}))")
        j = _get(f"{OBIS_API}/occurrence", scientificname="Pterois miles", geometry=kutu, size=20,
                 startdate=f"{yil}-01-01", enddate=f"{yil}-12-31")
        for r in (j or {}).get("results", []):
            out.append(dict(url=kaynak_url(f"OBIS:{r['id']}"), tarih=r.get("eventDate", ""),
                            veri_seti=r.get("datasetName", ""), gozlemci=r.get("recordedBy", ""),
                            sayi=r.get("individualCount", ""), yer=r.get("locality") or "",
                            derinlik=r.get("depth", r.get("minimumDepthInMeters", "")),
                            lat=r.get("decimalLatitude"), lon=r.get("decimalLongitude")))
    return out


def _kayit_blogu(baslik, kayit_id, yayin, tarih, lat, lon, yil):
    satirlar = [f"**{baslik}:** `{kayit_id}`"]
    if kayit_id.startswith("LIT"):
        satirlar += [f"- Yayın: {yayin}", f"- Tarih: {tarih} · Konum: {lat}, {lon}"]
        return satirlar
    k = kopyamiz(kayit_id)
    acik = acilir_mi(kayit_id)
    satirlar += [f"- Bizim kopyamız: tarih {k['tarih'] or '—'} · veri seti: {k['veri_seti']} · "
                 f"gözlemci: {k['gozlemci'] or '—'} · kurum: {k['kurum'] or '—'} · konum: {k['lat']}, {k['lon']}",
                 f"- Eski bağlantı: {'açılıyor' if acik else 'AÇILMIYOR (kaynak yeniden yayımlanmış)'}",
                 "```", kaynak_url(kayit_id), "```"]
    g = guncel_kayitlar(kayit_id.split(":")[0], lat, lon, yil)
    if not g:
        satirlar.append(f"- Güncel kaynakta aynı yıl ve ~100 m içinde kayıt bulunamadı.")
    else:
        # Tarihi uyumlu olanlar (biri diğerinin daha az hassas hali) önce; en çok 6 gösterilir
        uyumlu = lambda r: str(r["tarih"])[:10].startswith(tarih) or tarih.startswith(str(r["tarih"])[:10])
        g = sorted(g, key=lambda r: not uyumlu(r))
        fazla = len(g) - 6
        g = g[:6]
        satirlar.append(f"- Güncel kaynakta aynı yıl, ~100 m içinde {len(g) + max(fazla, 0)} kayıt"
                        + (f" (tarihi uyumlu olanlar önce, ilk 6'sı):" if fazla > 0 else ":"))
        for n, r in enumerate(g, 1):
            satirlar.append(f"  {n}. tarih {r['tarih'] or '—'} · balık sayısı {r['sayi'] or '—'} · "
                            f"derinlik {r['derinlik'] if r['derinlik'] not in ('', None) else '—'} m · "
                            f"gözlemci {r['gozlemci'] or '—'} · yer adı {r['yer'] or '—'} · {r['veri_seti']}")
        satirlar += ["```"] + [r["url"] for r in g] + ["```"]
    return satirlar


def kart(bas, son):
    o = pd.read_csv(DOSYA, dtype=str, keep_default_na=False)
    for _, r in o[o.no.astype(int).between(int(bas), int(son))].iterrows():
        tur = "SİLİNEN (kopya diye)" if r.grup == "silinen" else "temiz"
        print(f"\n### {r.no}. {tur}\n")
        print("\n".join(_kayit_blogu("Kayıt", r.kayit_id, r.yayin, r.tarih, r.lat, r.lon, r.tarih[:4])))
        print("Harita:\n```\n" + r.harita_url + "\n```")
        if r.grup == "silinen":
            print("\n".join(_kayit_blogu("Tutulan kopyası", r.tutulan_id, r.tutulan_yayin, r.tutulan_tarih,
                                          r.tutulan_lat, r.tutulan_lon, r.tutulan_tarih[:4])))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    is_, *arg = sys.argv[1:] or ["rapor"]
    {"orneklem": orneklem, "rapor": rapor, "kart": kart}[is_](*arg)
