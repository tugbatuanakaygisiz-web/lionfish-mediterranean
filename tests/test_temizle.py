"""scripts/03_temizle.py temizleme kurallarının birim testleri.

Testler internete çıkmaz: kayıtlar elle kurulur, kara maskesi yapaydır
(her yer deniz, yalnız 38–40°K / 30–33°D arası kara). Senaryo tablosu: tests/test-cases.md
"""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("temizle", ROOT / "scripts" / "03_temizle.py")
temizle = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(temizle)

LATS = np.round(np.arange(30.0, 41.0001, 0.05), 2)
LONS = np.round(np.arange(22.0, 37.0001, 0.05), 2)
GRID = np.zeros((len(LATS), len(LONS)), dtype=int)
GRID[np.ix_((LATS >= 38) & (LATS <= 40), (LONS >= 30) & (LONS <= 33))] = 1


def kayitlar(*satirlar):
    """Varsayılanı Levant açıklarında (33,0°K, 34,5°D), 2020'de görülmüş bir kayıt olan tablo."""
    varsayilan = {"kaynak": "GBIF", "veri_seti": "x", "lat": 33.0, "lon": 34.5,
                  "tarih": "2020-07-16", "yil": 2020, "kayit_turu": "HUMAN_OBSERVATION",
                  "belirsizlik_m": np.nan, "durum": "PRESENT", "sorunlar": np.nan}
    df = pd.DataFrame([{**varsayilan, **s} for s in satirlar])
    df["tarih_hassasiyeti"] = df.tarih.str.len().map({4: "yil", 7: "ay", 10: "gun"}).fillna("yok")
    return df


def temizle_(df):
    return temizle.clean(df, LATS, LONS, GRID)


# T-01 ----------------------------------------------------------------------------------
def test_kopya_az_hassas_tarihli_olan_elenir():
    df = kayitlar({"tarih": "2020", "veri_seti": "obis"},
                  {"tarih": "2020-07-16", "lat": 33.001})  # ~110 m ötede, gün hassasiyetli
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 1
    assert temiz.tarih.iloc[0] == "2020-07-16"


def test_kopya_ayni_yerde_farkli_gunler_korunur():
    df = kayitlar({"tarih": "2020-07-16"}, {"tarih": "2020-07-20"})
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 2


def test_kopya_500_m_otesindeki_kayit_korunur():
    df = kayitlar({"tarih": "2020"}, {"tarih": "2020-07-16", "lat": 33.01})  # ~1,1 km
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 2


def test_kopya_farkli_yillar_korunur():
    df = kayitlar({"tarih": "2020", "yil": 2020}, {"tarih": "2021", "yil": 2021})
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 2


def test_kopya_tarihi_bos_kayitlar_yil_farkliysa_korunur():
    # #43: tarih metni boşsa her tarihle "uyumlu" görünür; yılların ayrı tutulmasını yalnız yıl
    # gruplaması sağlar (gruplamayı kaldıran bozma eski testlerden geçiyordu)
    df = kayitlar({"tarih": "", "yil": 2020}, {"tarih": "", "yil": 2021})
    temiz, _, _, _ = temizle_(df)
    assert sorted(temiz.yil) == [2020, 2021]


@pytest.mark.parametrize("a,b,kalan", [
    # ~55 m arayla, aynı gün; #78 (elle kontrol 89)
    ({"gozlemci": "Ayşe"}, {"gozlemci": "Mehmet", "lat": 33.0005}, 2),
    # aynı kişi (büyük harf ve boşluk farkı ad farkı sayılmaz)
    ({"gozlemci": "Ayşe K"}, {"gozlemci": " ayşe k ", "lat": 33.0005}, 1),
    # bir tarafın gözlemcisi bilinmiyor: eski kural
    ({"gozlemci": "Ayşe"}, {"gozlemci": np.nan, "lat": 33.0005}, 1),
    # aynı nokta: aynı kayıt iki veri tabanında farklı kullanıcı adıyla
    ({"gozlemci": "Lin"}, {"gozlemci": "lindra", "kaynak": "OBIS"}, 1),
    # yalnız yılı belli kayıtta ad farkı ayırt etmeye yetmez
    ({"gozlemci": "Ayşe"}, {"gozlemci": "Mehmet", "lat": 33.0005, "tarih": "2020"}, 1),
])
def test_kopya_ayni_gun_farkli_gozlemci(a, b, kalan):
    temiz, _, _, _ = temizle_(kayitlar(a, b))
    assert len(temiz) == kalan
    assert "gozlemci" not in temiz


