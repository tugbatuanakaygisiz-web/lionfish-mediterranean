"""İkinci tür küçük testi (#25): aslan balığının temizleme adımları başka bir türe uygulanır.

Kullanım:  python scripts/ikinci_tur.py --tur "Lagocephalus sceleratus"

Girdi: eldeki hedef-grup kayıtları (data/raw/hedef_grup_gbif.csv, hedef_grup_obis.csv); yeni indirme yok.
Bu kayıtlar yalnız 2016–2025 yıllarından ve yalnız aslan balığıyla ortak veri setlerinden gelir; türün
tam verisi DEĞİLDİR (docs/ikinci-tur-testi.md).
Temizleme scripts/03_temizle.py'nin kendi işlevleriyle (clean, uzun_ozet) yapılır; kod kopyalanmaz.
Aslan balığına özel girdiler uygulanmaz: literatür dosyası, bölgelerin ilk kayıt tablosu (FIRST_RECORDS),
elle inceleme ve ayri_gozlem.csv. Bu adımlar özetten çıkarılır (hiçbiri kayıt silmez; betik bunu denetler).
Çıktılar yalnız data/ikinci_tur/<tür>/ altına yazılır: temiz_kayitlar.csv, temizleme_ozeti.csv,
kontrol_ornegi.csv (tohum 0 ile seçilmiş 30 kayıt; elle inceleme için). Betik data/ altındaki öteki
dosyaların özetini (SHA-256) önce ve sonra alır; biri değişirse hata verir.
"""
import argparse
import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from ayarlar import DATA, RAW

_HERE = Path(__file__).resolve().parent


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, _HERE / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


temizle = _yukle("temizle", "03_temizle.py")
arka_plan = _yukle("arka_plan", "arka_plan.py")  # ortak_bicim: hedef-grup dosyalarını ortak biçime çevirir

CIKTI = DATA / "ikinci_tur"
TOHUM = 0
N_TEMIZ, N_SILINEN = 20, 10  # kontrol örneği: 20 temiz + 10 silinmiş kayıt
# Aslan balığına özel adımlar (adım adının bir parçası). İkinci türde kayıt silmezler; özetten çıkarılır.
ASLAN_BALIGINA_OZEL = ("P. volitans", "Literatür kaydı", "ilk yayımlanmış", "Elle inceleme")
ATILAN_SUTUNLAR = ["veritabaninda_esi", "ilk_kayit_bolgesi", "ilk_kayit_yili", "ilk_kayittan_once",
                   "elle_inceleme", "sorunlar"]


def klasor_adi(tur):
    return tur.strip().lower().replace(" ", "_")


def tur_sec(df, tur, dosya):
    """Dosyadan yalnız istenen türün satırları. Tür adı tam eşleşmelidir (yazar adı, cins adı tek başına
    ya da alt tür eşleşmez)."""
    if "tur" not in df:
        raise ValueError(f"{dosya}: 'tur' sütunu yok; bu dosya hedef-grup biçiminde değil.")
    adlar = df.tur.fillna("").astype(str).str.strip()
    return df[adlar == tur.strip()]


def tur_denetimi(df, tur):
    """Tablodaki her satır istenen tür mü? Değilse hangi adların karıştığını söyleyen hata."""
    adlar = set(df.tur.fillna("").astype(str).str.strip())
    karisik = sorted(adlar - {tur.strip()})
    if karisik:
        raise ValueError(f"'{tur}' tablosuna başka tür karışmış: {karisik}")


def ham_kayitlar(tur, gbif_yolu=RAW / "hedef_grup_gbif.csv", obis_yolu=RAW / "hedef_grup_obis.csv"):
    """İki ham dosyadan istenen türü süzer, 03_temizle'nin beklediği ortak biçime çevirir."""
    g = pd.read_csv(gbif_yolu, dtype={"gozlemci_ozet": str})
    o = pd.read_csv(obis_yolu, dtype={"gozlemci_ozet": str})
    gs, os_ = tur_sec(g, tur, gbif_yolu.name), tur_sec(o, tur, obis_yolu.name)
    if gs.empty and os_.empty:
        turler = sorted(set(g.tur.dropna()) | set(o.tur.dropna()))
        yakin = [t for t in turler if tur.split()[0].lower() in t.lower()]
        ipucu = f" Benzer adlar: {yakin}." if yakin else ""
        raise ValueError(f"'{tur}' hedef-grup dosyalarında yok.{ipucu} Dosyalardaki türler: {turler}")
    gs = gs[gs.veri_seti != temizle.ORMEF_GBIF]  # ORMEF'in GBIF'teki eski sürümü aslan balığında da atılır (#82)
    df = arka_plan.ortak_bicim(gs, os_)
    tur_denetimi(df, tur)
    df["sorunlar"] = ""  # hedef-grup dosyalarında sorun alanı yok; P. volitans adımı bu sütunu okur
    return df.reset_index(drop=True)


