"""scripts/simulasyon.py: harita verisi depodakiyle aynı, eksiksiz ve kişi bilgisi içermiyor."""
import importlib.util
import json
import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("simulasyon", ROOT / "scripts" / "simulasyon.py")
sim = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sim)
_spec2 = importlib.util.spec_from_file_location("simulasyon_indir", ROOT / "scripts" / "simulasyon_indir.py")
indir = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(indir)


@pytest.fixture(scope="module")
def js():
    return sim.uret()


def test_depodaki_dosyayla_ayni(js):
    assert js == sim.CIKTI.read_text(encoding="utf-8").replace("\r\n", "\n")


def test_icerik(js):
    v = json.loads(js.removeprefix("const VERI = ").removesuffix(";\n"))
    assert len(v["kayit"]) == len(sim.analiz_kayitlari())
    assert {k[4] for k in v["kayit"]} == {"G", "O", "L"}
    assert all(len(k) == 7 for k in v["kayit"])  # enlem, boylam, yıl, tarih, kaynak, dip, yanılma payı (m)
    assert "recordedBy" not in js and "GBIF:" not in js


@pytest.mark.parametrize("notu, beklenen", [
    ("Dalgıç fotoğrafı, kayalık dip, su 14,3 °C", "kayalık"), ("Dalışla gözlem, kumlu dip.", "kumlu"),
    ("Yapay resif alanında", None), (float("nan"), None)])
def test_yayin_dip_turu(notu, beklenen):
    assert sim.dip_turu(notu) == beklenen


def test_fotograflar_izinli(js):
    v = json.loads(js.removeprefix("const VERI = ").removesuffix(";\n"))
    assert v["foto"]
    for no, liste in v["foto"].items():
        assert v["kayit"][int(no)][4] == "G"
        for adres, ceken, lisans, kayit_no in liste:
            assert adres.startswith("https://") and ceken and kayit_no.isdigit()
            assert lisans.startswith(("CC BY", "CC0"))


def test_gbif_ayiklama():
    assert [indir.dip_turu(x) for x in ("Rocky substrates", "Marine caves", "Mobile substrates", "Marine", None)] == [
        "kayalık", "mağara", "kum ya da çamur", "", ""]
    cc = "http://creativecommons.org/licenses/by-nc/4.0/"
    foto = {"type": "StillImage", "identifier": "http://a.org/1.jpg", "license": cc, "rightsHolder": "A"}
    kayit = {"media": [foto, {**foto, "license": "All rights reserved"}, {**foto, "rightsHolder": ""}, {**foto, "type": "Sound"}]}
    assert indir.fotograflar(kayit) == [("https://a.org/1.jpg", "A", "CC BY-NC 4.0")]


def test_ekran_goruntuleri_yok(js):
    ayik = sim.pd.read_csv(sim.DATA / "foto_ayiklama.csv")
    assert set(ayik.neden) == {"ekran", "etik", "secilmiyor"} and ayik.foto.is_unique
    assert not [f for f in ayik.foto[ayik.neden.isin(sim.CIKARILAN)] if f in js]


def test_temsili_fotograflar_degistirilebilir():
    """Yüzgeçleri hareketlendirilen fotoğrafların lisansı değiştirmeye izin vermeli; künye GBIF kaydıyla aynı olmalı."""
    kod = (ROOT / "simulasyon" / "canli.js").read_text(encoding="utf-8")
    bulunan = re.findall(r'INAT \+ "(\d+)/medium\.jpg", "(.+?)", "(.+?)", "(\d+)"', kod)
    ek = sim.pd.read_csv(sim.DATA / "raw" / "gbif_foto_dip.csv", dtype=str)
    assert len(bulunan) == kod.count("yuzgec: [[") == 5
    for foto, ceken, lisans, no in bulunan:
        assert lisans in {"CC BY 4.0", "CC0 1.0"}
        satir = ek[ek.foto.str.contains(f"/photos/{foto}/", na=False)].iloc[0]
        assert (satir.kayit_id, satir.ceken, satir.lisans) == (f"GBIF:{no}", ceken, lisans)


def test_manzara_fotograflari_kunyeli():
    kod = (ROOT / "simulasyon" / "canli.js").read_text(encoding="utf-8")
    bolum = kod.split("const MANZARA = [")[1].split("\n];")[0]
    bulunan = re.findall(r'f: \[INAT \+ "\d+/large\.jpe?g", ".+?", "(.+?)", "\d+"\], ne: ".+?"', bolum)
    assert len(bulunan) == bolum.count("{ f:") == 8
    assert set(bulunan) <= {"CC BY 4.0", "CC0 1.0"}