def test_kopya_ayri_gozlemin_obis_esi_yine_elenir():
    # İkinci kişinin kaydı kalır; onun OBIS'teki aynısı kendi eşine bağlanıp elenir
    df = kayitlar({"gozlemci": "Ayşe"}, {"gozlemci": "Mehmet", "lat": 33.0005},
                  {"gozlemci": "Mehmet", "lat": 33.0005, "kaynak": "OBIS"})
    temiz, _, _, _ = temizle_(df)
    assert sorted(temiz.kaynak) == ["GBIF", "GBIF"]


def test_elle_ayri_gozlem_denen_kayit_kopya_sayilmaz():
    df = kayitlar({"kayit_id": "GBIF:1"}, {"kayit_id": "GBIF:2", "lat": 33.0005},
                  {"kayit_id": "GBIF:3", "lat": 33.0006})
    temiz, _, _, _ = temizle.clean(df, LATS, LONS, GRID, ayri=["GBIF:2"])
    assert sorted(temiz.kayit_id) == ["GBIF:1", "GBIF:2"]


def test_elle_ayri_gozlemin_kendi_kopyasi_da_elenir():
    # #40: GBIF:2 elle "ayrı gözlem"; GBIF:3 onun ~440 m ötedeki kopyası ama GBIF:1'e ~890 m.
    # GBIF:2 tutulmuş sayılmazsa GBIF:3 de temizde kalır ve aynı gözlem iki kez sayılır.
    df = kayitlar({"kayit_id": "GBIF:1"}, {"kayit_id": "GBIF:2", "lat": 33.004},
                  {"kayit_id": "GBIF:3", "lat": 33.008})
    temiz, _, _, _ = temizle.clean(df, LATS, LONS, GRID, ayri=["GBIF:2"])
    assert sorted(temiz.kayit_id) == ["GBIF:1", "GBIF:2"]


def test_kopya_sonucu_girdi_sirasina_bagli_degil():
    # #37 madde 2: aynı öncelikteki kayıtlar sabit kuralla sıralanıyor (Yürütücü kararı)
    # A–B ve B–C arası ~450 m, A–C arası ~900 m; hepsi aynı ay
    a, b, c = ({"tarih": "2020-07", "lat": 33.0 + d} for d in (0.0, 0.004, 0.008))
    n1 = len(temizle_(kayitlar(a, b, c))[0])
    n2 = len(temizle_(kayitlar(b, a, c))[0])
    assert n1 == n2


# T-02 ----------------------------------------------------------------------------------
def test_karanin_ortasindaki_nokta_elenir():
    df = kayitlar({"lat": 39.0, "lon": 31.5})
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 0


def test_kiyiya_yakin_kara_hucresi_korunur():
    df = kayitlar({"lat": 38.05, "lon": 31.5})  # karada ama denize ~5 km
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 1


