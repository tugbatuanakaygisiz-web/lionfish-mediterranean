"""scripts/ek_degiskenler.py: hücreye bağlama ve eksik hücre doldurma (#18 §3). İnternete çıkmaz."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

_spec = importlib.util.spec_from_file_location(
    "ek_degiskenler", Path(__file__).resolve().parents[1] / "scripts" / "ek_degiskenler.py")
ek = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ek)


def test_hucreye_bagla_ortanca_ve_dolgu():
    sea = pd.DataFrame({"cell": [0, 1, 2], "lat": [35.0, 35.25, 38.0], "lon": [25.0, 25.0, 25.0]})
    nok = pd.DataFrame({"lat": [35.01, 35.02, 34.99, 35.26], "lon": [25.0, 25.01, 25.0, 25.0],
                        "v": [1.0, 2.0, 9.0, 5.0]})
    out = ek.hucreye_bagla(sea, nok, "v").set_index("cell")
    assert out.loc[0, "v"] == 2.0  # 1, 2, 9'un ortancası
    assert out.loc[1, "v"] == 5.0 and out.loc[1, "v_dolduruldu"] == 0
    assert out.loc[2, "v_dolduruldu"] == 1 and out.loc[2, "v"] == 5.0  # en yakın değerli hücre (1)
    assert out.loc[2, "v_dolgu_km"] > 290
