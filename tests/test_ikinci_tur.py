"""scripts/ikinci_tur.py (#25): ikinci tür küçük testi. Eldeki hedef-grup dosyalarıyla çalışır, internete çıkmaz."""
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ikinci_tur", ROOT / "scripts" / "ikinci_tur.py")
it = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(it)

TUR = "Lagocephalus sceleratus"


def test_tur_yoksa_anlasilir_hata():
    with pytest.raises(ValueError, match="hedef-grup dosyalarında yok.*Benzer adlar"):
        it.ham_kayitlar("Lagocephalus")


def test_tur_adi_tam_eslesmeli():
    df = pd.DataFrame({"tur": [TUR, f"{TUR} (Gmelin, 1789)", "Lagocephalus", f" {TUR} "]})
    assert list(it.tur_sec(df, TUR, "x.csv").index) == [0, 3]


def test_baska_tur_karisirsa_hata():
    with pytest.raises(ValueError, match="başka tür karışmış.*Pterois miles"):
        it.tur_denetimi(pd.DataFrame({"tur": [TUR, "Pterois miles"]}), TUR)


def test_ozet_degisikligi_yakalar(tmp_path):
    (tmp_path / "a.csv").write_text("1")
    once = it.ozetler(tmp_path, tmp_path / "cikti")
    (tmp_path / "a.csv").write_text("2")
    assert once != it.ozetler(tmp_path, tmp_path / "cikti")


@pytest.fixture(scope="module")
def sonuc(tmp_path_factory):
    cikti = tmp_path_factory.mktemp("ikinci_tur")
    ilk = list(it.temizle.FIRST_RECORDS)
    temiz, ozet, kontrol, n = it.calistir(TUR, cikti=cikti)  # data/ değişirse kendisi hata verir
    assert it.temizle.FIRST_RECORDS == ilk  # geçici değişiklik geri alındı
    return cikti / it.klasor_adi(TUR), temiz, ozet, kontrol, n


def test_yalniz_istenen_tur_ve_yillar(sonuc):
    _, temiz, _, _, _ = sonuc
    assert set(temiz.tur) == {TUR}
    assert temiz.yil.between(2016, 2025).all()
    assert not {"ilk_kayittan_once", "elle_inceleme", "veritabaninda_esi"} & set(temiz.columns)


def test_ozet_tutarli(sonuc):
    _, temiz, ozet, _, _ = sonuc
    top = ozet[ozet.kaynak == "TOPLAM"].reset_index(drop=True)
    ham = pd.read_csv(it.RAW / "hedef_grup_gbif.csv").tur.eq(TUR).sum() + \
        pd.read_csv(it.RAW / "hedef_grup_obis.csv").tur.eq(TUR).sum()
    assert top.kalan[0] == ham
    assert top.kalan.iloc[-1] == len(temiz) == ham - top.elenen.sum()
    assert not top.adim.str.contains("volitans|Literatür|ilk yayımlanmış|Elle inceleme").any()
    for k in ("GBIF", "OBIS"):
        assert ozet[ozet.kaynak == k].kalan.iloc[-1] == (temiz.kaynak == k).sum()


def test_kontrol_ornegi(sonuc):
    _, temiz, _, kontrol, _ = sonuc
    assert len(kontrol) == 30 and kontrol.kayit_id.is_unique
    assert (kontrol.durum == "temiz").sum() == 20
    assert set(kontrol[kontrol.durum == "temiz"].kayit_id) <= set(temiz.kayit_id)
    assert not set(kontrol[kontrol.durum == "silindi"].kayit_id) & set(temiz.kayit_id)
    assert kontrol[kontrol.durum == "silindi"].neden.str.len().gt(0).all()


def test_depodaki_ciktilarla_ayni(sonuc):
    """Tekrar üretilen dosyalar depodaki data/ikinci_tur/ ile aynı (tohum 0; satır sonları hariç)."""
    klasor = sonuc[0]
    for ad in ("temiz_kayitlar.csv", "temizleme_ozeti.csv", "kontrol_ornegi.csv"):
        yeni = (klasor / ad).read_text(encoding="utf-8").replace("\r\n", "\n")
        assert yeni == (it.CIKTI / it.klasor_adi(TUR) / ad).read_text(encoding="utf-8").replace("\r\n", "\n"), ad


def test_ormef_eski_surumu_atilir(tmp_path):
    """ORMEF'in GBIF'teki eski sürümü (#82) atılır. Eldeki dosyalarda bu sürüm yok; bu yüzden yapay kopyayla."""
    g = pd.read_csv(it.RAW / "hedef_grup_gbif.csv", dtype={"gozlemci_ozet": str})
    o = pd.read_csv(it.RAW / "hedef_grup_obis.csv", dtype={"gozlemci_ozet": str})
    g = g[g.tur == TUR].head(3).copy()
    g.loc[g.index[0], "veri_seti"] = it.temizle.ORMEF_GBIF
    g.to_csv(tmp_path / "g.csv", index=False)
    o[o.tur == TUR].head(2).to_csv(tmp_path / "o.csv", index=False)
    df = it.ham_kayitlar(TUR, tmp_path / "g.csv", tmp_path / "o.csv")
    assert len(df) == 4 and g.kayit_id.iloc[0] not in set(df.kayit_id)


def test_ozel_adim_kayit_silerse_durur(monkeypatch):
    """Aslan balığına özel bir adım bu türde kayıt silerse betik sessizce geçmez."""
    lats, lons, grid = it.temizle.land_mask()
    df = it.ham_kayitlar(TUR)
    df.loc[df.index[0], "sorunlar"] = "PTEROIS_VOLITANS_BILDIRIMI"
    monkeypatch.setattr(it.temizle, "LITERATUR_VOLITANS_DAHIL", False)
    with pytest.raises(RuntimeError, match="özel bir adım"):
        it.temizle_tur(df, lats, lons, grid)