# T-03 ----------------------------------------------------------------------------------
# K2 (#58): bu adım artık silmiyor, işaretliyor.
@pytest.mark.parametrize("yil, isaretli", [(2015, True), (2016, False)])
def test_ege_ilk_kayittan_onceki_tarih_silinmez_isaretlenir(yil, isaretli):
    df = kayitlar({"lat": 37.0, "lon": 26.0, "yil": yil, "tarih": str(yil)})
    temiz, _, ozet, _ = temizle_(df)
    assert len(temiz) == 1
    assert bool(temiz.ilk_kayittan_once.iloc[0]) is isaretli
    assert temiz.ilk_kayit_bolgesi.iloc[0] == "Orta, batı ve kuzey Ege"
    assert temiz.ilk_kayit_yili.iloc[0] == 2016
    satir = ozet[ozet.adim.str.startswith("Bölgenin ilk yayımlanmış")].iloc[0]
    assert satir.adim.endswith("işaretlendi (silinmedi)")
    assert satir.elenen == 0 and satir.isaretlenen == int(isaretli)


def test_levant_1991_kaydi_korunur():
    df = kayitlar({"yil": 1991, "tarih": "1991-07"})
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 1
    assert temiz.ilk_kayit_bolgesi.iloc[0] == "Levant" and not temiz.ilk_kayittan_once.iloc[0]


@pytest.mark.parametrize("lat, lon, bolge, ilk_yil", [
    (35.3, 25.0, "Girit", 2015),
    (36.4, 28.2, "Güneydoğu Ege (Onikiadalar, Muğla–Aydın kıyısı)", 2008),   # Rodos
    (39.9, 25.1, "Orta, batı ve kuzey Ege", 2016),                           # Limni
    (36.6, 30.6, "Türkiye güney kıyısı", 2004),                              # Antalya
    (35.0, 33.5, "Kıbrıs", 2013),
    (32.0, 34.7, "Levant", 1991),
])
def test_isaret_dogru_bolgeye_gore(lat, lon, bolge, ilk_yil):
    df = kayitlar({"lat": lat, "lon": lon, "yil": 2010, "tarih": "2010"})
    temiz, _, _, _ = temizle_(df)
    assert temiz.ilk_kayit_bolgesi.iloc[0] == bolge
    assert temiz.ilk_kayit_yili.iloc[0] == ilk_yil
    assert bool(temiz.ilk_kayittan_once.iloc[0]) is (2010 < ilk_yil)


@pytest.mark.parametrize("lat, lon, bolge", [
    (36.5, 28.5, "Güneydoğu Ege (Onikiadalar, Muğla–Aydın kıyısı)"),  # Ege/Türkiye sınırı: ilk eşleşen
    (36.5, 28.51, "Türkiye güney kıyısı"),
    (35.0, 26.4, "Girit"),                                           # Girit/GD Ege sınırı
    (35.0, 26.41, "Güneydoğu Ege (Onikiadalar, Muğla–Aydın kıyısı)"),
    (35.8, 33.0, "Kıbrıs"),                                          # Kıbrıs kutusunun üst kenarı
    (36.0, 33.0, "Türkiye güney kıyısı"),                            # Levant'la çakışan yerde Türkiye önce
])
def test_kutu_sinirindaki_kayit_ilk_eslesen_bolgeye_duser(lat, lon, bolge):
    df = kayitlar({"lat": lat, "lon": lon})
    temiz, _, _, _ = temizle_(df)
    assert temiz.ilk_kayit_bolgesi.iloc[0] == bolge


def test_kaynaksiz_bolgede_kayit_isaretlenmez():
    df = kayitlar({"lat": 32.0, "lon": 25.0, "yil": 1995, "tarih": "1995"})  # Libya açıkları
    temiz, _, _, _ = temizle_(df)
    assert temiz.ilk_kayit_bolgesi.iloc[0] == "Libya / Mısır batısı"
    assert pd.isna(temiz.ilk_kayit_yili.iloc[0]) and not temiz.ilk_kayittan_once.iloc[0]


def test_her_bolgenin_kaynagi_var_ve_varsayim_yok():
    for ad, *_, ilk, kaynak in temizle.FIRST_RECORDS:
        assert kaynak.strip(), ad
        assert "varsay" not in kaynak.lower(), ad
        if ilk is None:
            assert kaynak.startswith("kaynaksız"), ad
        else:
            assert "s." in kaynak, ad                                       # sayfa numarası


