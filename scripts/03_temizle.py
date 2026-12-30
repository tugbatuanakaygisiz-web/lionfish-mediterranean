"""GBIF + OBIS + literatür kayıtlarını birleştirir, temizler ve tekrarları ayıklar.

Her adımda kaç kaydın elendiği data/temizleme_ozeti.csv (yokluk kayıtları için
data/yokluk_ozeti.csv) dosyasına yazılır; bu tablolar raporlarda ve makalenin yöntem
bölümünde doğrudan kullanılabilir. temizleme_ozeti.csv her adımı hem toplam (TOPLAM) hem
kaynak bazında (GBIF, OBIS, LITERATUR) verir.
Bazı kayıtlar silinmez, işaretlenir (K2, #58): bölgenin yayımlanmış ilk kaydından önceye
tarihlenenler (`ilk_kayittan_once`) ve elle incelemede karar verilenler (`elle_inceleme`,
data/raw/elle_inceleme.csv). Bu adımlar özette "işaretlendi (silinmedi)" diye görünür.
Çıktılar: data/temiz_kayitlar.csv, data/yokluk_kayitlari.csv

ORMEF derlemesi yalnız OBIS'teki yeni sürümden alınır; GBIF'teki eski sürüm atılır (Yürütücü
kararı 2026-12-26, #82). `--ormef-iki-surum`: eski hâl, iki sürüm birlikte (duyarlılık). Çıktıları
data/'ya yazdığı için o seçeneği ayrı bir kopyada çalıştırın.
"""
import io
import sys

import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

from ayarlar import DATA, LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, RAW

MAX_UNCERTAINTY_M = 10_000
COAST_TOLERANCE_CELLS = 2  # 5 km'lik hücre; kıyıdan ~10 km içeri kadar tolerans
DUP_RADIUS_DEG = 0.005     # ~500 m; veri tabanları koordinatları farklı yuvarlayabiliyor
AYNI_NOKTA_DEG = 0.0001    # ~11 m; farklı gözlemci adına rağmen aynı kayıt sayılan uzaklık (#78)
KAYNAKLAR = ["GBIF", "OBIS", "LITERATUR"]  # özet sırası ve kopyalarda öncelik sırası
# Yayınlarda P. volitans olarak bildirilen kayıtlar (literatür listesi #3, #4, #5, #9).
# Yürütücü kararı (2026-11-06): analize alınır; Akdeniz'deki P. volitans bildirimleri genetik
# olarak doğrulanmadığından büyük olasılıkla aynı istila. False yapılırsa elenir (duyarlılık analizi).
LITERATUR_VOLITANS_DAHIL = True
ORMEF_GBIF = "8ce8e762-1ebd-4b8c-9b4b-3810e6b19b68"  # ORMEF'in GBIF'teki eski sürümü (#82)
# Literatür kaydının veri tabanlarında zaten bulunduğu sayılacağı uzaklık: en az bu kadar, konum
# belirsizliği daha büyükse o kadar (#38 madde 1). Yayınlardaki gözlemler GBIF/OBIS'e (özellikle
# ORMEF derlemesine) farklı yuvarlanmış koordinatla aktarılabiliyor; yer adından konumlanan
# kayıtların gerçek yeri de belirsizlik içinde herhangi bir yer olabilir.
LITERATUR_KOPYA_YARICAP_M = 5_000

