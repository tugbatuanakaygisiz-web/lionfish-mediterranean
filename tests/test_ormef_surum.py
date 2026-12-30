"""scripts/ormef_surum.py: ORMEF'in iki sürümünü eşleştirme kuralı (#82). İnternete çıkmaz."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ormef_surum", ROOT / "scripts" / "ormef_surum.py")
os_ = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(os_)
_spec = importlib.util.spec_from_file_location("temizle", ROOT / "scripts" / "03_temizle.py")
temizle = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(temizle)


def _ham(gbif, obis):
    g = pd.DataFrame([dict(key=i, datasetKey=os_.ORMEF_GBIF, decimalLatitude=la, decimalLongitude=lo,
                           eventDate=t, year=int(t[:4])) for i, (la, lo, t) in enumerate(gbif)])
    o = pd.DataFrame([dict(id=f"o{i}", dataset_id=os_.ORMEF_OBIS, decimalLatitude=la, decimalLongitude=lo,
                           eventDate=t, date_year=int(t[:4])) for i, (la, lo, t) in enumerate(obis)])
    return os_.ormef_satirlari(g, o)


def test_ayni_tarih_once_sonra_yil_farki_sonra_esisiz():
    g, o = _ham([(35.0, 30.0, "2018-07-01"), (35.0, 30.0, "2019-08-10"), (36.0, 31.0, "2017"),
                 (34.0, 33.0, "2016")],
                [(35.00004, 30.0, "2018-07-01"), (35.0, 30.0, "2020-08-10"), (35.0, 30.0, "2021-01-01"),
                 (36.0, 31.0, "2020")])
    es = os_.eslestir(g, o)
    assert es.yil_farki.tolist()[:2] == [0, 1]            # aynı gözlem; bir yıl kaymış (gün-ay aynı)
    assert es.obis_kayit_id[1] == "OBIS:o1"                # 2021-01-01 değil, gün-ayı aynı olan
    assert es.obis_kayit_id[2] == "" and es.obis_kayit_id[3] == ""   # 3 yıl fark: eşlenmez; yer yok


def test_bir_obis_satiri_iki_kez_eslenmez():
    g, o = _ham([(35.0, 30.0, "2018"), (35.0, 30.0, "2018")], [(35.0, 30.0, "2019")])
    assert os_.eslestir(g, o).obis_kayit_id.tolist() == ["OBIS:o0", ""]


def test_kimlikler_iki_programda_ayni():
    assert temizle.ORMEF_GBIF == os_.ORMEF_GBIF