def test_puan_ve_nedenler(js):
    v = json.loads(js.removeprefix("const VERI = ").rstrip(";\n"))
    h = pd.read_csv(ROOT / "data" / "senaryo_hucre.csv")
    n = pd.read_csv(ROOT / "data" / "simulasyon_neden.csv")
    assert len(v["hucre"]) == len(n) == len(h) == 351
    assert [x[3] for x in v["hucre"]] == [round(100 * u) for u in h.orman_uygunluk_bugun]
    toplam = n.filter(like="katki_").sum(axis=1) + n.taban
    fark = (n.assign(t=toplam).merge(h, on=["lat", "lon"]).eval("t - orman_uygunluk_bugun")).abs()
    assert fark.mean() < 0.03 and fark.max() < 0.1  # nedenler gerçekten bu puanı açıklıyor
    kod = (ROOT / "simulasyon" / "uygulama.js").read_text(encoding="utf-8")
    assert len(re.findall(r'^  (?:D\()?\["(?:Kışı|Yazı|Sığ|Suyu|Suda)', kod, re.M)) == len(sim.NEDEN) == 5


def test_shapley_toplami_tahmine_esit():
    import numpy as np
    from simulasyon_puan import shapley
    rng = np.random.default_rng(0)
    X, ref = rng.random((4, 3)), rng.random((7, 3))
    f = lambda Z: Z[:, 0] * Z[:, 1] + 2 * Z[:, 2]
    phi, taban = shapley(f, X, ref)
    assert np.allclose(phi.sum(axis=1) + taban, f(X))
    assert np.allclose(phi[:, 2], 2 * (X[:, 2] - ref[:, 2].mean()))


def test_secilebilir_baliklar():
    kod = (ROOT / "simulasyon" / "canli.js").read_text(encoding="utf-8")
    n = kod.count("yuzgec: [[")
    for ad in ("balik", "imlec"):
        assert len(list((ROOT / "simulasyon").glob(f"{ad}*.png"))) == n == 5
        assert all((ROOT / "simulasyon" / f"{ad}{i}.png").exists() for i in range(n))


def test_isinma_surgusu(js):
    """Sürgünün 0, +0,5 ve +1,0 adımları senaryo sonuçlarının (#20) aynısı; 0 adımı haritadaki puan."""
    v = json.loads(js.removeprefix("const VERI = ").rstrip(";\n"))
    h = pd.read_csv(ROOT / "data" / "senaryo_hucre.csv")
    assert all(len(d) == 9 for x in v["hucre"] for d in x[7:10])
    assert [x[7][4] for x in v["hucre"]] == [x[3] for x in v["hucre"]]
    for i, ik in ((4, "bugun"), (6, "isinma_05"), (8, "isinma_10")):
        assert [x[8][i] for x in v["hucre"]] == h["orman_uygun_" + ik].tolist()
        assert max(abs(x[7][i] - 100 * u) for x, u in zip(v["hucre"], h["orman_uygunluk_" + ik])) <= 0.51
    kod = (ROOT / "simulasyon" / "index.html").read_text(encoding="utf-8")
    assert 'id="isi" type="range" min="-1" max="1" step="0.25"' in kod


def test_yayilim_verisi(js):
    v = json.loads(js.removeprefix("const VERI = ").rstrip(";\n"))
    s = json.loads((ROOT / "data" / "simulasyon_yayilim.json").read_text(encoding="utf-8"))
    g, m, b = zip(*(x[10] for x in v["hucre"]))
    assert sum(b) == s["bakilan"] and sum(y > 0 for y in g) == s["gercek_2025"]
    assert all(bb for y, bb in zip(g, b) if y)  # kaydı olan yer bakılmış sayılır
    assert sum(1 for y, bb in zip(m, b) if y and bb) == s["yontemler"]["model"]["dolu_2025"]
    for x in v["hucre"]:
        assert len(x[11]) == 9 and all(y == 0 or 2025 <= y <= 2035 for y in x[11])
        assert (x[10][0] > 0) == (x[11][0] == 2025)
    assert v["sinama"] == [round(s["yontemler"]["model"]["dogru_2025_yuzde"]), round(s["hepsi_dolu_2025_yuzde"])]


def test_yayilma_kurali():
    import numpy as np
    from simulasyon_yayilim import ilk_yil, yay
    D = np.array([[0, 10, 1e6], [10, 0, 1e6], [1e6, 1e6, 0]], float)
    bas = np.array([True, False, False])
    P = yay(bas, D, np.ones(3), 5.0, 50, 4)
    assert (np.diff(P, axis=0) >= 0).all() and P[-1][1] > 0.99 and P[-1][2] == 0  # yakına geçer, uzağa geçmez, boşalmaz
    assert yay(bas, D, np.array([1, 0, 1.0]), 5.0, 50, 4)[-1][1] == 0  # uygun olmayan yere yerleşmez
    assert ilk_yil(np.array([[0.1, 0.6], [0.5, 0.9]]), 2013).tolist() == [2014, 2013]