# Bölgelere göre yayımlanmış ilk kayıt yılları (K2, #58). Kural: bölge için yerel PDF'lerde
# (literatür listesi numarası #) geçen EN ERKEN gözlem yılı; tek kalmış bir kayıt ya da kişisel
# bildirim de yayında geçiyorsa sayılır. Bu yıldan önceye tarihlenen kayıtlar SİLİNMEZ,
# `ilk_kayittan_once` sütununda işaretlenir (tarih hatası olabilir; kullanım kararı analizde).
# Sayfa = PDF sayfası (s.) ve varsa dergi sayfası (dergi s.). Yıl bulunamayan bölgede ilk_yil None
# ("kaynaksız"): kayıtlar bölge adını alır ama işaretlenmez. Kutular kara maskesi üzerinde çizilerek
# kontrol edildi (2026-11-12); gerekçeler docs/veri-kaynaklari.md'de.
# Sıra önemli: ilk eşleşen bölge kullanılır; sınırlar dahildir.
# (ad, enlem_min, enlem_max, boylam_min, boylam_max, ilk_yil, kaynak)
FIRST_RECORDS = [
    ("Kıbrıs", 34.4, 35.8, 32.0, 34.7, 2013,
     "Bariche vd. 2013 (#27) s.3: Kıbrıs'ta Şubat 2013'te iki kayıt (Evripidou 2013); "
     "Kletou vd. 2016 (#29) s.3, Şekil 2: Amathounta (Limasol) Şubat 2013, Kıbrıs'ın ilk iki kaydından"),
    ("Girit", 34.5, 35.75, 23.0, 26.4, 2015,
     "Yapıcı 2018 (#30) s.4, dergi s.470, Tablo 1: Kavo Sidero (KD Girit) Kasım 2015 (Dailianis vd. 2016)"),
    ("Güneydoğu Ege (Onikiadalar, Muğla–Aydın kıyısı)", 34.5, 37.5, 26.4, 28.5, 2008,
     "Dimitriadis vd. 2020 (#31) s.4: 2014'e kadar yalnız Levant'ta, 'Ege'den tek istisna "
     "Kalimnos 2008'; sürekli varlık 2015: Yapıcı 2018 (#30) dergi s.470, Tablo 1, Rodos 2015-07-15 "
     "(Crocetta vd. 2015)"),
    ("Türkiye güney kıyısı", 36.0, 37.5, 28.5, 36.3, 2004,
     "Turan & Öztürk 2015 (#2) s.2, dergi s.335: Gazipaşa (Antalya) Mayıs 2004 gözlemi (kişisel "
     "bildirim); belgelenmiş ilk örnek 2014-04-13: Turan vd. 2014 (#1) s.2 (İskenderun, Kaleköy)"),
    ("Orta, batı ve kuzey Ege", 35.0, 41.0, 22.0, 28.5, 2016,
     "Dimitriadis vd. 2020 (#31) s.4: 2014'e kadar Ege'de yalnız Kalimnos 2008, 2015'te "
     "güney Ege, 2016'da güney Mora; s.5: orta ve güney Ege'ye 2016–2018'de yayıldı"),
    ("Libya / Mısır batısı", 30.0, 35.0, 22.0, 32.0, None,
     "kaynaksız: Yapıcı 2018 (#30) s.3, dergi s.469'a göre 2018'e kadar Libya ve Mısır kıyısında "
     "yayımlanmış kayıt yok; Libya'nın ilk kaydı Al Mabruk & Rizgalla 2019 yalnız atıf olarak "
     "(Dimitriadis vd. 2020 s.5) görüldü, gözlem yılı yerel PDF'lerde doğrulanamadı"),
    ("Levant", 30.0, 37.5, 32.0, 37.0, 1991,
     "Golani & Sonin 1992: Turan vd. 2014 (#1) s.1 (Hayfa Körfezi 1991); Yapıcı 2018 (#30) "
     "dergi s.470, Tablo 1 (Herzliya, Temmuz 1991; yer adı iki kaynakta farklı, yıl aynı)"),
]
# Elle inceleme kararlarında işaretlenen kararlar (data/raw/elle_inceleme.csv, K1 Karar 1)
ELLE_KARARLAR = {"hata", "konum_kaba"}

def _kaynak_sayilari(df, onek):
    """Her kaynak için satır sayısı: {"<onek>_GBIF": n, ...}."""
    say = df.kaynak.value_counts() if "kaynak" in df else pd.Series(dtype=int)
    return {f"{onek}_{k}": int(say.get(k, 0)) for k in KAYNAKLAR}


def step(log, df, name, mask_keep):
    before = len(df)
    mask_keep = np.asarray(mask_keep, dtype=bool)
    out = df[mask_keep].copy()
    log.append({"adim": name, "elenen": before - len(out), "kalan": len(out), "isaretlenen": 0,
                **_kaynak_sayilari(df[~mask_keep], "elenen"), **_kaynak_sayilari(out, "kalan"),
                **_kaynak_sayilari(df.iloc[:0], "isaretlenen")})
    return out


