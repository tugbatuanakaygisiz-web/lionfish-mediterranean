"""Simülasyon haritasının verisi → simulasyon/veri.js.

Kayıtlar harita.py'dekiyle aynı (analize giren 2.065 kayıt). Gözlemci adı yazılmaz; yalnız fotoğrafı
gösterilen kayıtlarda, lisans gereği, çekenin adı ve GBIF kayıt sayfasının numarası var.
Dip türü: yayın notunda açıkça "kayalık dip" / "kumlu dip" yazanlar ve GBIF `habitat` alanı dolu olanlar.
Fotoğraf ve GBIF dip türü data/raw/gbif_foto_dip.csv'den (simulasyon_indir.py), yalnız kayıt kimliği aynıysa.
Aynı girdilerle tekrar üretilince aynı dosya çıkar.
"""
import json
import re

import pandas as pd

from ayarlar import DATA, ROOT
from harita import analiz_kayitlari

CIKTI = ROOT / "simulasyon" / "veri.js"
# data/foto_ayiklama.csv: fotoğraflar gözle incelendi (ekran görüntüsü; yaralı, avlanmış ya da çürümüş balık; balığı seçilmeyen).
# Yalnız buradaki nedenler haritadan çıkarılır; kayıtların kendisi haritada kalır.
CIKARILAN = {"ekran", "etik", "secilmiyor"}

# "Balık koy" puanının nedenleri (simulasyon_puan.py). Sıra uygulama.js'teki NEDEN ile aynı.
NEDEN = ["kis_min", "agustos_ort", "log_sig_nokta_50m", "tuzluluk", "log_klorofil"]


def puanlar(hucre, neden):
    """Hücre başına [puan 0–100, model uygun mu, Marmara mı, [[düzey 0/1/2, katkı puanı], ...]].

    Düzey: değerin 351 kıyı hücresi içindeki üçte biri (alt, orta, üst)."""
    n = hucre[["lat", "lon"]].merge(neden, on=["lat", "lon"], how="left", validate="1:1")
    assert n.notna().all().all()
    duzey = {a: pd.qcut(n[a].rank(method="average"), 3, labels=False) for a in NEDEN}
    return [[round(100 * h.orman_uygunluk_bugun), int(h.orman_uygun_bugun), int(h.marmara),
             [[int(duzey[a][i]), round(100 * n["katki_" + a][i])] for a in NEDEN]]
            for i, h in enumerate(hucre.itertuples())]


def isinma_adimlari(hucre, isi):
    """Hücre başına [puanlar, uygun mu, modelin gördüğü aralığın dışında mı]; her biri 9 adım: −1,0 … +1,0 °C (simulasyon_isinma.py)."""
    n = hucre[["lat", "lon"]].merge(isi, on=["lat", "lon"], how="left", validate="1:1")
    assert n.notna().all().all()
    return [[n.loc[i, [c for c in isi if c.startswith(on)]].astype(int).tolist() for on in ("puan_", "uygun_", "disi_")]
            for i in range(len(n))]


def yayilim_yillari(hucre, yay):
    """Hücre başına [ilk kayıt yılı, modelde dolduğu yıl, bakılmış mı], [2025'ten sonra 9 sıcaklık adımında dolduğu yıl]; 0: hiç."""
    n = hucre[["lat", "lon"]].merge(yay, on=["lat", "lon"], how="left", validate="1:1")
    assert n.notna().all().all()
    ileri = [c for c in yay if c.startswith("ileri_")]
    return [[n.loc[i, ["gercek", "model", "bakilan"]].astype(int).tolist(), n.loc[i, ileri].astype(int).tolist()] for i in range(len(n))]


