"""Etkileşimli harita (#26): yıllara göre aslan balığı kayıtları ve yayılım cephesi → harita/index.html.

Tek dosya, internetsiz açılır: dış betik, kutucuk (tile) ya da yazı tipi yok. Kıyı çizimi
data/kara_maskesi.npz'den (5 km ızgara, kaba), kayıtlar analize giren kayıtlardan (04_analiz.py'nin
assign_cells + filter_records adımları; Karar 1, 3), cephe enlemleri data/yayilim_cephesi.csv'den.
Gözlemci adı ve kayıt kimliği dosyaya yazılmaz; yalnız konum (SVG birimi, 1 ondalık ≈ 0,001°) ve yıl.
Aynı girdilerle tekrar üretilince aynı dosya çıkar (tarih, rastgelelik yok).
Hat sırası: 04_analiz'den sonra herhangi bir yerde.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from ayarlar import DATA, LAT_MAX, LAT_MIN, LON_MAX, LON_MIN, ROOT

_HERE = Path(__file__).resolve().parent
CIKTI = ROOT / "harita" / "index.html"
OLCEK = 100                                   # 1 derece = 100 birim (SVG)
COS = float(np.cos(np.radians((LAT_MIN + LAT_MAX) / 2)))  # eşdikdörtgen izdüşümde boylam sıkıştırması


def _yukle(ad, dosya):
    spec = importlib.util.spec_from_file_location(ad, _HERE / dosya)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


analiz = _yukle("analiz", "04_analiz.py")


def xy(lat, lon):
    """Enlem/boylamdan SVG koordinatı (x sağa, y aşağı), 1 ondalık."""
    x = np.round((np.asarray(lon, float) - LON_MIN) * COS * OLCEK, 1)
    y = np.round((LAT_MAX - np.asarray(lat, float)) * OLCEK, 1)
    return x, y


def kara_yolu(lats, lons, grid):
    """Kara hücrelerini satır satır birleştirip tek bir SVG yolu (path) yapar."""
    dlat, dlon = float(np.median(np.diff(lats))), float(np.median(np.diff(lons)))
    w_birim = dlon * COS * OLCEK
    parca = []
    for i, la in enumerate(lats):
        if not (LAT_MIN - dlat <= la <= LAT_MAX + dlat):
            continue
        satir = np.concatenate([[0], (grid[i] == 1).astype(int), [0]])
        fark = np.diff(satir)
        for b, s in zip(np.flatnonzero(fark == 1), np.flatnonzero(fark == -1)):
            x0, y0 = xy(la + dlat / 2, lons[b] - dlon / 2)
            parca.append(f"M{x0:g} {y0:g}h{round((s - b) * w_birim, 1):g}v{round(dlat * OLCEK + 0.4, 1):g}"
                         f"h{-round((s - b) * w_birim, 1):g}z")  # satırlar 0,4 birim üst üste: aralarında çizgi kalmasın
    return "".join(parca)


def analiz_kayitlari(data_dir=DATA):
    """Analize giren kayıtlar (04_analiz.main ile aynı adımlar): 2.065 kayıt."""
    rec, degiskenler, _ = analiz.load_inputs(data_dir)
    _, sea = analiz.cell_climate(degiskenler)
    return analiz.filter_records(analiz.assign_cells(rec, sea))


def veri(data_dir=DATA):
    """Haritaya gömülen veri: kayıtlar [x, y, yıl], yıl yıl cephe, kaynak sayıları."""
    rec = analiz_kayitlari(data_dir).sort_values(["yil", "lat", "lon", "kayit_id"], kind="mergesort")
    x, y = xy(rec.lat, rec.lon)
    cephe = pd.read_csv(data_dir / "yayilim_cephesi.csv")

    def sayi(v):
        return None if pd.isna(v) else round(float(v), 3)

    return {
        "kayit": [[float(a), float(b), int(c)] for a, b, c in zip(x, y, rec.yil)],
        "cephe": {str(int(r.yil)): [sayi(r.kuzey_oncu), sayi(r.kuzey_yerlesik), bool(r.tam_yil)]
                  for r in cephe.itertuples()},
        "kaynak": {k: int(v) for k, v in rec.kaynak.value_counts().sort_index().items()},
        "yil": [int(rec.yil.min()), int(rec.yil.max())],
        "olcek": OLCEK, "latmax": LAT_MAX,
        "en": round((LON_MAX - LON_MIN) * COS * OLCEK, 1), "boy": round((LAT_MAX - LAT_MIN) * OLCEK, 1),
    }


def enlem_cizgileri(v):
    """Her 2 derecede bir enlem çizgisi ve etiketi."""
    out = []
    for la in range(int(LAT_MIN) + 1, int(LAT_MAX), 2):
        _, y = xy(la, LON_MIN)
        out.append(f'<line class="iz" x1="0" x2="{v["en"]:g}" y1="{y:g}" y2="{y:g}"/>'
                   f'<text class="iz-y" x="6" y="{y - 4:g}">{la}°K</text>')
    return "".join(out)


SABLON = r"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aslan balığı Doğu Akdeniz'de: yıllara göre kayıtlar</title>
<style>
:root{--deniz:#e8f1f7;--kara:#d8d2c4;--kiyi:#b9b09c;--yeni:#c7361f;--eski:#5b6770;--oncu:#d35400;--yerlesik:#1f5fa8;--yazi:#1d2327;--soluk:#5a646b}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--yazi);background:#fafafa;line-height:1.45}
main{max-width:1180px;margin:0 auto;padding:14px}
h1{font-size:1.25rem;margin:0 0 2px}
.alt{color:var(--soluk);margin:0 0 10px;font-size:.92rem}
.duzen{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:14px;align-items:start}
@media (max-width:820px){.duzen{grid-template-columns:1fr}}
@media (max-width:600px){.cizgi-yazi{font-size:36px;stroke-width:6px}.iz-y{font-size:30px}}
.kart{background:#fff;border:1px solid #e1e4e6;border-radius:8px;padding:10px}
svg{width:100%;height:auto;display:block;background:var(--deniz);border-radius:6px}
.kara{fill:var(--kara)}
.iz{stroke:#fff;stroke-width:1;stroke-opacity:.7}
.iz-y{fill:#8a949a;font-size:16px}
.eski circle{fill:var(--eski);fill-opacity:.38}
.yeni circle{fill:var(--yeni);fill-opacity:.9;stroke:#fff;stroke-width:.6}
.gizli{display:none}
.oncu{stroke:var(--oncu);stroke-width:3}
.yerlesik{stroke:var(--yerlesik);stroke-width:3;stroke-dasharray:12 7}
.cizgi-yazi{font-size:19px;font-weight:600;paint-order:stroke;stroke:#fff;stroke-width:4px}
.denetim{display:flex;gap:10px;align-items:center;margin:10px 0 2px;flex-wrap:wrap}
.denetim input{flex:1;min-width:180px;accent-color:var(--yeni)}
button{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid #9aa3a8;background:#fff;cursor:pointer;min-width:104px}
button:focus-visible,input:focus-visible{outline:3px solid #f0b429;outline-offset:2px}
.yil{font-size:2rem;font-weight:700;font-variant-numeric:tabular-nums;margin:0}
.sayilar{font-variant-numeric:tabular-nums;margin:4px 0 8px}
.lejant{list-style:none;padding:0;margin:8px 0;font-size:.9rem}
.lejant li{display:flex;align-items:center;gap:8px;margin:3px 0}
.lejant svg{width:34px;height:14px;background:none;flex:none}
.not{font-size:.86rem;color:var(--soluk)}
.uyari{background:#fff6e5;border-left:4px solid #f0b429;padding:6px 8px;font-size:.88rem;margin:8px 0}
footer{font-size:.8rem;color:var(--soluk);margin-top:12px}
footer p{margin:4px 0}
</style>
</head>
<body>
<main>
<h1>Aslan balığı (<i>Pterois miles</i>) Doğu Akdeniz'de: yıllara göre kayıtlar</h1>
<p class="alt">Lionfish records in the Eastern Mediterranean by year, with the northern spread front.</p>
<div class="duzen">
<div class="kart">
<svg id="harita" viewBox="0 0 __EN__ __BOY__" role="img" aria-labelledby="harita-baslik">
<title id="harita-baslik">Doğu Akdeniz haritası: seçilen yılın kayıtları ve yayılım cephesi</title>
<path class="kara" d="__KARA__"/>
__IZLER__
<g id="noktalar"></g>
<g id="cizgiler"></g>
</svg>
<div class="denetim">
<button id="oynat" type="button" aria-pressed="false">▶ Oynat</button>
<label for="kaydirici" class="not">Yıl</label>
<input id="kaydirici" type="range" step="1">
</div>
</div>
<div class="kart" aria-live="polite">
<p class="yil" id="yil-yazi"></p>
<p class="sayilar" id="sayilar"></p>
<ul class="lejant">
<li><svg viewBox="0 0 34 14"><circle cx="17" cy="7" r="5" fill="#c7361f"/></svg>Seçilen yılın yeni kayıtları</li>
<li><svg viewBox="0 0 34 14"><circle cx="17" cy="7" r="4" fill="#5b6770" fill-opacity=".45"/></svg>Önceki yılların kayıtları</li>
<li><svg viewBox="0 0 34 14"><line x1="2" x2="32" y1="7" y2="7" stroke="#d35400" stroke-width="3"/></svg><span>Öncü cephe: <b id="oncu"></b></span></li>
<li><svg viewBox="0 0 34 14"><line x1="2" x2="32" y1="7" y2="7" stroke="#1f5fa8" stroke-width="3" stroke-dasharray="7 4"/></svg><span>Yerleşik cephe: <b id="yerlesik"></b></span></li>
</ul>
<p class="uyari" id="eksik-yil" hidden>2026 eksik bir yıl: veriler 31 Ekim 2026'da indirildi. Bu yılın sayısı öteki yıllarla karşılaştırılmaz.</p>
<p class="not">Her nokta bir görülme kaydıdır (analize giren __TOPLAM__ kayıt). Cephe çizgileri o yıla kadar kayıt düşen 0,25°'lik deniz hücrelerinden hesaplanır: <b>öncü</b> = en kuzeydeki 5 hücrenin ortalama enlemi; <b>yerleşik</b> = en az iki ayrı yılda kaydı olan hücrelerin en kuzeydeki 5'inin ortalaması. Cephe 2012'den önce hesaplanmaz (5 hücreden az).</p>
<p class="uyari"><b>Kayıt yok, tür yok demek değildir.</b> Kayıtlar dalgıçların, balıkçıların ve araştırmacıların gittiği yerlerden gelir; boş görünen kıyılarda gözlem az olabilir.</p>
</div>
</div>
<footer>
<p><b>Kaynaklar:</b> GBIF.org (31 October 2026) GBIF Occurrence Download, https://doi.org/10.15468/dl.8yec2h · OBIS (2026), Ocean Biodiversity Information System, www.obis.org, erişim 2026-10-31 · Azzurro E, D'Amen M, Biancone N (2026) ORMEF_v1: Occurrence Records of Mediterranean Exotic Fishes, CC BY-NC 4.0 · Türkçe yayınlardan derlenen kayıtlar (liste: docs/literatur-listesi.md) · Kara maskesi: NOAA Coral Reef Watch 5 km (kıyı çizgisi bu ızgaradan, kabadır).</p>
<p>Kayıt sayısı kaynağa göre: __KAYNAK__. Gözlemci adları ve kayıt kimlikleri haritada yoktur.</p>
<p><b>Lisans:</b> CC BY-NC 4.0 (atıf zorunlu, ticari kullanım yok); kayıtların bir kısmı bu lisansla yayımlanmıştır. Bağımsız bir veri bilimi araştırmasının parçasıdır.</p>
</footer>
</main>
<script>
const V = __VERI__;
const NS = "http://www.w3.org/2000/svg";
const noktalar = document.getElementById("noktalar"), cizgiler = document.getElementById("cizgiler");
const kay = document.getElementById("kaydirici"), dugme = document.getElementById("oynat");
const gruplar = {}, sayac = {};
let onceki = null;
for (const [x, y, yil] of V.kayit) {
  if (!gruplar[yil]) { const g = document.createElementNS(NS, "g"); g.setAttribute("class", "y gizli"); noktalar.appendChild(g); gruplar[yil] = g; sayac[yil] = 0; }
  const c = document.createElementNS(NS, "circle"); c.setAttribute("cx", x); c.setAttribute("cy", y); c.setAttribute("r", 3.2);
  gruplar[yil].appendChild(c); sayac[yil]++;
}
const virgul = (s) => String(s).replace(".", ",");
const nokta = (n) => n.toLocaleString("tr-TR");
function cizgi(enlem, sinif, yazi, yazi_y) {
  if (enlem === null) return;
  const y = ((V.latmax - enlem) * V.olcek).toFixed(1);
  const l = document.createElementNS(NS, "line");
  l.setAttribute("x1", 0); l.setAttribute("x2", V.en); l.setAttribute("y1", y); l.setAttribute("y2", y); l.setAttribute("class", sinif);
  const t = document.createElementNS(NS, "text");
  t.setAttribute("x", V.en - 8); t.setAttribute("y", Number(y) + yazi_y); t.setAttribute("text-anchor", "end");
  t.setAttribute("class", "cizgi-yazi"); t.setAttribute("fill", sinif === "oncu" ? "#d35400" : "#1f5fa8"); t.textContent = yazi;
  cizgiler.append(l, t);
}
function goster(Y) {
  let toplam = 0;
  for (const yil in gruplar) {
    const n = Number(yil);
    gruplar[yil].setAttribute("class", n < Y ? "y eski" : n === Y ? "y yeni" : "y gizli");
    if (n <= Y) toplam += sayac[yil];
  }
  if (onceki && onceki !== gruplar[Y]) for (const c of onceki.children) c.setAttribute("r", 3.2);
  onceki = gruplar[Y] || null;
  if (onceki) { for (const c of onceki.children) c.setAttribute("r", 4.6); noktalar.appendChild(onceki); }  // yeni kayıtlar büyük ve en üstte
  document.getElementById("yil-yazi").textContent = Y;
  document.getElementById("sayilar").textContent = `Bu yıl ${nokta(sayac[Y] || 0)} yeni kayıt · ${Y} sonuna kadar toplam ${nokta(toplam)}`;
  cizgiler.replaceChildren();
  const c = V.cephe[String(Y)];
  const oncu = c ? c[0] : null, yer = c ? c[1] : null;
  document.getElementById("oncu").textContent = oncu === null ? "hesaplanmadı" : virgul(oncu.toFixed(2)) + "°K";
  document.getElementById("yerlesik").textContent = yer === null ? "hesaplanmadı" : virgul(yer.toFixed(2)) + "°K";
  const ayni = oncu !== null && yer !== null && Math.abs(oncu - yer) < 0.25;
  cizgi(oncu, "oncu", "öncü", -8);
  cizgi(yer, "yerlesik", "yerleşik", ayni ? 24 : -8);
  document.getElementById("eksik-yil").hidden = !(c && !c[2]);
}
kay.min = V.yil[0]; kay.max = V.yil[1]; kay.value = V.yil[1];
kay.addEventListener("input", () => { durdur(); goster(Number(kay.value)); });
let zaman = null;
function durdur() { if (zaman) { clearInterval(zaman); zaman = null; } dugme.textContent = "▶ Oynat"; dugme.setAttribute("aria-pressed", "false"); }
dugme.addEventListener("click", () => {
  if (zaman) { durdur(); return; }
  if (Number(kay.value) >= V.yil[1]) kay.value = V.yil[0];
  dugme.textContent = "❚❚ Durdur"; dugme.setAttribute("aria-pressed", "true");
  goster(Number(kay.value));
  zaman = setInterval(() => {
    const s = Number(kay.value) + 1;
    if (s > V.yil[1]) { durdur(); return; }
    kay.value = s; goster(s);
  }, 800);
});
goster(V.yil[1]);
</script>
</body>
</html>
"""


