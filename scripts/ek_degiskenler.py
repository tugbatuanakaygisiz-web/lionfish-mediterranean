"""İkinci model denemesinin yeni değişkenleri (#18, docs/analiz-model.md §3): tuzluluk ve klorofil.

Kaynaklar (giriş gerekmez):
- Tuzluluk: NOAA NCEI World Ocean Atlas 2023, 2015–2022 (B5C2), yıllık, 0,25°, yüzey (s_an, 0 m).
  811 MB'lık dosya repoya girmez (`--woa <yol>` ile verilir ya da önbellek klasörüne iner);
  yalnız çalışma alanının yüzey kesiti data/raw/tuzluluk.csv'de saklanır.
- Klorofil: ESA OC-CCI v6.0 aylık (~4 km), NOAA PIFSC OceanWatch ERDDAP `esa-cci-chla-monthly-v6-0`,
  2016-01 – 2025-12. Pikselde aylık log10 değerlerinin ortalaması data/raw/klorofil.csv'de saklanır.
Hücreye bağlama: 04_analiz.py nearest_cell (kayıtlar ve ETOPO ile aynı kural); hücre değeri = toplama
alanındaki geçerli noktaların ortancası; noktası olmayan hücre en yakın değerli hücrenin değerini alır.
Çıktı: data/ek_degiskenler.csv (bütün SST'li deniz hücreleri).
"""
import importlib.util
import io
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from scipy.io import netcdf_file
from scipy.spatial import cKDTree

from ayarlar import DATA, LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, RAW

_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("analiz", _HERE / "04_analiz.py")
analiz = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analiz)

WOA_URL = "https://www.ncei.noaa.gov/data/oceans/woa/WOA23/DATA/salinity/netcdf/B5C2/0.25/woa23_B5C2_s00_04.nc"
ERDDAP = "https://oceanwatch.pifsc.noaa.gov/erddap/griddap/esa-cci-chla-monthly-v6-0.nc"
KLOROFIL_YILLAR = analiz.RECENT
TUZ_HAM, KLOR_HAM = RAW / "tuzluluk.csv", RAW / "klorofil.csv"
ONBELLEK = Path(tempfile.gettempdir()) / "aslan_baligi_ek_degiskenler"


def woa_kesit(yol):
    """WOA23 dosyasından çalışma alanının yüzey tuzluluğu (h5py ile; netCDF4 = HDF5)."""
    import h5py
    with h5py.File(yol, "r") as f:
        lat, lon = f["lat"][:], f["lon"][:]
        i = np.flatnonzero((lat >= LAT_MIN) & (lat <= LAT_MAX))
        j = np.flatnonzero((lon >= LON_MIN) & (lon <= LON_MAX))
        v = f["s_an"][0, 0, i[0]:i[-1] + 1, j[0]:j[-1] + 1].astype(float)
        dolgu = f["s_an"].attrs.get("_FillValue")
    if dolgu is not None:
        v[v == np.asarray(dolgu).ravel()[0]] = np.nan
    v[(v < 0) | (v > 50)] = np.nan
    la, lo = np.meshgrid(lat[i], lon[j], indexing="ij")
    df = pd.DataFrame({"lat": la.ravel(), "lon": lo.ravel(), "tuzluluk": v.ravel()}).dropna()
    return df.round({"lat": 3, "lon": 3, "tuzluluk": 3}).reset_index(drop=True)


