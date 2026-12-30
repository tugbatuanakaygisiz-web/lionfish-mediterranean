"""Betikler `python scripts/0X.py` ile çalışır ve `ayarlar` modülünü yanındaki klasörden alır;
testler betikleri dosya yoluyla yüklediği için aynı klasörü içe aktarma yoluna ekleriz."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