def test_elle_inceleme_kaydi_isaretlenir_digeri_isaretlenmez():
    df = kayitlar({"kayit_id": "GBIF:1"}, {"kayit_id": "GBIF:2", "lat": 33.5},
                  {"kayit_id": "OBIS:x", "lat": 34.0, "kaynak": "OBIS"})
    elle = pd.DataFrame({"kayit_id": ["GBIF:1", "OBIS:x", "GBIF:999"],
                         "karar": ["hata", "konum_kaba", "hata"]})
    temiz, _, ozet, _ = temizle.clean(df, LATS, LONS, GRID, elle)
    assert len(temiz) == 3                                                  # silinmedi
    karar = dict(zip(temiz.kayit_id, temiz.elle_inceleme))
    assert karar == {"GBIF:1": "hata", "GBIF:2": "", "OBIS:x": "konum_kaba"}
    satir = ozet[ozet.adim.str.startswith("Elle inceleme")].iloc[0]
    assert satir.elenen == 0 and satir.isaretlenen == 2


def test_elle_inceleme_dosyasi_bilinmeyen_karari_reddeder(tmp_path):
    p = tmp_path / "elle.csv"
    p.write_text("kayit_id,karar,gerekce,tarih,kaynak_belge\nGBIF:1,belki,x,2026-11-12,y\n",
                 encoding="utf-8")
    with pytest.raises(ValueError):
        temizle.load_manual_review(p)


def test_repodaki_elle_inceleme_dosyasi_gecerli():
    el = temizle.load_manual_review(ROOT / "data" / "raw" / "elle_inceleme.csv")
    assert list(el.columns) == ["kayit_id", "karar", "gerekce", "tarih", "kaynak_belge"]
    assert set(el.loc[el.karar == "hata", "kayit_id"]) == {"GBIF:6249847605", "GBIF:6249851257"}
    assert el.tarih.str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()


# T-04 ----------------------------------------------------------------------------------
@pytest.mark.parametrize("lat, lon", [(42.0, 30.0), (35.0, 21.5), (29.5, 33.0), (35.0, 37.5)])
def test_calisma_alani_disi_elenir(lat, lon):
    temiz, _, ozet, _ = temizle_(kayitlar({"lat": lat, "lon": lon}))
    assert len(temiz) == 0
    assert ozet.set_index("adim").loc["Çalışma alanı dışı", "elenen"] == 1


# T-05 ----------------------------------------------------------------------------------
def test_yokluk_kaydi_ayri_dosyaya_alinir():
    df = kayitlar({"durum": "PRESENT"}, {"durum": "ABSENT", "lat": 34.0})
    temiz, yokluk, _, _ = temizle_(df)
    assert list(temiz.durum) == ["PRESENT"]
    assert list(yokluk.durum) == ["ABSENT"]


def test_ayni_ziyaretin_tekrar_sayimlari_birlesir():
    df = kayitlar(*[{"durum": "ABSENT"}] * 3, {"durum": "ABSENT", "tarih": "2020-07-17"})
    _, yokluk, _, _ = temizle_(df)
    assert sorted(yokluk.tekrar_sayisi) == [1, 3]


@pytest.mark.parametrize("bozuk", [
    {"lat": 39.0, "lon": 31.5},        # karanın ortasında
    {"lat": 42.0, "lon": 30.0},        # çalışma alanı dışında
    {"belirsizlik_m": 20_000},         # konum belirsizliği > 10 km
    {"lat": 0.0, "lon": 0.0},          # koordinat (0,0)
    {"lat": 33.0, "lon": 33.0},        # enlem = boylam
])
def test_yokluk_kaydi_da_konum_adimlarindan_gecer(bozuk):
    df = kayitlar({"durum": "ABSENT"}, {"durum": "ABSENT", "tarih": "2020-07-17", **bozuk})
    _, yokluk, _, yokluk_ozet = temizle_(df)
    assert list(yokluk.tarih) == ["2020-07-16"]
    assert yokluk_ozet.elenen.sum() == 1
    assert yokluk_ozet.kalan.iloc[-1] == 1