class UzakDosya(io.RawIOBase):
    """HTTP aralık (Range) istekleriyle okunan dosya: 811 MB'ın tamamı inmeden yalnız gereken parçalar okunur."""
    BLOK = 1 << 20

    def __init__(self, url):
        self.url, self.pos, self.bloklar = url, 0, {}
        self.boyut = int(requests.head(url, timeout=120).headers["content-length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, ofs, nereden=0):
        self.pos = {0: ofs, 1: self.pos + ofs, 2: self.boyut + ofs}[nereden]
        return self.pos

    def _blok(self, k):
        if k not in self.bloklar:
            a = k * self.BLOK
            b = min(a + self.BLOK, self.boyut) - 1
            r = requests.get(self.url, headers={"Range": f"bytes={a}-{b}"}, timeout=300)
            if r.status_code != 206:
                raise RuntimeError(f"Sunucu aralık isteğini desteklemedi ({r.status_code})")
            self.bloklar[k] = r.content
        return self.bloklar[k]

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.boyut - self.pos
        n = max(0, min(n, self.boyut - self.pos))
        out = bytearray()
        while len(out) < n:
            k, ic = divmod(self.pos + len(out), self.BLOK)
            out += self._blok(k)[ic:ic + n - len(out)]
        self.pos += n
        return bytes(out)

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


def tuzluluk(woa_yolu=None):
    if TUZ_HAM.exists():
        return pd.read_csv(TUZ_HAM)
    kaynak = Path(woa_yolu) if woa_yolu else UzakDosya(WOA_URL)
    df = woa_kesit(kaynak)
    df.to_csv(TUZ_HAM, index=False)
    return df


def klorofil_yil(yil):
    q = (f"?chlor_a[({yil}-01-01):1:({yil}-12-01)][({LAT_MAX}):1:({LAT_MIN})][({LON_MIN}):1:({LON_MAX})]")
    yol = ONBELLEK / f"chla_{yil}.nc"
    if not yol.exists():
        yol.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(ERDDAP + q, timeout=600)
        r.raise_for_status()
        yol.write_bytes(r.content)
    with netcdf_file(io.BytesIO(yol.read_bytes()), "r", mmap=False) as f:
        v = f.variables["chlor_a"][:].astype(float)
        dolgu = getattr(f.variables["chlor_a"], "_FillValue", None)
        lat, lon = f.variables["latitude"][:].astype(float), f.variables["longitude"][:].astype(float)
    if dolgu is not None:
        v[v == dolgu] = np.nan
    v[~(v > 0)] = np.nan
    return lat, lon, np.log10(v)


def klorofil():
    if KLOR_HAM.exists():
        return pd.read_csv(KLOR_HAM)
    toplam = sayi = None
    for yil in range(KLOROFIL_YILLAR[0], KLOROFIL_YILLAR[1] + 1):
        lat, lon, v = klorofil_yil(yil)
        t, n = np.nansum(v, axis=0), np.isfinite(v).sum(axis=0)
        toplam, sayi = (t, n) if toplam is None else (toplam + t, sayi + n)
    with np.errstate(invalid="ignore", divide="ignore"):
        ort = toplam / sayi
    la, lo = np.meshgrid(lat, lon, indexing="ij")
    df = pd.DataFrame({"lat": la.ravel(), "lon": lo.ravel(), "log_klorofil": ort.ravel(),
                       "ay_sayisi": sayi.ravel()})
    df = df[df.ay_sayisi > 0].round({"lat": 4, "lon": 4, "log_klorofil": 4}).reset_index(drop=True)
    df.to_csv(KLOR_HAM, index=False)
    return df


def hucreye_bagla(sea, noktalar, sutun):
    """Toplama alanındaki noktaların ortancası; noktası olmayan hücre en yakın değerli hücreden.

    Döner: hücre tablosu (cell, sutun, <sutun>_dolduruldu, <sutun>_dolgu_km).
    """
    cell, yakin = analiz.nearest_cell(sea, noktalar.lat.values, noktalar.lon.values)
    med = pd.Series(noktalar[sutun].values[yakin]).groupby(cell[yakin]).median()
    out = sea[["cell", "lat", "lon"]].copy()
    out[sutun] = out.cell.map(med)
    bos = out[sutun].isna().values
    out[f"{sutun}_dolduruldu"] = bos.astype(int)
    out[f"{sutun}_dolgu_km"] = 0.0
    if bos.any():
        xy = lambda d: np.c_[d.lat.values * analiz.KM_PER_DEG_LAT, d.lon.values * analiz.KM_PER_DEG_LON]
        dolu = out[~bos]
        d, i = cKDTree(xy(dolu)).query(xy(out[bos]))
        out.loc[bos, sutun] = dolu[sutun].values[i]
        out.loc[bos, f"{sutun}_dolgu_km"] = d.round(1)
    return out.drop(columns=["lat", "lon"])


def main():
    woa = sys.argv[sys.argv.index("--woa") + 1] if "--woa" in sys.argv else None
    _, degiskenler, _ = analiz.load_inputs()
    _, sea = analiz.cell_climate(degiskenler)
    tz = hucreye_bagla(sea, tuzluluk(woa), "tuzluluk")
    kl = hucreye_bagla(sea, klorofil(), "log_klorofil")
    out = sea[["cell", "lat", "lon"]].merge(tz, on="cell").merge(kl, on="cell")
    out.drop(columns="cell").to_csv(DATA / "ek_degiskenler.csv", index=False)
    print(f"{len(out)} deniz hücresi; dolduruldu: tuzluluk {int(out.tuzluluk_dolduruldu.sum())}, "
          f"klorofil {int(out.log_klorofil_dolduruldu.sum())}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