def mark(log, df, name, mask_flag):
    """Kayıt silmeyen adım: kaç kaydın işaretlendiğini özete yazar, tabloyu olduğu gibi döndürür."""
    mask_flag = np.asarray(mask_flag, dtype=bool)
    log.append({"adim": name + " — işaretlendi (silinmedi)", "elenen": 0, "kalan": len(df),
                "isaretlenen": int(mask_flag.sum()),
                **_kaynak_sayilari(df.iloc[:0], "elenen"), **_kaynak_sayilari(df, "kalan"),
                **_kaynak_sayilari(df[mask_flag], "isaretlenen")})
    return df


def uzun_ozet(ozet):
    """Adım özetini kaynak bazında satırlara açar: kaynak, adim, elenen, kalan, isaretlenen.

    Önce TOPLAM satırları, sonra her kaynak (KAYNAKLAR sırasıyla) için aynı adımlar gelir.
    `isaretlenen` yalnız kayıt silmeyen (işaretleyen) adımlarda sıfırdan büyüktür.
    """
    sutunlar = ["kaynak", "adim", "elenen", "kalan", "isaretlenen"]
    parcalar = [ozet[["adim", "elenen", "kalan", "isaretlenen"]].assign(kaynak="TOPLAM")]
    for k in KAYNAKLAR:
        if f"kalan_{k}" in ozet:
            parcalar.append(pd.DataFrame({"kaynak": k, "adim": ozet.adim,
                                          "elenen": ozet[f"elenen_{k}"], "kalan": ozet[f"kalan_{k}"],
                                          "isaretlenen": ozet[f"isaretlenen_{k}"]}))
    out = pd.concat(parcalar, ignore_index=True)[sutunlar]
    out["isaretlenen"] = out.isaretlenen.fillna(0).astype(int)
    return out