# T-06 ----------------------------------------------------------------------------------
def test_yili_eksik_kayit_elenir():
    temiz, _, _, _ = temizle_(kayitlar({"yil": np.nan, "tarih": ""}))
    assert len(temiz) == 0


@pytest.mark.parametrize("lat, lon", [(np.nan, 34.5), (33.0, np.nan), (0.0, 0.0)])
def test_koordinati_eksik_veya_sifir_elenir(lat, lon):
    temiz, _, _, _ = temizle_(kayitlar({"lat": lat, "lon": lon}))
    assert len(temiz) == 0


def test_enlem_boylama_esitse_elenir():
    temiz, _, ozet, _ = temizle_(kayitlar({"lat": 33.0, "lon": 33.0}))
    assert len(temiz) == 0
    assert ozet.set_index("adim").loc["Enlem = boylam (veri girişi hatası)", "elenen"] == 1


# T-07 ----------------------------------------------------------------------------------
@pytest.mark.parametrize("belirsizlik, kalir", [(10_000, True), (10_001, False), (np.nan, True)])
def test_konum_belirsizligi_esigi(belirsizlik, kalir):
    temiz, _, _, _ = temizle_(kayitlar({"belirsizlik_m": belirsizlik}))
    assert (len(temiz) == 1) is kalir


# T-08 ----------------------------------------------------------------------------------
def test_tarih_bicimi_sadelesir():
    s = pd.Series(["2020-07-16T10:14:21", "2020-07-01/2020-07-31", "2020-07", "2020", "abc", None])
    assert list(temizle.clean_date(s)) == ["2020-07-16", "2020-07-01", "2020-07", "2020", "", ""]


def test_ozet_tablosu_tutarli():
    df = kayitlar({}, {"durum": "ABSENT"}, {"yil": np.nan, "tarih": ""}, {"lat": 39.0, "lon": 31.5},
                  {"tarih": "2020", "lat": 33.001})
    temiz, _, ozet, _ = temizle_(df)
    assert ozet.kalan.iloc[0] == len(df)
    assert (ozet.kalan.shift(1).iloc[1:] - ozet.elenen.iloc[1:] == ozet.kalan.iloc[1:]).all()
    assert ozet.kalan.iloc[-1] == len(temiz) == 1


# T-09 (#7: literatür kayıtları hatta) --------------------------------------------------
LIT_SUTUNLAR = ("kayit_id,liste_no,kaynak_kunye,yayindaki_yer,yer_adi,lat,lon,tarih,belirsizlik_m,"
                "derinlik_min_m,derinlik_max_m,birey_sayisi,konumlama,bildirilen_tur,"
                "volitans_bildirimi,not\n")


def test_literatur_kayitlari_ortak_bicime_cevrilir(tmp_path):
    f = tmp_path / "lit.csv"
    f.write_text(LIT_SUTUNLAR
                 + "LIT-001,1,K,s.2,Kaleköy,36.28,35.77,2014-04-13,1000,25,25,1,"
                   "yayindaki_koordinat,Pterois miles,FALSE,n\n"
                 + "LIT-002,4,K,s.2,Antalya,36.78,31.2,2016-10,50,,,1,"
                   "yer_adindan,Pterois volitans,TRUE,n\n"
                 + "LIT-003,8,K,s.1,Körfez,36.7,35.95,,30000,,,179,"
                   "yer_adindan,Pterois miles,FALSE,n\n", encoding="utf-8")
    lit = temizle.load_literature(f)
    assert list(lit.kaynak.unique()) == ["LITERATUR"]
    assert list(lit.veri_seti) == ["literatur#1", "literatur#4", "literatur#8"]
    assert list(lit.tarih) == ["2014-04-13", "2016-10", ""]
    assert lit.yil.iloc[0] == 2014 and lit.yil.iloc[1] == 2016 and np.isnan(lit.yil.iloc[2])
    assert (lit.kayit_turu == "MATERIAL_CITATION").all() and (lit.durum == "PRESENT").all()
    assert pd.isna(lit.sorunlar.iloc[0])
    assert lit.sorunlar.iloc[1] == "PTEROIS_VOLITANS_BILDIRIMI;KONUM_YER_ADINDAN"