def temizle_tur(df, lats, lons, grid):
    """03_temizle.clean'i aslan balığına özel girdiler olmadan çalıştırır.

    Döner: (temiz kayıtlar, uzun adım özeti, silinen kayıtlar ve silindikleri adım).
    """
    silinen = []
    asil_step, asil_ilk = temizle.step, temizle.FIRST_RECORDS

    def kayitli_step(log, d, name, mask_keep):
        m = np.asarray(mask_keep, dtype=bool)
        silinen.extend(zip(d.kayit_id[~m], [name] * int((~m).sum())))
        return asil_step(log, d, name, mask_keep)

    temizle.step, temizle.FIRST_RECORDS = kayitli_step, []  # ilk kayıt tablosu aslan balığına özel
    try:
        temiz, _, ozet, _ = temizle.clean(df, lats, lons, grid, elle=None, ayri=())
    finally:
        temizle.step, temizle.FIRST_RECORDS = asil_step, asil_ilk

    uzun = temizle.uzun_ozet(ozet)
    uzun = uzun[uzun.kaynak.isin(["TOPLAM", "GBIF", "OBIS"])]
    ozel = uzun.adim.str.contains("|".join(map(lambda s: s.replace(".", r"\."), ASLAN_BALIGINA_OZEL)))
    if (uzun[ozel][["elenen", "isaretlenen"]] != 0).any().any():
        raise RuntimeError("Aslan balığına özel bir adım bu türde kayıt sildi ya da işaretledi; denetleyin.")
    uzun = uzun[~ozel].copy()
    uzun["adim"] = uzun.adim.str.replace("Ham kayıt (GBIF + OBIS + literatür)", "Ham kayıt (GBIF + OBIS)",
                                         regex=False)
    temiz = temiz.drop(columns=ATILAN_SUTUNLAR, errors="ignore")
    sil = pd.DataFrame(silinen, columns=["kayit_id", "neden"]).drop_duplicates("kayit_id", keep="last")
    sil = df.drop(columns="gozlemci").merge(sil, on="kayit_id")
    return temiz, uzun.reset_index(drop=True), sil


def kara_hucresinde(df, lats, lons, grid):
    """Kaydın en yakın maske hücresi kara mı (elle kontrolde yardımcı bilgi)."""
    i = np.abs(lats[None, :] - df.lat.values[:, None]).argmin(axis=1)
    j = np.abs(lons[None, :] - df.lon.values[:, None]).argmin(axis=1)
    return grid[i, j] == 1


def kontrol_ornegi(temiz, sil, lats, lons, grid, seed=TOHUM):
    """Elle inceleme için tohumla seçilmiş kayıtlar: N_TEMIZ temiz + N_SILINEN silinmiş."""
    rng = np.random.default_rng(seed)
    t = temiz.iloc[np.sort(rng.choice(len(temiz), size=min(N_TEMIZ, len(temiz)), replace=False))]
    s = sil.iloc[np.sort(rng.choice(len(sil), size=min(N_SILINEN, len(sil)), replace=False))]
    sutun = ["kayit_id", "tur", "kaynak", "veri_seti", "lat", "lon", "tarih", "yil", "kayit_turu",
             "belirsizlik_m"]
    out = pd.concat([t[sutun].assign(durum="temiz", neden=""), s[sutun].assign(durum="silindi")
                     .assign(neden=s.neden.values)], ignore_index=True)
    out["kara_hucresinde"] = kara_hucresinde(out, lats, lons, grid)
    out["bolge"] = [arka_plan.bolge(a, b) for a, b in zip(out.lat, out.lon)]  # kaba kıyı bölgesi
    return out[["durum", "neden"] + sutun + ["kara_hucresinde", "bolge"]]


def ozetler(kok, haric):
    """kok altındaki dosyaların SHA-256 özetleri (haric klasörü dışında)."""
    return {str(p.relative_to(kok)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(kok.rglob("*")) if p.is_file() and haric not in p.parents}


def calistir(tur, cikti=CIKTI, veri=DATA):
    once = ozetler(veri, cikti)
    lats, lons, grid = temizle.land_mask()
    df = ham_kayitlar(tur)
    temiz, ozet, sil = temizle_tur(df, lats, lons, grid)
    tur_denetimi(temiz, tur)
    kontrol = kontrol_ornegi(temiz, sil, lats, lons, grid)
    hedef = cikti / klasor_adi(tur)
    hedef.mkdir(parents=True, exist_ok=True)
    temiz.to_csv(hedef / "temiz_kayitlar.csv", index=False)
    ozet.to_csv(hedef / "temizleme_ozeti.csv", index=False)
    kontrol.to_csv(hedef / "kontrol_ornegi.csv", index=False)
    sonra = ozetler(veri, cikti)
    if once != sonra:
        degisen = sorted(k for k in set(once) | set(sonra) if once.get(k) != sonra.get(k))
        raise RuntimeError(f"data/ altında başka dosya değişti: {degisen}")
    return temiz, ozet, kontrol, len(once)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--tur", required=True, help='Bilimsel ad, ör. "Lagocephalus sceleratus"')
    a = p.parse_args()
    temiz, ozet, kontrol, n = calistir(a.tur)
    print(ozet[ozet.kaynak == "TOPLAM"][["adim", "elenen", "kalan"]].to_string(index=False))
    print(f"\nTemiz kayıt: {len(temiz)} (kaynak: {temiz.kaynak.value_counts().to_dict()}); "
          f"yıllar {temiz.yil.min()}–{temiz.yil.max()}")
    print(f"Kontrol örneği: {len(kontrol)} kayıt → data/ikinci_tur/{klasor_adi(a.tur)}/kontrol_ornegi.csv")
    print(f"data/ altındaki öteki {n} dosya bayt bayt aynı (SHA-256 önce/sonra).")