def clean_date(s):
    """Tarihi YYYY, YYYY-MM veya YYYY-MM-DD biçimine indirger (saat ve aralık sonu atılır)."""
    s = s.astype(str).str.split("/").str[0].str[:10]
    return s.where(s.str.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?"), "")


def load_literature(path):
    """Yayınlardan elle çıkarılmış kayıtları (data/raw/literatur_kayitlari.csv) ortak biçime çevirir.

    kayit_turu = MATERIAL_CITATION (GBIF'in literatürden alınan kayıt terimi). Yayında P. volitans
    olarak bildirilen ve konumu yer adından bulunan kayıtlar `sorunlar` alanında işaretlenir.
    Tarihi boş olan kayıtların yılı da boş kalır; bunlar "Yılı eksik" adımında elenir.
    """
    lit = pd.read_csv(path, dtype={"tarih": str})
    tarih = clean_date(lit.tarih.fillna(""))
    volitans = lit.volitans_bildirimi.astype(str).str.upper() == "TRUE"
    yer_adi = lit.konumlama == "yer_adindan"
    sorunlar = [";".join(b for b, var in (("PTEROIS_VOLITANS_BILDIRIMI", v),
                                           ("KONUM_YER_ADINDAN", y)) if var) or np.nan
                for v, y in zip(volitans, yer_adi)]
    return pd.DataFrame({
        "kayit_id": lit.kayit_id,
        "kaynak": "LITERATUR", "veri_seti": "literatur#" + lit.liste_no.astype(str),
        "lat": lit.lat, "lon": lit.lon, "tarih": tarih,
        "yil": pd.to_numeric(tarih.str[:4], errors="coerce"),
        "kayit_turu": "MATERIAL_CITATION", "belirsizlik_m": lit.belirsizlik_m,
        "durum": "PRESENT", "sorunlar": sorunlar,
        # Kuralın yakalayamadığı, elle bulunmuş GBIF/OBIS eşi (kayit_id'ler, ';' ile); yoksa boş (#39)
        "esi_elle": lit.get("veritabani_esi_elle", pd.Series(np.nan, index=lit.index)),
    })


def load(ormef_iki_surum=False):
    """Üç kaynağı ortak biçimde birleştirir. ORMEF'in GBIF'teki eski sürümü atılır (#82);
    ormef_iki_surum=True ise tutulur (duyarlılık)."""
    g = pd.read_csv(RAW / "gbif.csv")
    if not ormef_iki_surum:
        g = g[g.datasetKey != ORMEF_GBIF]
    g = pd.DataFrame({
        "kayit_id": "GBIF:" + g["key"].astype(str),
        "kaynak": "GBIF", "veri_seti": g.datasetKey,
        "lat": g.decimalLatitude, "lon": g.decimalLongitude,
        "tarih": clean_date(g.eventDate), "yil": g.year,
        "kayit_turu": g.basisOfRecord.str.upper(),
        "belirsizlik_m": g.coordinateUncertaintyInMeters,
        "durum": g.occurrenceStatus.str.upper(),
        "sorunlar": g["issues"], "gozlemci": g.recordedBy,
    })
    o = pd.read_csv(RAW / "obis.csv")
    o = pd.DataFrame({
        "kayit_id": "OBIS:" + o["id"].astype(str),
        "kaynak": "OBIS", "veri_seti": o.dataset_id,
        "lat": o.decimalLatitude, "lon": o.decimalLongitude,
        "tarih": clean_date(o.eventDate), "yil": o.date_year,
        "kayit_turu": o.basisOfRecord.str.upper().str.replace(
            r"(?<=[A-Z])(?=OBSERVATION|SPECIMEN|SAMPLE)", "_", regex=True),
        "belirsizlik_m": o.coordinateUncertaintyInMeters,
        # OBIS'teki iNaturalist alt kümesinde bu alana tür kimliği yazılmış;
        # "absent" değilse var sayıyoruz
        "durum": np.where(o.occurrenceStatus.str.lower() == "absent", "ABSENT", "PRESENT"),
        # "flags" DataFrame'in kendi özelliğiyle çakıştığı için köşeli parantezle okunur
        "sorunlar": o["flags"], "gozlemci": o.recordedBy,
    })
    lit = load_literature(RAW / "literatur_kayitlari.csv")
    df = pd.concat([g, o, lit], ignore_index=True)
    df["tarih_hassasiyeti"] = df.tarih.str.len().map({4: "yil", 7: "ay", 10: "gun"}).fillna("yok")
    return df


def first_record_info(df):
    """Her kayıt için düştüğü bölge (FIRST_RECORDS'ta ilk eşleşen) ve bölgenin ilk kayıt yılı.

    Döndürür: (bölge adı — bölge dışıysa boş metin, ilk yıl — bölge dışı ya da kaynaksızsa NaN).
    """
    bolge = pd.Series("", index=df.index, dtype=object)
    yil = pd.Series(np.nan, index=df.index)
    for ad, la0, la1, lo0, lo1, ilk, _ in FIRST_RECORDS:
        inside = df.lat.between(la0, la1) & df.lon.between(lo0, lo1) & (bolge == "")
        bolge[inside] = ad
        yil[inside] = np.nan if ilk is None else ilk
    return bolge, yil


def first_record_year(df):
    """Her kayıt için bulunduğu bölgenin yayımlanmış ilk kayıt yılı (bölge dışı/kaynaksızsa NaN)."""
    return first_record_info(df)[1]


def load_manual_review(path):
    """Elle inceleme kararlarını (data/raw/elle_inceleme.csv) okur ve denetler."""
    el = pd.read_csv(path, dtype=str)
    bilinmeyen = set(el.karar) - ELLE_KARARLAR
    if bilinmeyen:
        raise ValueError(f"elle_inceleme.csv: bilinmeyen karar {sorted(bilinmeyen)}")
    if el.kayit_id.duplicated().any():
        raise ValueError("elle_inceleme.csv: aynı kayit_id iki kez yazılmış")
    return el


def dedupe_absences(ab):
    """Aynı noktadaki aynı günün tekrar sayımlarını tek ziyaret olarak birleştirir."""
    key = [ab.lat.round(4), ab.lon.round(4), ab.tarih]
    first = ab.groupby(key, sort=False).head(1).copy()
    first["tekrar_sayisi"] = ab.groupby(key, sort=False).size().values
    return first.reset_index(drop=True)


def land_mask():
    """5 km çözünürlüklü kara/deniz maskesi (0 = deniz, 1 = kara)."""
    cache = DATA / "kara_maskesi.npz"
    if cache.exists():
        m = np.load(cache)
        return m["lats"], m["lons"], m["grid"]
    q = (f"?mask[(2020-02-16)][({LAT_MAX}):1:({LAT_MIN})][({LON_MIN}):1:({LON_MAX})]")
    r = requests.get("https://coastwatch.pfeg.noaa.gov/erddap/griddap/NOAA_DHW_monthly.csv" + q,
                     timeout=300)
    r.raise_for_status()
    m = pd.read_csv(io.StringIO(r.text), skiprows=[1])
    lats = np.sort(m.latitude.unique())
    lons = np.sort(m.longitude.unique())
    grid = m.pivot(index="latitude", columns="longitude", values="mask").loc[lats, lons].values
    np.savez_compressed(cache, lats=lats, lons=lons, grid=grid)
    return lats, lons, grid


def far_from_sea(df, lats, lons, grid):
    """Kayıt kara hücresindeyse ve çevresindeki ~10 km içinde hiç deniz yoksa True."""
    i = np.abs(lats[None, :] - df.lat.values[:, None]).argmin(axis=1)
    j = np.abs(lons[None, :] - df.lon.values[:, None]).argmin(axis=1)
    k = COAST_TOLERANCE_CELLS
    out = []
    for a, b in zip(i, j):
        win = grid[max(a - k, 0):a + k + 1, max(b - k, 0):b + k + 1]
        out.append(not (win == 0).any())
    return np.array(out, dtype=bool)  # boş girdide de mantıksal dizi dönsün


def gozlemci_adi(s):
    """Gözlemci adını karşılaştırma için sadeleştirir; bilinmiyorsa boş metin."""
    return s.fillna("").astype(str).str.strip().str.casefold()


def ayni_gozlem(xy, tarih, gozlemci, a, b):
    """~500 m içindeki iki kayıt (a, b: sıra numaraları) aynı gözlem sayılır mı?

    Tarihler uyumlu olmalı. İki kaydın da günü ve gözlemcisi belliyse ve gözlemciler farklıysa
    ayrı gözlemdir (#78). İstisna: nokta ~11 m içinde aynıysa ad farkına bakılmaz; aynı kayıt iki
    veri tabanında farklı kullanıcı adıyla durabiliyor (ör. "Lin" / "lindra").
    """
    if not (tarih[a].startswith(tarih[b]) or tarih[b].startswith(tarih[a])):
        return False
    gunlu = len(tarih[a]) == 10 and len(tarih[b]) == 10
    farkli_kisi = gozlemci[a] and gozlemci[b] and gozlemci[a] != gozlemci[b]
    return not (gunlu and farkli_kisi and np.hypot(*(xy[a] - xy[b])) > AYNI_NOKTA_DEG)


def duplicates(df, ayri=()):
    """Aynı yıl içinde ~500 m mesafede ve tarihleri uyumlu kayıtları kopya sayar.

    "Uyumlu" = biri diğerinin daha az hassas hali ("2020" ile "2020-07-16" gibi) ya da aynısı.
    Kayıtlar en hassas tarihten başlayarak sırayla tutulur; daha önce tutulmuş bir kayıtla
    uyumlu olan sonraki kayıt atılır. Böylece aynı yerde farklı günlerde yapılmış iki gözlem
    korunur, ama yalnızca yıl bilgisi olan kopyaları elenir. Aynı günde iki farklı gözlemcinin
    kaydı da korunur (#78; `ayni_gozlem`). Gözlemcisi bilinmeyen kayıtlarda ad ölçütü uygulanmaz.

    Sonuç girdi sırasına bağlı olmasın diye aynı öncelikteki kayıtlar sabit bir kuralla
    sıralanır: kaynak (GBIF, OBIS, LITERATUR), veri seti, enlem, boylam, tarih (kararlı sıralama).
    Böylece aynı gözlem hem bir veri tabanında hem bir yayında aynı hassasiyetle varsa veri
    tabanındaki tutulur, literatür kaydı kopya olarak sayılır. Yayının tarihi daha hassassa
    (ör. yayında gün, GBIF'te yalnız yıl) literatür kaydı tutulur, veri tabanı kaydı atılır; o
    literatür kaydı `veritabaninda_esi` ile işaretlenir ve H-1'e sayılmaz (#39). Kuralın eşiğini
    aşan bilinen eşler `literatur_kayitlari.csv` `veritabani_esi_elle` sütunuyla elle verilir.

    `ayri`: elle kontrolde ayrı gözlem olduğu görülen kayıtların kimlikleri (#78). Bu kayıtlar
    kopya sayılmaz ve TUTULMUŞ sayılır; böylece onların kendi kopyaları (ör. OBIS'teki aynısı)
    yine elenir (#40).
    """
    order = {"gun": 0, "ay": 1, "yil": 2, "yok": 3}
    oncelik = {k: i for i, k in enumerate(KAYNAKLAR)}
    df = df.assign(_p=df.tarih_hassasiyeti.map(order),
                   _s=df.kaynak.map(oncelik).fillna(len(KAYNAKLAR)).astype(int),
                   _v=df.veri_seti.astype(str))
    df = df.sort_values(["_p", "_s", "_v", "lat", "lon", "tarih"], kind="mergesort")
    df = df.drop(columns=["_p", "_s", "_v"])
    ad = gozlemci_adi(df["gozlemci"]) if "gozlemci" in df else pd.Series("", index=df.index)
    elle_ayri = df.kayit_id.isin(list(ayri)) if "kayit_id" in df else pd.Series(False, index=df.index)
    dup_idx = set()
    for _, grp in df.groupby("yil", sort=False):
        xy = grp[["lat", "lon"]].values
        dates, kisi, korunan = grp.tarih.values, ad[grp.index].values, elle_ayri[grp.index].values
        tree = cKDTree(xy)
        kept = set()
        for n, pt in enumerate(xy):
            near = tree.query_ball_point(pt, DUP_RADIUS_DEG)
            if not korunan[n] and any(m in kept and ayni_gozlem(xy, dates, kisi, m, n) for m in near):
                dup_idx.add(grp.index[n])
            else:
                kept.add(n)
    return df.index.isin(list(dup_idx)), df


def literature_in_databases(df):
    """Veri tabanlarında (GBIF/OBIS) zaten bulunan literatür kayıtları için True.

    Ölçüt: aynı yıl, tarihler uyumlu (biri diğerinin daha az hassas hali) ve uzaklık
    max(LITERATUR_KOPYA_YARICAP_M, literatür kaydının konum belirsizliği) içinde.
    Eşleşmede literatür kaydı elenir, veri tabanı kaydı kalır: veri tabanı kayıtlarının kendi
    koordinatı var ve tek bir belirsiz literatür kaydı birden çok veri tabanı kaydını silmemeli.
    Eşik açısal derece ile ölçülür (kopya adımıyla aynı yaklaşım; 1° ≈ 111 km).
    """
    is_lit = (df.kaynak == "LITERATUR").values
    out = np.zeros(len(df), dtype=bool)
    db = df[~is_lit]
    for i in np.flatnonzero(is_lit):
        r = df.iloc[i]
        esik = max(LITERATUR_KOPYA_YARICAP_M, 0 if pd.isna(r.belirsizlik_m) else r.belirsizlik_m)
        aday = db[(db.yil == r.yil)
                  & (np.hypot(db.lat - r.lat, db.lon - r.lon) <= esik / 111_000)]
        out[i] = any(t.startswith(r.tarih) or r.tarih.startswith(t) for t in aday.tarih)
    return out


def location_steps(log, df):
    """Koordinat ve belirsizlik adımları; hem var hem yokluk kayıtlarına uygulanır."""
    df = step(log, df, "Koordinat eksik veya (0,0)",
              df.lat.notna() & df.lon.notna() & ~((df.lat == 0) & (df.lon == 0)))
    # İndirme zaten bu alanla sınırlı; adım, alan filtresi olmayan kaynaklar (literatür) için
    df = step(log, df, "Çalışma alanı dışı",
              df.lat.between(LAT_MIN, LAT_MAX) & df.lon.between(LON_MIN, LON_MAX))
    df = step(log, df, "Enlem = boylam (veri girişi hatası)", df.lat.round(4) != df.lon.round(4))
    df = step(log, df, f"Konum belirsizliği > {MAX_UNCERTAINTY_M // 1000} km",
              ~(df.belirsizlik_m > MAX_UNCERTAINTY_M))
    return df


def land_step(log, df, lats, lons, grid):
    return step(log, df, "Karada, denize > ~10 km uzak", ~far_from_sea(df, lats, lons, grid))


def clean(df, lats, lons, grid, elle=None, ayri=()):
    """Temizleme adımlarını sırayla uygular.

    Döndürür: (temiz kayıtlar, yokluk kayıtları, adım özeti, yokluk adım özeti). Kara maskesi ve
    elle inceleme kararları (`elle`: kayit_id, karar sütunlu tablo; yoksa None) parametre olarak
    alınır; böylece testler internete ve dosyalara çıkmadan çalışabilir. `ayri`: kural kopya dese de
    elle kontrolde ayrı gözlem olduğu görülen kayıtların kimlikleri (data/raw/ayri_gozlem.csv, #78).
    """
    log = [{"adim": "Ham kayıt (GBIF + OBIS + literatür)", "elenen": 0, "kalan": len(df),
            "isaretlenen": 0, **_kaynak_sayilari(df.iloc[:0], "elenen"),
            **_kaynak_sayilari(df, "kalan"), **_kaynak_sayilari(df.iloc[:0], "isaretlenen")}]

    # Yokluk kayıtları (ClimateFish sualtı sayımları) ileride model için ayrıca saklanır.
    # Önce aynı konum adımlarından geçer; sonra her ziyaretteki 4-16 tekrar sayım tek
    # ziyarete indirgenir.
    ab = df[df.durum == "ABSENT"].drop(columns=["esi_elle", "gozlemci"], errors="ignore")
    ab_log = [{"adim": "Yokluk kaydı (ham satır)", "elenen": 0, "kalan": len(ab)}]
    ab = land_step(ab_log, location_steps(ab_log, ab), lats, lons, grid)
    before = len(ab)
    ab = dedupe_absences(ab)
    ab_log.append({"adim": "Aynı ziyaretin tekrar sayımı birleştirildi",
                   "elenen": before - len(ab), "kalan": len(ab)})

    df = step(log, df, "Yokluk (absent) kaydı — ayrı dosyaya alındı", df.durum == "PRESENT")
    volitans = df.sorunlar.astype(str).str.contains("PTEROIS_VOLITANS_BILDIRIMI")
    df = step(log, df, "Yayında P. volitans olarak bildirilmiş (Yürütücü kararıyla dahil)",
              ~volitans | LITERATUR_VOLITANS_DAHIL)
    df = step(log, df, "Yılı eksik", df.yil.notna())
    df = location_steps(log, df)

    df = land_step(log, df, lats, lons, grid)

    # H-1 (veri tabanlarında olmayan literatür kaydı) için: literatür kaydının GBIF/OBIS'te eşi
    # var mı, kopya adımından ÖNCE bakılır. Kopya adımı daha hassas tarihli literatür kaydını tutup
    # veri tabanındaki eşini silebilir; o zaman sonraki adım eşi bulamaz ve kayıt yanlışlıkla
    # "veri tabanında yok" sayılırdı (#39, B13).
    # Elle eşleştirme: yayındaki koordinatla veri tabanındaki arasında kuralın eşiğinden büyük fark
    # olan aynı gözlemler (Adrasan 2015–2016: yayında 36.31K, ORMEF'te 36.21K; #39 Sonnet kontrolü).
    elle_esi = (df["esi_elle"].fillna("").astype(str).str.strip() != "").values if "esi_elle" in df \
        else np.zeros(len(df), dtype=bool)
    df = df.assign(veritabaninda_esi=literature_in_databases(df) | elle_esi)
    df = df.drop(columns="esi_elle", errors="ignore")
    is_dup, df = duplicates(df, ayri)
    df = step(log, df, "Tekrar eden kayıt (aynı yıl, ~500 m, uyumlu tarih, aynı gün farklı gözlemci "
              "değil)", ~is_dup)
    df = df.drop(columns="gozlemci", errors="ignore")  # yalnız kopya ölçütü; çıktıya kişi adı yazılmaz
    df = step(log, df, "Literatür kaydı GBIF/OBIS'te zaten var (aynı yıl, ≤ 5 km ya da "
              "belirsizlik, uyumlu tarih)", ~literature_in_databases(df))

    df = mark(log, df, "Literatür kaydının GBIF/OBIS'te eşi var ama kayıt kaldı (eşi daha az hassas "
              "tarihli ya da elle eşleştirildi; H-1'e sayılmaz)", df.veritabaninda_esi)

    # İşaretleme adımları: kayıt silinmez (K2, #58). Bölgenin yayımlanmış ilk kaydından önceye
    # tarihlenen kayıt tarih hatası olabilir; ana analizde kullanılıp kullanılmayacağı analizde
    # (Karar 3) belirlenir. Kayıt silmedikleri için sıraları sonucu değiştirmez; özetin sonunda durur.
    bolge, ilk = first_record_info(df)
    df["ilk_kayit_bolgesi"] = bolge
    df["ilk_kayit_yili"] = ilk.astype("Int64")
    df["ilk_kayittan_once"] = (df.yil < ilk).fillna(False).astype(bool)
    df = mark(log, df, "Bölgenin ilk yayımlanmış kaydından önce tarihlenmiş", df.ilk_kayittan_once)

    karar = pd.Series("", index=df.index, dtype=object)
    if elle is not None and len(elle) and "kayit_id" in df:
        karar = df.kayit_id.map(dict(zip(elle.kayit_id, elle.karar))).fillna("")
    df["elle_inceleme"] = karar
    df = mark(log, df, "Elle inceleme kararı (data/raw/elle_inceleme.csv)", df.elle_inceleme != "")

    df["yil"] = df.yil.astype(int)
    df = df.sort_values(["yil", "tarih"]).reset_index(drop=True)
    return df, ab, pd.DataFrame(log), pd.DataFrame(ab_log)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows'ta yönlendirilmiş çıktıda "≤" hatası vermesin
    iki_surum = "--ormef-iki-surum" in sys.argv[1:]
    df = load(ormef_iki_surum=iki_surum)
    lats, lons, grid = land_mask()
    elle = load_manual_review(RAW / "elle_inceleme.csv")
    ayri = pd.read_csv(RAW / "ayri_gozlem.csv", dtype=str).kayit_id
    eksik = (set(elle.kayit_id) | set(ayri)) - set(df.kayit_id)
    if not iki_surum:  # eski ORMEF sürümünün işaretleri bilerek kullanılmıyor (#82; eşleri OBIS'te)
        g = pd.read_csv(RAW / "gbif.csv", usecols=["key", "datasetKey"])
        eski = eksik & set("GBIF:" + g.key[g.datasetKey == ORMEF_GBIF].astype(str))
        eksik -= eski
        print(f"Eski ORMEF sürümüne ait {len(eski)} elle işaret kullanılmadı (#82).")
    if eksik:
        print("UYARI: elle_inceleme.csv / ayri_gozlem.csv'de ham veride olmayan kayıt:", sorted(eksik))
    df, ab, ozet, ab_ozet = clean(df, lats, lons, grid, elle, ayri)

    # kayit_id yalnız varlık kayıtlarında taşınır (elle inceleme eşleştirmesi için); yokluk dosyası
    # biçimi değişmesin diye burada atılır.
    ab.drop(columns="kayit_id", errors="ignore").to_csv(DATA / "yokluk_kayitlari.csv", index=False)
    ab_ozet = ab_ozet[["adim", "elenen", "kalan"]]
    ab_ozet.to_csv(DATA / "yokluk_ozeti.csv", index=False)
    print(ab_ozet.to_string(index=False), "\n")
    df.to_csv(DATA / "temiz_kayitlar.csv", index=False)
    uzun = uzun_ozet(ozet)
    uzun.to_csv(DATA / "temizleme_ozeti.csv", index=False)
    print(ozet[["adim", "elenen", "kalan"] + [f"kalan_{k}" for k in KAYNAKLAR]].to_string(index=False))
    print("\nKaynaklara göre:", df.kaynak.value_counts().to_dict())
    lit = df[df.kaynak == "LITERATUR"]
    print(f"H-1 — veri tabanlarında karşılığı olmayan literatür kaydı: {int((~lit.veritabaninda_esi).sum())}"
          f" (temizde {len(lit)} literatür kaydı; {int(lit.veritabaninda_esi.sum())} tanesinin eşi GBIF/OBIS'te)")
    print("Tarih hassasiyeti:", df.tarih_hassasiyeti.value_counts().to_dict())
    print("Yıl aralığı:", df.yil.min(), "-", df.yil.max())
    print("İlk kayıttan önce (işaretli):",
          df[df.ilk_kayittan_once].groupby("ilk_kayit_bolgesi").size().to_dict())
    print("Elle inceleme (işaretli):", df.elle_inceleme[df.elle_inceleme != ""].value_counts().to_dict())