def test_veri_tabaninda_da_olan_literatur_kaydi_kopya_sayilir():
    # Aynı gözlem hem GBIF'te hem yayında: GBIF'teki tutulur, literatür kaydı elenir
    df = kayitlar({"kaynak": "LITERATUR", "veri_seti": "literatur#1", "lat": 33.001},
                  {"kaynak": "GBIF"})
    temiz, _, ozet, _ = temizle_(df)
    assert list(temiz.kaynak) == ["GBIF"]
    kopya = ozet[ozet.adim.str.startswith("Tekrar eden kayıt")].iloc[0]
    assert kopya.elenen_LITERATUR == 1 and kopya.elenen_GBIF == 0


def test_literatur_kaydi_daha_hassas_tarihliyse_tutulur():
    # Yayında gün var, veri tabanında yalnız yıl: daha hassas olan (literatür) kalır
    df = kayitlar({"kaynak": "LITERATUR", "veri_seti": "literatur#1"},
                  {"kaynak": "OBIS", "tarih": "2020"})
    temiz, _, _, _ = temizle_(df)
    assert list(temiz.kaynak) == ["LITERATUR"]


def test_hassas_tarihle_tutulan_literatur_kaydi_veri_tabaninda_esi_var_sayilir():
    # #39 B13: literatür kaydı kopya adımında tutulsa da eşi veri tabanında vardı → H-1'e sayılmaz
    df = kayitlar({"kaynak": "LITERATUR", "veri_seti": "literatur#1"},
                  {"kaynak": "GBIF", "tarih": "2020"},
                  {"kaynak": "LITERATUR", "veri_seti": "literatur#2", "lat": 35.0, "lon": 30.0})
    temiz, _, ozet, _ = temizle_(df)
    lit = temiz[temiz.kaynak == "LITERATUR"].set_index("veri_seti")
    assert len(temiz) == 2 and list(temiz.kaynak) == ["LITERATUR", "LITERATUR"]
    assert lit.veritabaninda_esi["literatur#1"] and not lit.veritabaninda_esi["literatur#2"]
    assert not temiz[temiz.kaynak != "LITERATUR"].veritabaninda_esi.any()
    isaret = ozet[ozet.adim.str.contains("H-1'e sayılmaz")].iloc[0]
    assert isaret.isaretlenen == 1 and isaret.elenen == 0


def test_elle_eslestirilen_literatur_kaydi_veri_tabaninda_esi_var_sayilir():
    # #39: eşi kuralın eşiğinin (5 km) ötesinde ama elle bulunmuş kayıt H-1'e sayılmaz, silinmez
    df = kayitlar({"kaynak": "LITERATUR", "veri_seti": "literatur#1", "esi_elle": "GBIF:1"},
                  {"kaynak": "LITERATUR", "veri_seti": "literatur#2", "lat": 35.0, "lon": 30.0,
                   "esi_elle": np.nan},
                  {"kaynak": "GBIF", "lat": 33.1, "tarih": "2020"})
    temiz, _, _, _ = temizle_(df)
    lit = temiz[temiz.kaynak == "LITERATUR"].set_index("veri_seti")
    assert len(temiz) == 3 and "esi_elle" not in temiz
    assert lit.veritabaninda_esi["literatur#1"] and not lit.veritabaninda_esi["literatur#2"]


@pytest.mark.parametrize("dahil, kalan", [(True, 2), (False, 1)])
def test_volitans_bildirimi_karara_gore_elenir(monkeypatch, dahil, kalan):
    monkeypatch.setattr(temizle, "LITERATUR_VOLITANS_DAHIL", dahil)
    df = kayitlar({"kaynak": "LITERATUR", "sorunlar": "PTEROIS_VOLITANS_BILDIRIMI"},
                  {"kaynak": "LITERATUR", "lat": 34.0})
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == kalan


