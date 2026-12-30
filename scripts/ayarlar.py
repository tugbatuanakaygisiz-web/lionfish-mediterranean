"""Dört programın ortak ayarları: çalışma alanı sınırları ve klasör yolları.

Programlar `python scripts/0X_....py` ile çalıştığı için bu dosyayı doğrudan `from ayarlar import ...`
ile alır. Çalışma alanı değişirse yalnız burası değişir.
"""
from pathlib import Path

# Doğu Akdeniz: Ege, Levant, Libya-Mısır kıyıları ve Girit çevresi (WGS84, ondalık derece)
LON_MIN, LON_MAX = 22.0, 37.0
LAT_MIN, LAT_MAX = 30.0, 41.0

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
FIG = ROOT / "sekiller"