def uret(data_dir=DATA):
    """Harita sayfasının tam metni."""
    v = veri(data_dir)
    m = np.load(data_dir / "kara_maskesi.npz")
    kaynak_ad = {"GBIF": "GBIF", "OBIS": "OBIS", "LITERATUR": "literatür"}
    kaynak = " · ".join(f"{kaynak_ad.get(k, k)} {n:,}".replace(",", ".") for k, n in v["kaynak"].items())
    yerine = {
        "__EN__": f"{v['en']:g}", "__BOY__": f"{v['boy']:g}", "__IZLER__": enlem_cizgileri(v),
        "__KARA__": kara_yolu(m["lats"], m["lons"], m["grid"]),
        "__TOPLAM__": f"{len(v['kayit']):,}".replace(",", "."), "__KAYNAK__": kaynak,
        "__VERI__": json.dumps(v, ensure_ascii=False, separators=(",", ":")),
    }
    html = SABLON
    for a, b in yerine.items():
        html = html.replace(a, b)
    return html


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    CIKTI.parent.mkdir(exist_ok=True)
    html = uret()
    CIKTI.write_text(html, encoding="utf-8", newline="\n")
    print(f"{CIKTI.relative_to(ROOT)}: {len(html.encode('utf-8')) / 1024:.0f} KB")