def av_turleri(data_dir, hucre):
    """Aslan balığının midesinden çıktığı yayınlanmış yerli türler (data/simulasyon_av_turleri.csv) ve 2016–2025 kayıtları.

    Döner: [[ad, bilimsel ad, [[kaynak, yer, doi], ...], kısa kanıt cümlesi], ...], [[enlem, boylam, tür no, kayıt sayısı], ...], hücre başına kayıt sayıları.
    """
    t = pd.read_csv(data_dir / "simulasyon_av_turleri.csv")
    adlar = list(dict.fromkeys(t.tur))
    k = pd.read_csv(data_dir / "simulasyon_yerli_kayit.csv")
    k = k.assign(no=lambda d: d.tur.map(adlar.index), lat=lambda d: d.lat.round(3), lon=lambda d: d.lon.round(3))
    nokta = k.groupby(["lat", "lon", "no"]).size().reset_index().values.tolist()
    cell = hucre[["lat", "lon"]].merge(pd.read_csv(data_dir / "arka_plan_hucre.csv"), on=["lat", "lon"], how="left", validate="1:1").cell
    say = k.groupby(["cell", "no"]).size()
    return ([[t[t.tur == a].ad.iloc[0], a, t.loc[t.tur == a, ["kaynak", "yer", "doi"]].values.tolist(),
              t[t.tur == a].kutu.iloc[0]] for a in adlar],
            [[a, b, int(c), int(d)] for a, b, c, d in nokta],
            [[int(say.get((c, i), 0)) for i in range(len(adlar))] for c in cell])


def dip_turu(notu):
    """Yayın notundaki dip türü; açıkça yazmıyorsa None."""
    m = re.search(r"(kayalık|kumlu) dip", str(notu), re.I)
    return m.group(1).lower() if m else None


def veri(data_dir=DATA):
    rec = analiz_kayitlari(data_dir).sort_values(["yil", "lat", "lon", "kayit_id"], kind="mergesort")
    lit = pd.read_csv(data_dir / "raw" / "literatur_kayitlari.csv")
    dip = {k: dip_turu(n) for k, n in zip(lit.kayit_id, lit["not"])}
    hucre = pd.read_csv(data_dir / "senaryo_hucre.csv")
    neden = pd.read_csv(data_dir / "simulasyon_neden.csv")
    isi = pd.read_csv(data_dir / "simulasyon_isinma.csv")
    yay = pd.read_csv(data_dir / "simulasyon_yayilim.csv")
    sinama = json.loads((data_dir / "simulasyon_yayilim.json").read_text(encoding="utf-8"))
    ek = pd.read_csv(data_dir / "raw" / "gbif_foto_dip.csv", keep_default_na=False)
    dip.update({r.kayit_id: r.dip for r in ek.itertuples() if r.dip})
    ayik = pd.read_csv(data_dir / "foto_ayiklama.csv")
    cikan = set(ayik.foto[ayik.neden.isin(CIKARILAN)])
    foto = {}
    for r in ek[(ek.foto != "") & ~ek.foto.isin(cikan)].itertuples():
        foto.setdefault(r.kayit_id, []).append([r.foto, r.ceken, r.lisans, r.kayit_id.removeprefix("GBIF:")])
    kayit, fotolar = [], {}
    for r in rec.itertuples():
        if r.kayit_id in foto:
            fotolar[len(kayit)] = foto[r.kayit_id]
        kayit.append([round(r.lat, 4), round(r.lon, 4), int(r.yil), str(r.tarih), r.kaynak[0],
                      dip.get(r.kayit_id), None if pd.isna(r.belirsizlik_m) else round(r.belirsizlik_m)])
    av, av_kayit, av_hucre = av_turleri(data_dir, hucre)
    return {
        "kayit": kayit,
        "foto": fotolar,  # kayıt sırası → [adres, çeken, lisans, GBIF kayıt numarası]
        "hucre": [[round(h.lat, 3), round(h.lon, 3), round(h.kis_min_bugun, 1), *p, *a, *y, v]
                  for h, p, a, y, v in zip(hucre.itertuples(), puanlar(hucre, neden), isinma_adimlari(hucre, isi),
                                        yayilim_yillari(hucre, yay), av_hucre)],
        "av": av, "av_kayit": av_kayit,
        "sinama": [round(sinama["yontemler"]["model"]["dogru_2025_yuzde"]), round(sinama["hepsi_dolu_2025_yuzde"])],
        "puan_ortanca": round(100 * float(hucre.loc[hucre["var"] == 1, "orman_uygunluk_bugun"].median())),
        "kis_ortanca": round(float(hucre.loc[hucre["var"] == 1, "kis_min_bugun"].median()), 1),
    }


def uret(data_dir=DATA):
    return "const VERI = " + json.dumps(veri(data_dir), ensure_ascii=False, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    CIKTI.write_text(uret(), encoding="utf-8", newline="\n")
    print(CIKTI, CIKTI.stat().st_size)