def test_av_turleri(js):
    import pandas as pd
    v = json.loads(js.removeprefix("const VERI = ").rstrip(";\n"))
    k = pd.read_csv(ROOT / "data" / "simulasyon_yerli_kayit.csv")
    assert k.kayit_id.is_unique  # örneklemden değil, kayıtların kendisinden sayılır
    k = k.tur.value_counts()
    toplam = [sum(x[3] for x in v["av_kayit"] if x[2] == i) for i in range(len(v["av"]))]
    assert toplam == [k[a[1]] for a in v["av"]]
    assert all(kaynak and kanit for _, _, kaynak, kanit in v["av"])  # kaynağı olmayan tür listeye giremez
    assert all(len(x[12]) == len(v["av"]) for x in v["hucre"])
    assert all(sum(x[12][i] for x in v["hucre"]) <= toplam[i] for i in range(len(toplam)))


def test_klavyeyle_yer_secme():
    """Harita klavyeyle de kullanılır: Enter ortadaki yeri açar, nişangâh ve sesli duyuru var, şehir adları düğme sanılmaz."""
    js = (ROOT / "simulasyon" / "uygulama.js").read_text(encoding="utf-8")
    html = (ROOT / "simulasyon" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "simulasyon" / "stil.css").read_text(encoding="utf-8")
    assert 'harita.on("click", (e) => { yerSec(e.point, e.lngLat, 4); });' in js  # fare eskisi gibi
    assert 'e.key !== "Enter"' in js and '"Map.Title": D(' in js
    assert 'el.setAttribute("aria-hidden", "true")' in js
    assert 'id="nisan"' in html and 'id="duyuru" class="gizli" aria-live="polite"' in html
    assert "body:has(.maplibregl-canvas:focus-visible) #nisan{display:block}" in css


KIBRIS_JS = """
const EN = process.argv.at(-1) === "en", D = (tr, en) => (EN ? en : tr);
%s
const f = (hab, comp) => ({ features: [{ properties: { hab_type: hab, comp } }] });
console.log(JSON.stringify({
  ici: kibrista(34.96, 34.08), kuzey: kibrista(35.3, 33.3), girit: kibrista(35.3, 25.0),
  kaya: kibrisZeminYaz(f("1170", "1")), karisik: kibrisZeminYaz(f("1170", "0.3")),
  cayir: kibrisZeminYaz(f("1120", "1")), yok: kibrisZeminYaz(f("Na", "1")), diger: kibrisZeminYaz(f("1160", "1")),
  bos: kibrisZeminYaz({ features: [] }), bozuk: kibrisZeminYaz(null),
  adres: kibrisAdres(34.96, 34.08),
}));
"""


def _kibris(dil):
    """Kıbrıs zemin haritası satırının saf kısmı node ile çalıştırılır (sunucuya gidilmez)."""
    import shutil
    import subprocess
    if not shutil.which("node"):
        pytest.skip("node yok")
    kod = (ROOT / "simulasyon" / "uygulama.js").read_text(encoding="utf-8")
    blok = re.search(r"KIBRIS-ZEMIN-BAS.*?\*/\n(.*?)/\* KIBRIS-ZEMIN-SON", kod, re.S).group(1)
    c = subprocess.run(["node", "-e", KIBRIS_JS % blok, "--", dil], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(c.stdout)


def test_kibris_zemin_haritasi():
    """Satır yalnız haritanın kapsadığı kutuda çıkar; sınıf adları iki dilde; haritada olmayan yer ve bozuk yanıt hata vermez."""
    tr, en = _kibris("tr"), _kibris("en")
    assert tr["ici"] and not tr["kuzey"] and not tr["girit"]
    assert tr["kaya"] == "kayalık resif" and en["kaya"] == "rocky reef"
    assert tr["karisik"] == "kayalık resif, karedeki payı yaklaşık %30" and en["karisik"] == "rocky reef, about 30% of the cell"
    assert "Posidonia" in tr["cayir"] and "seagrass" in en["cayir"]
    assert "değil" in tr["yok"] and "not one of" in en["yok"]
    assert "1160" in tr["diger"] and "1160" in en["diger"]
    assert tr["bos"] == tr["bozuk"] == "bu noktada harita yok" and en["bos"] == "not mapped at this point"
    assert "layers=cy005001" in tr["adres"] and "info_format=application/json" in tr["adres"]
    kod = (ROOT / "simulasyon" / "uygulama.js").read_text(encoding="utf-8")
    assert "yalnız Kıbrıs'ın güney ve batı kıyılarını" in kod and "only the southern and western coasts of Cyprus" in kod
    assert "CC-BY 4.0" in kod