def test_ozet_kaynak_bazinda_satir_verir():
    df = kayitlar({}, {"kaynak": "OBIS", "lat": 34.0},
                  {"kaynak": "LITERATUR", "lat": 35.0}, {"kaynak": "LITERATUR", "yil": np.nan, "tarih": ""})
    _, _, ozet, _ = temizle_(df)
    uzun = temizle.uzun_ozet(ozet)
    assert list(uzun.columns) == ["kaynak", "adim", "elenen", "kalan", "isaretlenen"]
    assert list(uzun.kaynak.unique()) == ["TOPLAM", "GBIF", "OBIS", "LITERATUR"]
    lit = uzun[uzun.kaynak == "LITERATUR"].set_index("adim")
    assert lit.kalan.iloc[0] == 2 and lit.loc["Yılı eksik", "elenen"] == 1 and lit.kalan.iloc[-1] == 1
    # Her adımda kaynakların toplamı TOPLAM satırına eşit
    s = ["elenen", "kalan", "isaretlenen"]
    genis = uzun[uzun.kaynak != "TOPLAM"].groupby("adim", sort=False)[s].sum()
    toplam = uzun[uzun.kaynak == "TOPLAM"].set_index("adim")[s]
    assert (genis.loc[toplam.index] == toplam).all().all()


# T-10 (#38 madde 1: veri tabanlarında zaten olan literatür kaydı) ------------------------------------
def test_literatur_kaydi_birkac_km_otedeki_ayni_gunlu_kayitla_kopya():
    # Kaleköy 2014 örneği: yayın ve GBIF aynı günü ~2,6 km farklı koordinatla veriyor
    df = kayitlar({"kaynak": "LITERATUR", "veri_seti": "literatur#1", "belirsizlik_m": 1000},
                  {"kaynak": "GBIF", "lat": 33.024})
    temiz, _, ozet, _ = temizle_(df)
    assert list(temiz.kaynak) == ["GBIF"]
    adim = ozet[ozet.adim.str.startswith("Literatür kaydı GBIF/OBIS'te zaten var")].iloc[0]
    assert adim.elenen == 1 and adim.elenen_LITERATUR == 1


def test_yer_adindan_konumlanan_kayit_belirsizligi_icindeki_yillik_kayitlarla_kopya():
    # Literatürde ay, ORMEF'te yalnız yıl; iki ORMEF kaydı ~6 ve ~8 km'de, belirsizlik 10 km.
    # Literatür kaydı elenir, iki veri tabanı kaydı da kalır (biri ötekini silmez)
    df = kayitlar({"kaynak": "LITERATUR", "tarih": "2020-07", "belirsizlik_m": 10_000},
                  {"kaynak": "GBIF", "tarih": "2020", "lat": 33.054},
                  {"kaynak": "GBIF", "tarih": "2020", "lat": 33.072})
    temiz, _, _, _ = temizle_(df)
    assert list(temiz.kaynak) == ["GBIF", "GBIF"]


def test_literatur_kaydi_esigin_otesindeki_kayitla_kopya_degil():
    df = kayitlar({"kaynak": "LITERATUR", "belirsizlik_m": 1000},
                  {"kaynak": "GBIF", "lat": 33.06})  # ~6,7 km > 5 km
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 2


def test_veri_tabani_kayitlari_arasinda_esik_hala_500_m():
    # Geniş eşik yalnız literatür kayıtları için; GBIF ve OBIS kaydı 3 km arayla ayrı kalır
    df = kayitlar({"kaynak": "GBIF"}, {"kaynak": "OBIS", "veri_seti": "o", "lat": 33.027})
    temiz, _, _, _ = temizle_(df)
    assert len(temiz) == 2
