"use strict";
const SINIR = [[22, 30.5], [36.5, 41]];
const SINIR_BOSLUK = { top: 10, left: 10, right: 10, bottom: 72 }; // altta şerit var
const KAYNAK = { G: "GBIF", O: "OBIS", L: D("Bilimsel yayın", "Scientific publication") };
const BOLGE_KM = 10; // bölge karesinin ilk genişliği; çubukla 4–60 km arası değişir
const ONEMLI = 7;    // bu yakınlıktan önce yalnız büyük şehirler yazılır
const SEHIR = [
  ["Antalya", 36.887, 30.703, 1], ["Mersin", 36.8, 34.63, 1], ["İzmir", 38.42, 27.14, 1], ["Atina", 37.98, 23.73, 1],
  ["Beyrut", 33.89, 35.5, 1], ["İskenderiye", 31.2, 29.92, 1], ["Lefkoşa", 35.17, 33.36, 1], ["Kandiye", 35.34, 25.13, 1],
  ["Hayfa", 32.8, 34.99, 1], ["İskenderun", 36.59, 36.17, 1], ["Bodrum", 37.03, 27.43, 1], ["Rodos", 36.44, 28.22, 1],
  ["Kaş", 36.2, 29.64], ["Fethiye", 36.62, 29.12], ["Marmaris", 36.85, 28.27], ["Datça", 36.73, 27.69], ["Alanya", 36.54, 32.0],
  ["Anamur", 36.08, 32.83], ["Kemer", 36.6, 30.56], ["Kuşadası", 37.86, 27.26], ["Çeşme", 38.32, 26.3], ["Ayvalık", 39.32, 26.69],
  ["Baf", 34.77, 32.42], ["Limasol", 34.68, 33.04], ["Ayia Napa", 34.99, 34.0], ["Girne", 35.34, 33.32], ["Gazimağusa", 35.12, 33.94],
  ["Trablusşam", 34.44, 35.83], ["Lazkiye", 35.52, 35.78], ["Tel Aviv", 32.08, 34.77], ["Port Said", 31.26, 32.3],
  ["Hanya", 35.51, 24.02], ["Santorini", 36.42, 25.43], ["Naksos", 37.1, 25.38], ["Midilli", 39.11, 26.55], ["Samos", 37.75, 26.98],
  ["İstanbul", 41.01, 28.97], ["Çanakkale", 40.15, 26.4], ["Selanik", 40.64, 22.94], ["Tobruk", 32.08, 23.96], ["Silifke", 36.38, 33.93], ["Finike", 36.3, 30.15],
];
const $ = (id) => document.getElementById(id);
const say = (n) => n.toLocaleString(YEREL);
const ondalik = (n) => n.toLocaleString(YEREL, { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/* Deniz karesi: EMODnet'in kabartmalı taban görüntüsü koyulaştırılır, karaya denk gelen yer kesilir. */
async function kare(url, signal) {
  for (let deneme = 0; ; deneme++) {
    try {
      const y = await fetch(url, { signal });
      if (!y.ok) throw new Error("Deniz tabanı karesi gelmedi: " + y.status);
      return await createImageBitmap(await y.blob());
    } catch (h) {
      if (signal.aborted || deneme === 2) throw h;
      await new Promise((t) => setTimeout(t, 500 * (deneme + 1)));
    }
  }
}
maplibregl.addProtocol("deniz", async (istek, iptal) => {
  const zxy = istek.url.replace("deniz://", "");
  const kok = "https://tiles.emodnet-bathymetry.eu/latest/";
  const [taban, maske] = await Promise.all(["mean_atlas_land", "mean_multicolour"]
    .map((k) => kare(`${kok}${k}/web_mercator/${zxy}.png`, iptal.signal)));
  const t = document.createElement("canvas");
  t.width = taban.width; t.height = taban.height;
  const c = t.getContext("2d");
  c.drawImage(taban, 0, 0);
  c.globalCompositeOperation = "multiply";
  c.fillStyle = "rgb(98,136,172)";
  c.fillRect(0, 0, t.width, t.height);
  c.globalCompositeOperation = "destination-in";
  c.drawImage(maske, 0, 0, t.width, t.height);
  return { data: await createImageBitmap(t) };
});

/* Aynı yerdeki kayıtlar tek nokta olur; nokta kayıt sayısıyla büyür. */
function noktalar() {
  const g = new Map();
  for (const k of VERI.kayit) {
    const a = k[0] + "," + k[1];
    const e = g.get(a) || [0, k[2]];
    g.set(a, [e[0] + 1, Math.min(e[1], k[2])]);
  }
  return { type: "FeatureCollection", features: [...g].map(([a, [n, y]]) => {
    const [la, lo] = a.split(",").map(Number);
    return { type: "Feature", properties: { n, a, y }, geometry: { type: "Point", coordinates: [lo, la] } };
  }) };
}
const DENIZ_BOYA = { "raster-contrast": 0.3, "raster-saturation": -0.35, "raster-brightness-max": 0.95 };
const BOS = { type: "FeatureCollection", features: [] };

const harita = new maplibregl.Map({
  container: "harita",
  attributionControl: false,
  maxBounds: [[2, 2], [56, 56]], // geniş: alt ekran açıkken harita yukarı kayabilsin
  bounds: SINIR, fitBoundsOptions: { padding: SINIR_BOSLUK },
  minZoom: 3, maxZoom: 14, dragRotate: false, pitchWithRotate: false,
  locale: { "NavigationControl.ZoomIn": D("Yakınlaş", "Zoom in"), "NavigationControl.ZoomOut": D("Uzaklaş", "Zoom out"),
    "Map.Title": D("Doğu Akdeniz haritası. Oklarla kaydırın, + ve − ile yaklaşın, Enter ile ortadaki yeri açın.",
      "Map of the Eastern Mediterranean. Use the arrow keys to move, + and − to zoom, and Enter to open the place in the centre.") },
  style: {
    version: 8,
    sources: {
      uydu: { type: "raster", tileSize: 256, maxzoom: 14,
        tiles: ["https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/g/{z}/{y}/{x}.jpg"],
        attribution: D('Uydu: <a href="https://cloudless.eox.at">EOxCloudless</a>, EOX IT Services GmbH (2024 Copernicus Sentinel verisi değiştirilerek)', 'Satellite: <a href="https://cloudless.eox.at">EOxCloudless</a>, EOX IT Services GmbH (contains modified Copernicus Sentinel data 2024)') },
      deniz: { type: "raster", tileSize: 256, maxzoom: 12, tiles: ["deniz://{z}/{x}/{y}"],
        attribution: D('Deniz tabanı', 'Seabed') + ': <a href="https://emodnet.ec.europa.eu/en/bathymetry">EMODnet Bathymetry</a>' },
      // Aynı görüntünün kaba hâli: ayrıntılı kareler gelene kadar (ya da gelmezse) deniz siyah kalmasın.
      denizKaba: { type: "raster", tileSize: 256, maxzoom: 6, tiles: ["deniz://{z}/{x}/{y}"] },
      kayit: { type: "geojson", data: noktalar(), attribution: D("Kayıtlar: GBIF, OBIS, bilimsel yayınlar. Deniz yolculuğunda kullanılmaz", "Records: GBIF, OBIS, scientific publications. Not for navigation") },
      secili: { type: "geojson", data: BOS },
      kiyi: { type: "geojson", data: BOS },
      kareler: { type: "geojson", data: BOS },
    },
    layers: [
      { id: "uydu", type: "raster", source: "uydu", paint: { "raster-saturation": -0.2, "raster-contrast": -0.12 } },
      { id: "denizKaba", type: "raster", source: "denizKaba", paint: DENIZ_BOYA },
      { id: "deniz", type: "raster", source: "deniz", paint: DENIZ_BOYA },
      { id: "kareler", type: "fill", source: "kareler", paint: {
        "fill-antialias": false, // komşu kareler arasında çizgi kalmasın
        "fill-color": ["match", ["get", "d"], "uygun", "#3fae82", "yeni", "#ffd23f", "kayip", "#d0406b", "#93a3b0"],
        "fill-opacity": ["case", ["==", ["get", "soluk"], 1], 0.3, 0.55] } },
      { id: "kiyi", type: "circle", source: "kiyi", paint: { // modelin 2025'ten sonra eklediği yerler: içi boş halka
        "circle-color": "rgba(0,0,0,0)", "circle-stroke-color": "#ff8a50", "circle-stroke-width": 1.8,
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 5, 3.5, 9, 8] } },
      { id: "seciliIc", type: "fill", source: "secili", paint: { "fill-color": "#fff", "fill-opacity": 0.08 } },
      { id: "secili", type: "line", source: "secili", layout: { "line-join": "round" }, paint: { "line-color": "#fff", "line-width": 1.5 } },
      { id: "kayit", type: "circle", source: "kayit", paint: {
        "circle-color": "#e8622c", "circle-opacity": 0.9, "circle-stroke-color": "#fff",
        "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 5, 0.5, 9, 1.2],
        "circle-radius": ["interpolate", ["linear"], ["zoom"],
          5, ["min", 9, ["+", 2.5, ["ln", ["get", "n"]]]],
          11, ["min", 20, ["+", 6, ["*", 2.5, ["ln", ["get", "n"]]]]]] } },
    ],
  },
});
harita.touchZoomRotate.disableRotation();
harita.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-right");
harita.addControl(new maplibregl.AttributionControl({ compact: true }), "bottom-left");
// Kaynak yazısı ilk harekette küçülür; "i" düğmesiyle yeniden açılır.
harita.once("movestart", () => { const k = document.querySelector(".maplibregl-ctrl-attrib.maplibregl-compact"); if (k) { k.classList.remove("maplibregl-compact-show"); k.removeAttribute("open"); } });
harita.on("error", (e) => {
  if (e.error && e.error.name === "AbortError") return;
  uyar(D("Harita görüntüsünün bir kısmı yüklenemedi. İnternet bağlantınızı kontrol edin.", "Part of the map image could not be loaded. Check your internet connection."));
});

if (EN) for (const s of SEHIR) s[0] = SEHIR_EN[s[0]] || s[0];
const etiketler = SEHIR.map(([ad, la, lo, buyuk]) => {
  const el = document.createElement("div");
  el.className = "sehir";
  const yazi = document.createElement("span"); yazi.textContent = ad; el.append(yazi);
  el.setAttribute("aria-hidden", "true"); // yalnız görsel ad: ekran okuyucu "Map marker" düğmesi duymasın
  new maplibregl.Marker({ element: el, anchor: "left", offset: [-3, 0] }).setLngLat([lo, la]).addTo(harita);
  return { el, yazi, buyuk, lo, la, en: 0 };
});
// Sağ kenara taşacak ad noktanın soluna geçer; orada başka bir adın üstüne binerse noktanın altına iner.
function etiketYerlestir() {
  const W = harita.getContainer().clientWidth, kutular = [];
  for (const e of etiketler) {
    if (e.el.hidden) continue;
    if (!e.en) e.en = e.yazi.offsetWidth - (e.el.classList.contains("sol") ? 0 : 11);
    const p = harita.project([e.lo, e.la]), h = e.yazi.offsetHeight;
    const sol = p.x + 8 + e.en > W - 4;
    e.el.classList.toggle("sol", sol);
    e.kutu = sol ? [p.x - 8 - e.en, p.y - h / 2, p.x - 3, p.y + h / 2] : [p.x - 3, p.y - h / 2, p.x + 8 + e.en, p.y + h / 2];
    kutular.push(e);
  }
  const ust = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  for (const e of kutular) e.el.classList.toggle("alt", e.el.classList.contains("sol") && kutular.some((o) => o !== e && ust(e.kutu, o.kutu)));
}
let yerlesSira = 0;
const yerlesIste = () => { if (!yerlesSira) yerlesSira = requestAnimationFrame(() => { yerlesSira = 0; etiketYerlestir(); }); };
function etiketGoster() {
  const z = harita.getZoom();
  for (const e of etiketler) e.el.hidden = !(e.buyuk || z >= ONEMLI);
  yerlesIste();
}
harita.on("zoom", etiketGoster); harita.on("move", yerlesIste); harita.on("resize", yerlesIste); etiketGoster();
if (document.fonts) document.fonts.ready.then(() => { for (const e of etiketler) e.en = 0; yerlesIste(); });

function km(a, b, c, d) {
  const r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r;
  return Math.hypot(x, y) * 6371;
}
/* kisa: cümlede zaten bir uzaklık varsa şehre olan km yazılmaz. */
function yerAdi(la, lo, kisa) {
  const [ad, m] = SEHIR.map((s) => [s[0], km(la, lo, s[1], s[2])]).sort((x, y) => x[1] - y[1])[0];
  const ek = kisa ? "" : ` (${Math.round(m)} km)`;
  return m <= 15 ? D(`${ad} çevresi`, `Around ${ad}`) : m <= 90 ? D(`${ad} yakını${ek}`, `Near ${ad}${ek}`) : D(`En yakın şehir ${ad}${ek}`, `Nearest city ${ad}${ek}`);
}
function tarihYaz(t) {
  const p = t.split("-");
  if (p.length === 1) return p[0];
  const d = new Date(Date.UTC(+p[0], p[1] - 1, +(p[2] || 1)));
  return d.toLocaleDateString(YEREL, { timeZone: "UTC", year: "numeric", month: "long", ...(p[2] ? { day: "numeric" } : {}) });
}
/* En yakın hesap karesi; 25 km'den uzaksa yok sayılır. */
function yakinHucre(la, lo, m = 25) {
  let en = null;
  for (const h of VERI.hucre) { const d = km(la, lo, h[0], h[1]); if (d < m) { m = d; en = h; } }
  return en;
}
/* Kıyının kışı, balığın görüldüğü öbür kıyılarla yan yana. Sınır değildir: yalnız sıralamadaki yeri söyler. */
let kayitliKislar = null;
function kisYaz(d) {
  const h = yakinHucre(d.la, d.lo);
  if (!h) return "";
  if (!kayitliKislar) kayitliKislar = VERI.hucre.filter((x) => kareninKayitlari(x).length).map((x) => x[2]);
  const pay = Math.round(kayitliKislar.filter((x) => x < h[2]).length / kayitliKislar.length * 100);
  const yer = pay >= 60 ? D(`Balığın görüldüğü kıyıların %${pay} kadarı buradan soğuk. Yani burası onun için ılık sayılır.`, `About ${pay}% of the coasts where the fish has been seen are colder than here. So this place counts as mild for it.`)
    : pay <= 40 ? D(`Balığın görüldüğü kıyıların %${100 - pay} kadarı buradan ılık. Yani burası, görüldüğü yerlerin serin tarafında.`, `About ${100 - pay}% of the coasts where the fish has been seen are milder than here. So this place is on the cool side of where it has been seen.`)
    : D("Balığın görüldüğü kıyıların ortalarında bir değer.", "A value in the middle of the coasts where the fish has been seen.");
  return bolum(`<h3>${D("Kışın deniz", "The sea in winter")}${fark ? D(" (bugün)", " (today)") : ""}</h3><p><b>${ondalik(h[2])} °C</b> <span class="soluk">${D("en soğuk ayda su yüzeyi, 2016–2025 ortalaması", "surface water in the coldest month, 2016–2025 average")}</span></p><p>${yer}</p>`);
}
/* Puan ve onu en çok artıran, en çok düşüren özellik. */
function puanYaz(d) {
  const h = yakinHucre(d.la, d.lo, 20);
  if (!h) return "";
  const s = h[6].map(([duzey, katki], i) => ({ ad: NEDEN[i][duzey].toLocaleLowerCase(D("tr", "en")), katki })).sort((a, b) => b.katki - a.katki);
  const arti = s[0].katki >= 2 ? s[0].ad : null, eksi = s[s.length - 1].katki <= -2 ? s[s.length - 1].ad : null;
  return bolum(`<h3>${D("Balığın yaşadığı yerlere benziyor mu?", "Does it resemble the places where the fish lives?")}</h3><p class="puan"><b>${puanAl(h)}</b> / 100</p>${cetvel(puanAl(h))}${senaryoNotu(h[3])}
    <p>${[arti && D(`${fark ? "Bugün puanı" : "Puanı"} en çok artıran: ${arti}.`, `${fark ? "What raises today's score most" : "What raises the score most"}: ${arti}.`), eksi && D(`En çok düşüren: ${eksi}.`, `What lowers it most: ${eksi}.`)].filter(Boolean).join(" ")}</p>
    <p class="soluk">${D('25 km\'lik kıyı parçasının puanı. Bütün nedenler için "Balık koy"a basın.', 'Score of the 25 km stretch of coast. For all the reasons, press "Place a fish".')}</p>`);
}
/* Türkiye'nin güney kıyısında 2014'ten eski kayıtlar: örnekle belgelenmiş ilk kayıt 2014 (docs/veri-kaynaklari.md). */
const belgesizErken = (x) => x[2] < 2014 && x[0] >= 36 && x[0] <= 37.5 && x[1] >= 28.5 && x[1] <= 36.3;
/* Bu yerin ilk kaydından önceki yıllarda, en yakın nerede görülmüş? */
function onceYaz(d, k) {
  const yakini = (l) => l.map((x) => [km(d.la, d.lo, x[0], x[1]), x]).sort((a, b) => a[0] - b[0])[0];
  if (!k.length) {
    const [m, x] = yakini(VERI.kayit);
    return bolum(`<h3>${D("En yakın nerede görülmüş?", "Where was it seen nearest?")}</h3><p><b>${say(Math.max(1, Math.round(m)))} km</b> ${D("ötede", "away")}: ${yerAdi(x[0], x[1], true)}, ${tarihYaz(x[3])}.</p>`);
  }
  const ilk = Math.min(...k.map((x) => x[2])), once = VERI.kayit.filter((x) => x[2] < ilk);
  if (!once.length) return bolum(`<h3>${D("İlk ne zaman bildirilmiş?", "When was it first reported?")}</h3><p>${D("Haritadaki en eski kayıt burada", "The oldest record on the map is here")}: <b>${ilk}</b>.</p>`);
  const [m, x] = yakini(once);
  return bolum(`<h3>${D("İlk ne zaman bildirilmiş?", "When was it first reported?")}</h3><p>${D(`Burada ilk kez <b>${ilk}</b> yılında bildirilmiş.`, `First reported here in <b>${ilk}</b>.`)}${k.some((x) => x[2] === ilk && belgesizErken(x)) ? D(" Bu tarih kesin değil: Türkiye'de örnekle belgelenen ilk aslan balığı 2014'te.", " This date is not certain: the first lionfish documented with a specimen in Türkiye is from 2014.") : ""}</p>
    <p>${D("Daha önce görüldüğü en yakın yer", "The nearest place it had been seen before is")} <b>${say(Math.max(1, Math.round(m)))} km</b> ${D("ötede", "away")}: ${yerAdi(x[0], x[1], true)}, ${x[2]}.</p>
    <p class="soluk">${D("Kayıt tarihi, birinin gördüğü tarihtir. Balık daha önce gelmiş olabilir.", "The record date is when someone saw it. The fish may have arrived earlier.")}</p>`);
}
function cubuklar(baslik, deger, etiket, uclar) {
  const en = Math.max(1, ...deger);
  return `<h3>${baslik}</h3><div class="yillar" role="img" aria-label="${baslik}: ${deger.map((n, i) => `${etiket[i]} ${n}`).join(", ")}">${deger.map((n, i) => `<i style="height:${n / en * 100}%" title="${etiket[i]}: ${n} ${D("kayıt", n === 1 ? "record" : "records")}"></i>`).join("")}</div>
    <div class="eksen soluk"><span>${uclar[0]}</span><span>${D("en çok", "max")} ${en}</span><span>${uclar[1]}</span></div>`;
}
function yilGrafigi(k) {
  const ilk = 2012, son = Math.max(...VERI.kayit.map((x) => x[2])), y = Array.from({ length: son - ilk + 1 }, (_, i) => ilk + i);
  const once = k.filter((x) => x[2] < ilk).length;
  return bolum(cubuklar(D("Hangi yıllarda bildirilmiş?", "In which years was it reported?"), y.map((a) => k.filter((x) => x[2] === a).length), y, [ilk, son])
    + (once ? `<p class="soluk">${D(`${ilk} öncesinde ${once} kayıt var.`, `There are ${once} records before ${ilk}.`)}</p>` : ""));
}
const AY = EN ? ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
  : ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
function ayGrafigi(k) {
  const a = k.map((x) => +x[3].split("-")[1]).filter(Boolean);
  if (a.length < 8) return ""; // birkaç kayıttan mevsim çıkmaz
  return bolum(cubuklar(D("Hangi aylarda bildirilmiş?", "In which months was it reported?"), AY.map((_, i) => a.filter((x) => x === i + 1).length), AY, [AY[0], AY[11]])
    + `<p class="soluk">${D("Yazın daha çok kişi daldığı için yaz ayları kabarık çıkar.", "Summer months look inflated because more people dive in summer.")}</p>`);
}

let sira = 0;
async function derinlik(la, lo) {
  const c = await fetch(`https://rest.emodnet-bathymetry.eu/depth_sample?geom=POINT(${lo.toFixed(5)}%20${la.toFixed(5)})`);
  const d = await c.json(), m = d.avg ?? d.smoothed ?? null;
  return { m, tahmin: !!d.interpolationType };
}
function derinlikYaz({ m, tahmin }) {
  if (m === null) return D("bilinmiyor", "unknown");
  if (m >= 0) return D("kıyıda, çok sığ", "on the shore, very shallow");
  return `${D("yaklaşık", "about")} ${say(Math.max(1, Math.round(-m)))} m${tahmin ? D(" (tahmin)", " (estimate)") : ""}`;
}
function uyar(yazi) {
  $("uyari").textContent = yazi; $("uyari").hidden = false;
  clearTimeout(uyar.saat); uyar.saat = setTimeout(() => { $("uyari").hidden = true; }, 5000);
}

/* KIBRIS-ZEMIN-BAS — Kıbrıs'ın deniz tabanı haritası: DFMR (Kıbrıs Balıkçılık ve Deniz Araştırmaları Dairesi), EMODnet Seabed Habitats
   üzerinden, CY005001, CC-BY 4.0. Yalnız Kıbrıs'ın güney ve batı kıyılarını, 0–250 m'yi kapsar. Tıklanan noktada ne olduğu
   haritanın sunucusuna sorulur; depoya veri eklenmez. Yalnız gösterim: model ve puan bunu kullanmaz. */
const KIBRIS = [32.2267, 34.5198, 34.1225, 35.2074]; // batı, güney, doğu, kuzey (haritanın kendi sınırı)
const kibrista = (la, lo) => lo >= KIBRIS[0] && lo <= KIBRIS[2] && la >= KIBRIS[1] && la <= KIBRIS[3];
const HABITAT = {
  1170: D("kayalık resif", "rocky reef"),
  1120: D("Posidonia çayırı (deniz çayırı)", "Posidonia meadow (seagrass)"),
  1110: D("Cymodocea çayırı (kumlu dipte deniz çayırı)", "Cymodocea meadow (seagrass on sand)"),
  8330: D("su altı mağarası", "underwater sea cave"),
  Na: D("listedeki korunan habitatlardan biri değil", "not one of the listed protected habitats"),
};
const kibrisAdres = (la, lo) => { const e = 0.001; // tıklanan noktanın çevresinde 3×3 piksellik küçük bir kare
  return "https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view_maplibrary/wms?service=WMS&version=1.3.0&request=GetFeatureInfo"
    + `&layers=cy005001&query_layers=cy005001&crs=EPSG:4326&bbox=${la - e},${lo - e},${la + e},${lo + e}&width=3&height=3&i=1&j=1&info_format=application/json&feature_count=1`; };
function kibrisZeminYaz(cevap) {
  const p = cevap && cevap.features && cevap.features.length ? cevap.features[0].properties : null;
  if (!p) return D("bu noktada harita yok", "not mapped at this point");
  const ad = HABITAT[p.hab_type] || D(`başka bir korunan habitat (kod ${p.hab_type})`, `another protected habitat (code ${p.hab_type})`);
  const pay = Number(p.comp); // karışık karelerde habitatın kapladığı pay
  return pay > 0 && pay < 1 ? `${ad}, ${D(`karedeki payı yaklaşık %${Math.round(pay * 100)}`, `about ${Math.round(pay * 100)}% of the cell`)}` : ad;
}
/* KIBRIS-ZEMIN-SON */
async function kibrisZemin(la, lo) {
  const c = await fetch(kibrisAdres(la, lo));
  if (!c.ok) throw new Error("Zemin haritası yanıt vermedi: " + c.status);
  return kibrisZeminYaz(await c.json());
}
const KZEMIN = (la, lo) => kibrista(la, lo) ? `<dt>${D("Zemin haritası", "Seabed map")}</dt><dd id="kzemin">${D("bakılıyor…", "checking…")}</dd>` : "";
const KZEMIN_NOT = (la, lo) => kibrista(la, lo) ? `<p class="soluk">${D("Bu zemin haritası yalnız Kıbrıs'ın güney ve batı kıyılarını kapsıyor.", "This seabed map covers only the southern and western coasts of Cyprus.")} ${D("Kaynak", "Source")}: <a href="https://emodnet.ec.europa.eu/geonetwork/srv/api/records/decd1149-b37e-41b5-a379-b068d9782920" target="_blank" rel="noopener">DFMR, EMODnet Seabed Habitats</a> (CC-BY 4.0).</p>` : "";
/* Bilgiler yeniden yazılırken sunucudan gelmiş derinlik ve zemin yazıları kaybolmasın. */
const GELEN = ["derin", "kzemin"];
const sakla = () => GELEN.map((id) => $(id) && $(id).textContent);
const geriKoy = (y) => GELEN.forEach((id, i) => { if ($(id) && y[i] !== null && y[i] !== undefined) $(id).textContent = y[i]; });

const zemin = (k) => { const d = [...new Set(k.map((x) => x[5]).filter(Boolean))]; return d.length ? `<dt>${D("Zemin", "Seabed")}</dt><dd>${d.join(", ")}</dd>` : ""; };
const DERIN = `<dt>${D("Derinlik", "Depth")}</dt><dd id="derin">${D("bakılıyor…", "checking…")}</dd>`;
const liste = (k, en) => `<ul>${k.slice(0, en).map((x) => `<li><span>${tarihYaz(x[3])}</span><span>${KAYNAK[x[4]]}</span></li>`).join("")}</ul>
  ${k.length > en ? `<p class="soluk">${D(`ve ${say(k.length - en)} kayıt daha`, `and ${say(k.length - en)} more records`)}</p>` : ""}`;
const yeniden = (a, b) => (a[3] < b[3] ? 1 : -1);

/* Konumun ne kadar kesin olduğu: kaydı girenin yazdığı en büyük yanılma payı. */
function kesinlik(k) {
  const m = k.map((x) => x[6]).filter((x) => x !== null);
  if (!m.length) return "";
  const b = Math.max(...m);
  return `<dt>${D("Asıl yer en çok", "True location at most")}</dt><dd>${b >= 1000 ? ondalik(b / 1000) + " km" : say(b) + " m"} ${D("ötede", "away")}</dd>`;
}

function bolgeKutusu({ la, lo, en = BOLGE_KM }) {
  const e = en / 2 / 111.2, b = e / Math.cos(la * Math.PI / 180);
  return [[lo - b, la - e], [lo + b, la + e]];
}
const bolum = (ic) => `<section>${ic}</section>`;
/* Bölgedeki turuncu noktalar batıdan doğuya sıralanır; oklar bu sırayla gezer. */
function bolgeNoktalari(b) {
  return [...new Set(icinde(bolgeKutusu(b)).map((x) => x[0] + "," + x[1]))].map((a) => a.split(",").map(Number))
    .sort((x, y) => x[1] - y[1] || x[0] - y[0]);
}
function gecisYaz(d) {
  const n = d && d.tip !== "balik" ? bolgeNoktalari(d.tip === "nokta" ? d.bolge : d) : [];
  $("gecis").hidden = !n.length;
  if (!n.length) return;
  const i = d.tip === "nokta" ? n.findIndex((x) => x[0] === d.la && x[1] === d.lo) : -1;
  $("kacinci-nokta").textContent = i < 0 ? `${n.length} ${D("nokta", "points")}` : `${i + 1} / ${n.length}`;
  $("onceki").disabled = $("sonraki").disabled = i >= 0 && n.length < 2;
}
function noktayaGec(yon) {
  const d = simdi, icte = d.tip === "nokta", bolge = icte ? d.bolge : { la: d.la, lo: d.lo, en: d.en }, n = bolgeNoktalari(bolge);
  const i = icte ? n.findIndex((x) => x[0] === d.la && x[1] === d.lo) : yon > 0 ? -1 : 0;
  const [la, lo] = n[(i + yon + n.length) % n.length], y = { tip: "nokta", la, lo, bolge };
  if (icte) { y.kat = d.kat; history.replaceState(y, ""); } else ekle(y); // oklarla gezince geri tuşu yine bölgeye döner
  goster(y);
}
$("bolge-en").oninput = (e) => bolgeEnDegistir(+e.target.value);
$("onceki").onclick = () => noktayaGec(-1);
$("sonraki").onclick = () => noktayaGec(1);
/* Bölge çerçevesinin genişliği (km): çubuktan ya da çerçevenin köşesinden. */
function bolgeEnDegistir(en) {
  en = Math.max(4, Math.min(60, Math.round(en)));
  if (en === (simdi.en || BOLGE_KM)) return;
  simdi = { ...simdi, en }; history.replaceState(simdi, "");
  const k = icinde(bolgeKutusu(simdi)).sort(yeniden);
  $("bolge-en").value = en; $("bolge-km").textContent = en + " km";
  const gelen = sakla();
  $("icerik").innerHTML = bolgeYaz(simdi, k); geriKoy(gelen);
  seritYaz(simdi, k); gecisYaz(simdi); cerceveCiz(simdi);
  clearTimeout(bolgeEnDegistir.saat);
  bolgeEnDegistir.saat = setTimeout(() => { if (simdi && simdi.tip === "bolge") { albumAc(k, simdi.la, simdi.lo); if (!suruklenen) yerlestir(simdi, sakin.matches ? 0 : 300); } }, 250);
}
/* Aslan balığının midesinden çıktığı yayınlanmış yerli balıklar (data/simulasyon_av_turleri.csv), kutunun içindeki 2016–2025 kayıtlarıyla.
   Sayılarının azaldığını gösteren veri yok; yazı bunu söylemez. */
function avYaz(b, nerede) {
  const n = VERI.av.map(() => 0);
  for (const [la, lo, t, s] of VERI.av_kayit) if (lo >= b[0][0] && lo <= b[1][0] && la >= b[0][1] && la <= b[1][1]) n[t] += s;
  // Kaydı olanlar çoktan aza; olmayanlar yazılmaz. Hiçbirinin kaydı yoksa hepsi kısa bilgisiyle
  const var_ = VERI.av.map((a, i) => [...a, n[i]]).filter((a) => a[4]).sort((a, b) => b[4] - a[4]);
  const satir = (var_.length ? var_ : VERI.av).map(([ad, bilimsel, , kanit, s]) => `<li><b>${ad}</b> <i lang="la">${bilimsel}</i>${s ? `<span>${say(s)} ${D("kayıt", s === 1 ? "record" : "records")}</span>` : ""}<p>${kanit}</p></li>`).join("");
  const kaynak = new Map(VERI.av.flatMap(([, , k]) => k.map(([ad, yer, doi]) => [doi, `<a href="https://doi.org/${doi}" target="_blank" rel="noopener">${ad}</a> (${yer})`])));
  return bolum(`<h3>${D(`${nerede} risk altına girebilecek yerli balıklar`, `Native fish that could be at risk in the ${nerede === "Bölgede" ? "area" : "frame"}`)}</h3>${var_.length ? "" : `<p>${D("Burada hiçbirinin kaydı yok.", "None of them has a record here.")}</p>`}<ul class="av">${satir}</ul>
    <p class="soluk">${D("Aslan balığının midesinden çıkan türler. Burada azaldıklarını söylemiyorum, bunu gösteren bir sayım yok. Kayıt yoksa balık yok demek de değil.", "Species found in lionfish stomachs. I am not saying they are declining here; there is no count that shows this. No record does not mean no fish either.")}</p>
    <p class="soluk">${D("Kaynak", "Source")}: ${[...kaynak.values()].join(", ")}</p>`);
}
function bolgeYaz(d, k) {
  return (k.length ? "" : bolum(`<p>${D("Burada kayıt yok. Bu, balık olmadığı anlamına gelmez; kimse bildirmemiş olabilir.", "No records here. This does not mean there are no fish; nobody may have reported them.")}</p>`))
    + onceYaz(d, k) + puanYaz(d) + avYaz(bolgeKutusu(d), "Bölgede") + kisYaz(d) + (k.length ? yilGrafigi(k) + ayGrafigi(k) : "")
    + bolum(`<dl>${k.length ? `<dt>${D("Son görülme", "Last seen")}</dt><dd>${tarihYaz(k[0][3])}</dd>` : ""}<dt>${D("Derinlik (ortada)", "Depth (at the centre)")}</dt><dd id="derin">${D("bakılıyor…", "checking…")}</dd>${KZEMIN(d.la, d.lo)}${zemin(k)}</dl>${KZEMIN_NOT(d.la, d.lo)}`);
}
function noktaYaz(d, k) {
  const c = icinde(bolgeKutusu(d.bolge)), ilk = Math.min(...c.map((x) => x[2])), buIlk = Math.min(...k.map((x) => x[2]));
  const yer = c.length === k.length ? "" : buIlk === ilk ? D("Bölgede ilk bildirilen yerlerden biri burası.", "This is one of the first places reported in the area.")
    : D(`Bölgedeki ilk kayıttan ${buIlk - ilk} yıl sonra bildirilmiş.`, `Reported ${buIlk - ilk} ${buIlk - ilk === 1 ? "year" : "years"} after the first record in the area.`);
  return bolum(`<h3>${D("Ne zaman görülmüş?", "When was it seen?")}</h3>${liste(k, 6)}${yer ? `<p>${yer}</p>` : ""}`)
    + bolum(`<h3>${D("Tam yeri", "Exact location")}</h3><dl>${DERIN}${KZEMIN(d.la, d.lo)}${zemin(k)}${kesinlik(k)}</dl>${KZEMIN_NOT(d.la, d.lo)}
      <p class="soluk">${D("Derinliği yazılı yayın kayıtlarının yarısı 15 metreden sığ, neredeyse hepsi 50 metreden sığ.", "Of the publication records with a depth, half are shallower than 15 metres and nearly all shallower than 50 metres.")}</p>
      <p><a href="https://www.google.com/maps/search/?api=1&query=${d.la},${d.lo}" target="_blank" rel="noopener">${D("Google Haritalar'da aç", "Open in Google Maps")}</a></p>`)
    + puanYaz(d) + kisYaz(d);
}

/* Balık koyma: puan ikinci denemenin rastgele ormanından (data/senaryo_hucre.csv), nedenler data/simulasyon_neden.csv'den.
   VERI.hucre satırı: [enlem, boylam, kış °C, puan, uygun mu, Marmara mı, [[düzey, katkı], ...]]; nedenler NEDEN sırasında. */
const NEDEN = [
  D(["Kışı soğuk", "Kışı ne ılık ne soğuk", "Kışı ılık"], ["Cold winter", "Neither mild nor cold winter", "Mild winter"]),
  D(["Yazı serin", "Yazı ne serin ne sıcak", "Yazı sıcak"], ["Cool summer", "Neither cool nor hot summer", "Hot summer"]),
  D(["Sığ alanı az", "Sığ alanı orta", "Sığ alanı bol"], ["Little shallow area", "Some shallow area", "Plenty of shallow area"]),
  D(["Suyu az tuzlu", "Suyu orta tuzlu", "Suyu çok tuzlu"], ["Low-salinity water", "Medium-salinity water", "High-salinity water"]),
  D(["Suda bitkisel plankton az", "Suda bitkisel plankton orta", "Suda bitkisel plankton bol"], ["Little phytoplankton in the water", "Some phytoplankton in the water", "Plenty of phytoplankton in the water"]),
];
const HUCRE = 0.125; // hesap karesinin yarısı (derece)
/* Senaryo: suyun sıcaklık farkı (°C). Puanlar data/simulasyon_isinma.csv'de adım adım hazır; VERI.hucre'nin 7., 8. ve 9. alanı. */
let fark = 0;
const adim = () => Math.round((fark + 1) / 0.25);
const puanAl = (h) => h[7][adim()], uygunAl = (h) => h[8][adim()];
const farkYaz = () => (fark ? D(`${Math.abs(fark).toLocaleString(YEREL)} °C daha ${fark > 0 ? "sıcak" : "soğuk"}`, `${Math.abs(fark).toLocaleString(YEREL)} °C ${fark > 0 ? "warmer" : "colder"}`) : D("bugünkü gibi", "as today"));
const senaryoNotu = (bugun) => (fark ? `<p class="soluk">${D(`Su ${farkYaz()} olursa. Bugünkü puanı ${bugun}.`, `If the water is ${farkYaz()}. Today's score: ${bugun}.`)}</p>` : "");
const balikHucresi = (d) => yakinHucre(d.la, d.lo, 20);
/* Kıyının kayıtları: en yakın kıyı karesi bu olan, 33 km içindeki kayıtlar. Analiz (04_analiz.nearest_cell) açık deniz
   karelerini de saydığından burada kayıtlı kare biraz fazladır (189; analizde 172). */
let hucreKayit = null;
function kareninKayitlari(h) {
  if (!hucreKayit) {
    hucreKayit = new Map(VERI.hucre.map((x) => [x, []]));
    for (const k of VERI.kayit) { const y = yakinHucre(k[0], k[1], 33.3); if (y) hucreKayit.get(y).push(k); }
  }
  return hucreKayit.get(h);
}
const icinde = (b) => VERI.kayit.filter((x) => x[1] >= b[0][0] && x[1] <= b[1][0] && x[0] >= b[0][1] && x[0] <= b[1][1]);
function nedenYaz(n) {
  const s = n.map(([duzey, katki], i) => ({ ad: NEDEN[i][duzey], katki })).sort((a, b) => Math.abs(b.katki) - Math.abs(a.katki));
  const satir = s.map(({ ad, katki }) => {
    const b = Math.abs(katki);
    const c = b < 2 ? D("pek etkilemiyor", "hardly matters") : D(`puanı ${b >= 8 ? "çok" : "biraz"} ${katki > 0 ? "artırıyor" : "düşürüyor"}`, `${katki > 0 ? "raises" : "lowers"} the score ${b >= 8 ? "a lot" : "a little"}`);
    return `<li class="${katki > 0 ? "arti" : "eksi"}"><span>${ad}</span><i role="img" aria-label="${c}" title="${c}" style="--boy:${Math.min(100, b / 28 * 100)}%"></i></li>`;
  }).join("");
  return `<ul class="neden"><li class="bas" aria-hidden="true"><span></span><span><span>${D("düşürüyor", "lowers")}</span><span>${D("artırıyor", "raises")}</span></span></li>${satir}</ul>`;
}
/* 0–100 cetveli: üstte buranın puanı, altta balığın görüldüğü kıyıların ortası. */
function cetvel(puan) {
  const x = (p) => 4 + p * 2.8, o = VERI.puan_ortanca;
  const cizik = [0, 25, 50, 75, 100].map((p) => `<path d="M${x(p)} 14v6"/>`).join("");
  return `<svg class="olcek" viewBox="0 0 288 40" aria-hidden="true"><g stroke="#8a99a5" fill="none"><path d="M4 17H284"/>${cizik}</g>
    <path d="M${x(puan)} 15l-6-10h12z" fill="#c8481a"/><path d="M${x(o)} 19l-4 7h8z" fill="#5b6b78"/>
    <text x="${Math.min(284, x(o) + 60)}" y="37" text-anchor="end">${D("görüldüğü yerlerin ortası", "middle of where it was seen")}: ${o}</text></svg>`;
}
/* Çerçeve 1, 3, 5 ya da 7 kare genişliğinde olabilir; içindeki kıyı karelerinin ortalaması alınır. */
const BOYLAR = [1, 3, 5, 7];
const yari = (d) => HUCRE * (d.kare || 1);
const cerceve = (d) => [[d.lo - yari(d), d.la - yari(d)], [d.lo + yari(d), d.la + yari(d)]];
function balikOzeti(d) {
  const h = balikHucresi(d);
  if (!h) return null;
  const c = VERI.hucre.filter((x) => Math.abs(x[0] - d.la) < yari(d) && Math.abs(x[1] - d.lo) < yari(d));
  const ort = (f) => c.reduce((t, x) => t + f(x), 0) / c.length;
  return { n: c.length, uygunlar: c.filter(uygunAl).length, kayit: c.flatMap(kareninKayitlari),
    bugun: Math.round(ort((x) => x[3])), disi: c.some((x) => x[9][adim()]),
    h: [h[0], h[1], ort((x) => x[2]) + fark, Math.round(ort(puanAl)), ort(uygunAl) >= 0.5, c.some((x) => x[5]),
      NEDEN.map((_, i) => [Math.round(ort((x) => x[6][i][0])), ort((x) => x[6][i][1])])] };
}
function gercekYaz(h, k) {
  const [, , , puan, uygun, marmara] = h;
  if (k.length) {
    const ilk = Math.min(...k.map((x) => x[2]));
    return `<p>${D(`Evet, <b>${say(k.length)} kayıt</b> var, ilki ${ilk}.`, `Yes, there ${k.length === 1 ? "is" : "are"} <b>${say(k.length)} ${k.length === 1 ? "record" : "records"}</b>, the first in ${ilk}.`)}</p>
      ${uygun ? "" : `<p class='dikkat'>${D("Model burayı uygun bulmuyor ama balık burada görülmüş. Yani puan burada fazla düşük olabilir.", "The model does not find this place suitable, but the fish has been seen here. So the score may be too low here.")}</p>`}`;
  }
  return `<p>${D("Bu kıyıda kayıt yok.", "No records on this coast.")} ${uygun ? D("Balık henüz gelmemiş ya da kimse bildirmemiş olabilir.", "The fish may not have arrived yet, or nobody may have reported it.") : ""}</p>
    ${!uygun && !marmara && h[0] > 39.1 ? `<p class='dikkat'>${D("Model Kuzey Ege'ye fazla düşük puan veriyor: uygun bulmadığı yerlerde de balık görüldü.", "The model gives the North Aegean too low a score: the fish has also been seen in places it does not find suitable.")}</p>` : ""}`;
}
/* Hesapta karesi olmayan yer: açık deniz ya da eksik kalmış bir kıyı parçası; hangisi olduğu bilinmez, ikisi de söylenmez. */
function uzakYaz(d) {
  const y = yakinHucre(d.la, d.lo, 50);
  if (!y) return `<p>${D("Burası kıyıdan uzak. Model yalnız kıyıları biliyor, o yüzden burası için puan yok.", "This place is far from the coast. The model only knows coasts, so there is no score for here.")}</p>`;
  const km = Math.round(new maplibregl.LngLat(d.lo, d.la).distanceTo(new maplibregl.LngLat(y[1], y[0])) / 1000);
  return `<p>${D("Buranın kendi puanı yok, çünkü bu parça hesaba girmedi.", "This place has no score of its own, because this stretch was not part of the calculation.")}</p><p>${D(`Hesaptaki en yakın kıyı ${km} km ötede, puanı`, `The nearest coast in the calculation is ${km} km away, with a score of`)} <b>${Math.round(puanAl(y))}</b> / 100.</p>${senaryoNotu(y[3])}`;
}
function balikYaz(d) {
  const o = balikOzeti(d), alt = `<p class="soluk">${D("Balık resmi", "Fish image")}: <span class="balik-kunye"></span></p>`;
  if (!o) return bolum(`${uzakYaz(d)}
    <dl>${DERIN}</dl>${alt}`);
  const { h, n, uygunlar, kayit, bugun, disi } = o;
  return bolum(`<p class="puan"><b>${h[3]}</b> / 100</p>${cetvel(h[3])}${senaryoNotu(bugun)}
    ${fark && disi ? `<p class="dikkat">${D("Bu sıcaklık modelin bugüne kadar gördüğü aralığın dışında. Buradaki puana güvenmeyin.", "This temperature is outside the range the model has seen so far. Do not trust the score here.")}</p>` : ""}
    ${n > 1 ? `<p>${D(`Çerçevedeki ${n} kıyı karesinin ortalaması. Model bunların ${uygunlar} tanesini uygun buluyor.`, `Average of the ${n} coastal cells in the frame. The model finds ${uygunlar} of them suitable.`)}</p>` : `<p>${D(`Model burayı ${h[4] ? "uygun buluyor" : "uygun bulmuyor"}.`, `The model ${h[4] ? "finds" : "does not find"} this place suitable.`)}</p>`}
    <label class="boy">${D("Çerçeve", "Frame")} <input id="boy" type="range" min="0" max="${BOYLAR.length - 1}" value="${BOYLAR.indexOf(d.kare || 1)}"> <span>${25 * (d.kare || 1)} km</span></label>`)
    + bolum(`<h3>${D("Neden?", "Why?")} <span class="soluk">(${D("öbür kıyılara göre", "compared with other coasts")}${fark ? D(", bugünkü su", ", today's water") : ""})</span></h3>${nedenYaz(h[6])}`)
    + avYaz(cerceve(d), "Çerçevede") + bolum(`<h3>${D("Gerçekte görülmüş mü?", "Has it actually been seen?")}</h3>${gercekYaz(h, kayit)}
    <p>${D(`Kışın en soğuk ayında su ${ondalik(h[2])} °C.`, `In the coldest winter month the water is ${ondalik(h[2])} °C.`)}</p>
    <details><summary>${D("Bu puan ne demek?", "What does this score mean?")}</summary><p>${D('Kıyının, balığın görüldüğü yerlere ne kadar benzediğini gösterir. "Balık burada olur" ihtimali değildir.', 'It shows how much the coast resembles places where the fish has been seen. It is not the probability that "the fish will be here".')}</p>
      <p>${D("Çerçevenin tamamı içindir, tek bir nokta için değil. Akıntıları ve avcıları hesaba katmaz.", "It is for the whole frame, not a single point. It does not take currents or predators into account.")}</p>${alt}</details>`);
}

/* Fotoğraflar: seçili yerdeki kayıtlarınkiler; fotoğrafı yoksa başka yerden bir balık,
   kaydı da yoksa deniz dibi; bu ikisinde "TEMSİLİ" yazar (canli.js).
   Çeken adları dışarıdan geldiği için yalnız textContent ile yazılır. */
VERI.kayit.forEach((k, i) => { k.no = i; });
let album = [], hangi = 0;
function albumAc(k, la, lo) {
  album = k.flatMap((x) => (VERI.foto[x.no] || []).map((f) => ({ f, k: x })));
  if (!k.length) { const m = yereGore(MANZARA, la, lo); album = [{ f: m.f, k: null, ne: m.ne }]; }
  else if (!album.length) { const t = temsiliSec(la, lo); album = [{ f: t.f, k: null, t }]; }
  hangi = 0; fotoGoster();
}
function fotoGoster() {
  const { f, k, t, ne } = album[hangi], [adres, ceken, lisans, no] = f;
  $("resim").src = adres;
  $("resim").alt = k ? `${D("Aslan balığı", "Lionfish")}, ${tarihYaz(k[3])}` : ne ? `${D("Su altı görüntüsü", "Underwater view")}: ${ne}` : D("Aslan balığı, temsili fotoğraf", "Lionfish, illustrative photo");
  $("temsili").hidden = !!k;
  $("gez").hidden = album.length < 2;
  $("kacinci").textContent = `${hangi + 1} / ${album.length}`;
  $("ne-zaman").textContent = k ? `${D("Burada çekildi", "Taken here")}: ${tarihYaz(k[3])}`
    : ne ? D(`Burada aslan balığı kaydı yok. Görüntü Yunanistan kıyılarından: ${ne}.`, `No lionfish records here. The view is from the coast of Greece: ${ne}.`) : D("Bu yerden fotoğraf yok. Bu balık başka bir yerde çekildi.", "No photo from this place. This fish was photographed somewhere else.");
  const a = document.createElement("a");
  a.href = "https://www.gbif.org/occurrence/" + encodeURIComponent(no);
  a.target = "_blank"; a.rel = "noopener"; a.textContent = D("kayıt sayfası", "record page");
  $("kunye").replaceChildren(`${D("Fotoğraf", "Photo")}: ${ceken}, ${lisans} · `, a);
  if (t && !sakin.matches) canli.basla(t, () => $("kunye").append(D(" · yüzgeçler hafifçe hareketlendirildi", " · fins gently animated")));
  else canli.dur();
}
$("resim").onerror = () => { $("ne-zaman").textContent = D("Fotoğraf yüklenemedi.", "The photo could not be loaded."); };
const gez = (n) => { hangi = (hangi + n + album.length) % album.length; fotoGoster(); };
$("once").onclick = () => gez(-1);
$("sonra").onclick = () => gez(1);

/* Seçili yeri kutuların arasında kalan boş alana yerleştirir. */
function yerlestir(d, sure) {
  if (!d) { harita.fitBounds(SINIR, { padding: { ...SINIR_BOSLUK, bottom: $("serit").offsetHeight + yuk + 10 }, duration: sure }); return; }
  const padding = { top: 30, bottom: Math.min($("serit").offsetHeight + yuk + 30, innerHeight - 150), left: 40, right: 40 + yanYer() };
  if (d.tip === "bolge") { harita.fitBounds(bolgeKutusu(d), { padding, maxZoom: 10.5, duration: sure }); return; }
  const z = harita.getZoom(), yakin = d.tip === "nokta" ? 12.5 : z >= 6.5 && z <= 9.5 ? z : 7.7;
  harita.fitBounds([[d.lo, d.la], [d.lo, d.la]], { padding, maxZoom: yakin, duration: sure });
}
/* Alt ekran: kullanıcının değiştirebildiği ayarlar (senaryo). Yerin bilgileri burada değil, yan ekranda durur. */
const telefon = () => innerWidth < 600;
let yuk = 0, sonAcik = 0, elle = false; // elle: boyu kullanıcı ayarladı
const enCok = () => innerHeight - $("serit").offsetHeight; // istenirse ekranın tepesine kadar
function yukAyarla(y) {
  yuk = Math.round(Math.max(0, Math.min(enCok(), y)));
  document.body.style.setProperty("--yuk", yuk + "px");
  document.body.style.setProperty("--alt", $("serit").offsetHeight + yuk + "px");
  const acik = yuk > 0;
  $("ic").inert = !acik;
  document.body.classList.toggle("senaryo", acik);
  $("tut").setAttribute("aria-expanded", String(acik));
  $("tut").textContent = acik ? D("Senaryoyu kapat", "Close the scenario") : D("Senaryo kur", "Set up a scenario");
}
function boyBirak(y) {
  yukAyarla(y < 50 ? 0 : y);
  if (yuk) sonAcik = yuk;
  if (!yuk) kipSec("uygun");
  if (!yuk && fark) { fark = 0; $("isi").value = 0; tazele(); } // kapanınca bugüne dönülür
  senaryoYaz();
  yerlestir(simdi, sakin.matches ? 0 : 300);
}
const senaryoBoyu = () => Math.min($("senaryo").offsetHeight, telefon() ? innerHeight * 0.36 : 1e4); // telefonda harita da görünsün
$("tut").onclick = () => boyBirak(yuk ? 0 : elle ? sonAcik : senaryoBoyu());
$("tut").onkeydown = (e) => {
  const f = { ArrowUp: 60, ArrowDown: -60 }[e.key];
  if (f && yuk) { e.preventDefault(); boyBirak(yuk + f); }
};
/* Senaryonun sonucu yazıyla verilir. "Renklendir" kutucuğu işaretliyse kıyı kareleri de boyanır; değilse yalnız turuncu noktalar
   ve (2025'ten sonra) modelin halkaları görünür. Kareler ancak bir senaryo kurulunca çıkar (sıcaklık değişince ya da yayılmada). */
const kareCiz = (l) => harita.getSource("kareler").setData({ type: "FeatureCollection", features: l.map(([[y, x], d, soluk]) => {
  const r = HUCRE;
  return { type: "Feature", properties: { d, soluk }, geometry: { type: "Polygon", coordinates: [[[x - r, y - r], [x + r, y - r], [x + r, y + r], [x - r, y + r], [x - r, y - r]]] } };
}) });
/* yeşil: ikisinde de var, sarı: yalnız yenide (senaryo ya da model), pembe: yalnız eskide (bugün ya da gerçek) */
const tur = (eski, yeni) => (yeni ? (eski ? "uygun" : "yeni") : eski ? "kayip" : null);
const halkalar = (h) => harita.getSource("kiyi").setData({ type: "FeatureCollection",
  features: h.map(([la, lo]) => ({ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: [lo, la] } })) });
/* Yıl yıl yayılma (scripts/simulasyon_yayilim.py); VERI.hucre'nin 10. alanı [ilk kayıt yılı, modeldeki yıl, bakılmış mı],
   11. alanı 2025'ten sonra modelde dolduğu yıl (sıcaklık adımı başına). */
const SON_YIL = 2025;
let yayilma = false, yil = 2012, oynuyor = null;
let renk = true;
try { renk = localStorage.getItem("renk") !== "0"; } catch { /* gizli pencere */ }
$("renk").checked = renk;
$("renk").onchange = (e) => {
  renk = e.target.checked; senaryoYaz();
  try { localStorage.setItem("renk", renk ? "1" : "0"); } catch { /* gizli pencere: hatırlanmaz */ }
};
function senaryoYaz() {
  $("isi-yazi").textContent = farkYaz(); $("isi").setAttribute("aria-valuetext", farkYaz());
  $("yil-yazi").textContent = yil; $("yil").value = yil;
  const say_ = (f) => VERI.hucre.filter(f).length, oldu = (y) => y > 0 && y <= yil;
  let halka = [], yazi, kare = [];
  const say2 = (ad) => kare.filter(([, d, soluk]) => d === ad && !(yayilma && soluk)).length;
  if (!yayilma) {
    const disi = say_((h) => h[9][adim()]);
    if (fark) kare = VERI.hucre.map((h) => [h, tur(h[4], uygunAl(h)), h[9][adim()]]).filter((x) => x[1]);
    yazi = D(`<p>${VERI.hucre.length} kıyı parçasının <b>${say_(uygunAl)}</b> tanesi balığa uygun${fark ? `. Bugün ${say_((h) => h[4])}` : ""}.</p>`, `<p><b>${say_(uygunAl)}</b> of ${VERI.hucre.length} coastal cells are suitable for the fish${fark ? `. Today: ${say_((h) => h[4])}` : ""}.</p>`)
      + (fark ? D(`<p><b class="yeni">${say2("yeni")}</b> yer yeni uygun oluyor, <b class="kayip">${say2("kayip")}</b> yer artık uygun olmuyor.</p><p class="soluk">Bu bir ihtimal, kesin değil. Model "ne kadar sıcak, o kadar uygun" diye düz bir kural izlemiyor; bu yüzden bazı yerlerde sonuç beklenenin tersine çıkabiliyor. ${disi} yerde su, modelin bugüne kadar görmediği kadar ${fark > 0 ? "sıcak" : "soğuk"} oluyor.</p>`, `<p><b class="yeni">${say2("yeni")}</b> places become newly suitable, <b class="kayip">${say2("kayip")}</b> places are no longer suitable.</p><p class="soluk">This is a possibility, not a certainty. The model does not follow a simple “warmer means more suitable” rule, so some places can change the opposite way to what you would expect. In ${disi} places the water becomes ${fark > 0 ? "warmer" : "colder"} than anything the model has seen so far.</p>`)
        : `<p class="soluk">${D("Denizi ısıtmak için sürgüyü sağa, soğutmak için sola çekin. Haritada bir yer açıksa o kıyının uygunluk puanı da değişir.", "Drag the slider right to warm the sea, left to cool it. If a place is open on the map, that coast's suitability score changes too.")}</p>`);
  } else if (yil <= SON_YIL) {
    kare = VERI.hucre.map((h) => [h, tur(oldu(h[10][0]), oldu(h[10][1])), h[10][2] ? 0 : 1]).filter((x) => x[1]);
    const iki = say2("uygun"), g = iki + say2("kayip"), m = iki + say2("yeni");
    yazi = D(`<p>Balık gerçekte ${g} kıyı parçasında görülmüştü, model ${m} dedi. <b>${iki}</b> yerde tuttu; <b class="yeni">${m - iki}</b> yerde fazla söyledi, <b class="kayip">${g - iki}</b> yeri kaçırdı.</p>`, `<p>The fish had actually been seen in ${g} coastal cells; the model said ${m}. It was right in <b>${iki}</b> places, said too much in <b class="yeni">${m - iki}</b> and missed <b class="kayip">${g - iki}</b>.</p>`) + `
      <p class="soluk">${D(`2025'te model, gözlem yapılan kıyıların %${VERI.sinama[0]} kadarını doğru biliyor. Her yerde balık var deseydim %${VERI.sinama[1]} tutardı. Bu sonuç iyimser: modelin bir kuralını ilk sonucu gördükten sonra ekledim.`, `In 2025 the model is right for ${VERI.sinama[0]}% of the coasts that were observed. Saying “the fish is everywhere” would have scored ${VERI.sinama[1]}%. This is optimistic: I added one of the model's rules after seeing the first result.`)}</p>`;
  } else {
    halka = VERI.hucre.filter((h) => !h[10][0] && oldu(h[11][adim()]));
    kare = VERI.hucre.map((h) => [h, h[10][0] ? "uygun" : oldu(h[11][adim()]) ? "yeni" : null, 0]).filter((x) => x[1]);
    yazi = D(`<p>Balık bugün <b>${say_((h) => h[10][0])}</b> kıyı parçasında kayıtlı. Modele göre ${yil} yılına kadar <b class="yeni">${halka.length}</b> yere daha yayılabilir${renk ? "" : " (haritadaki halkalar)"}.${halka.length ? ` Bunların ${halka.filter((h) => h[12].some(Boolean)).length} tanesinde yediği bilinen yerli balıklar kayıtlı.` : ""}</p>`, `<p>Today the fish is recorded in <b>${say_((h) => h[10][0])}</b> coastal cells. According to the model, by ${yil} it could spread to <b class="yeni">${halka.length}</b> more places${renk ? "" : " (the rings on the map)"}.${halka.length ? ` In ${halka.filter((h) => h[12].some(Boolean)).length} of them, native fish it is known to eat are recorded.` : ""}</p>`) + `
      <p class="soluk">${D("Bu, gösterim amaçlı bir senaryo. Balığın hangi yeni kıyılara ulaşacağını güvenilir biçimde söyleyemiyor. Suyun sıcaklığı bu kadar kısa sürede sonucu pek değiştirmiyor.", "This is an illustrative scenario. It cannot reliably tell which new coasts the fish will reach. Over such a short time, water temperature hardly changes the result.")}</p>`;
  }
  halkalar(yuk && !renk ? halka : []);
  kareCiz(yuk && renk ? kare : []);
  $("renk-kutu").hidden = !kare.length;
  $("senaryo").classList.toggle("renkli", renk && kare.length > 0);
  $("isi-sonuc").innerHTML = yazi;
  if (yuk && !elle && senaryoBoyu() > yuk) yukAyarla(senaryoBoyu()); // yazı uzadıysa sığsın
  kayitSuz();
}
function kayitSuz() {
  harita.setFilter("kayit", simdi && simdi.tip === "nokta" ? ["==", ["get", "a"], simdi.la + "," + simdi.lo] : yayilma ? ["<=", ["get", "y"], yil] : null);
}
function dur() { clearInterval(oynuyor); oynuyor = null; $("oynat").textContent = D("Oynat", "Play"); }
$("oynat").onclick = () => {
  if (oynuyor) { dur(); return; }
  if (yil >= 2035) yil = 2012;
  $("oynat").textContent = D("Durdur", "Pause"); senaryoYaz();
  oynuyor = setInterval(() => { yil++; senaryoYaz(); if (yil >= 2035) dur(); }, 800);
};
$("yil").oninput = (e) => { dur(); yil = +e.target.value; senaryoYaz(); };
function kipSec(k) {
  dur(); yayilma = k === "yayil"; yil = 2012;
  for (const b of $("kip").children) b.setAttribute("aria-pressed", String(b.dataset.kip === k));
  $("yil-kutu").hidden = !yayilma;
  $("isi-ad").textContent = yayilma ? D("2025'ten sonra deniz suyu", "Sea water after 2025") : D("Deniz suyu", "Sea water");
}
$("kip").onclick = (e) => { const b = e.target.closest("button"); if (b) { kipSec(b.dataset.kip); senaryoYaz(); } };
$("isi").oninput = (e) => { fark = +e.target.value; senaryoYaz(); tazele(); };
/* Açık yerin bilgileri yeni sıcaklıkla yeniden yazılır; derinlik ve kaydırma yeri korunur. */
function tazele() {
  if (!simdi) return;
  const y = $("yan-ic").scrollTop, gelen = sakla();
  $("icerik").innerHTML = icerikYaz(simdi, yerKayitlari(simdi));
  geriKoy(gelen);
  if (simdi.tip === "balik") boyBagla();
  $("yan-ic").scrollTop = y;
}
/* Şeridin her yerinden çekilir, düğmelerin üstünden de: 5 pikselden az oynarsa tıklama sayılır. */
let cekis = null;
$("serit").onpointerdown = (e) => {
  if (!yuk || e.button || e.target.closest("#secim")) return;
  cekis = { y: e.clientY, yuk, oldu: false };
};
addEventListener("pointermove", (e) => {
  if (!cekis) return;
  const f = cekis.y - e.clientY;
  if (!cekis.oldu) {
    if (Math.abs(f) < 5) return;
    cekis.oldu = true; $("serit").setPointerCapture(e.pointerId); document.body.classList.add("cekiliyor");
  }
  yukAyarla(cekis.yuk + f);
});
const cekisBitti = () => {
  if (!cekis) return;
  const { oldu } = cekis; cekis = null;
  if (!oldu) return;
  document.body.classList.remove("cekiliyor"); elle = yuk >= 50; boyBirak(yuk);
  const yut = (e) => { e.stopPropagation(); e.preventDefault(); };
  addEventListener("click", yut, { capture: true, once: true }); setTimeout(() => removeEventListener("click", yut, true), 50);
};
addEventListener("pointerup", cekisBitti); addEventListener("pointercancel", cekisBitti);
/* Sağdaki ayrıntı ekranı: sol kenarından sağa sola çekilir. Haritayı daraltır; telefonda bütün ekranı kaplar. */
let yanEn = 0, yanSon = 0;
const yanYer = () => (telefon() ? 0 : yanEn);
function yanAyarla(en) {
  yanEn = telefon() ? (en ? innerWidth : 0) : Math.round(Math.max(0, Math.min(innerWidth - 330, en))); // telefonda bütün ekran
  $("yan").hidden = !yanEn;
  document.body.style.setProperty("--yan", yanEn + "px");
  document.body.style.setProperty("--yan-yer", yanYer() + "px");
  $("yan-ac").hidden = !(simdi && !yanEn);
}
function yanBirak(en) {
  yanAyarla(en < 170 ? 0 : en);
  if (yanEn) { if (!telefon()) yanSon = yanEn; } else $("yan-ac").focus({ preventScroll: true });
  if (simdi) yerlestir(simdi, sakin.matches ? 0 : 300);
}
const yanIlk = () => yanSon || Math.max(320, Math.min(420, innerWidth * 0.26));
const yanAc = () => { yanBirak(yanIlk()); $("yan-ic").scrollTop = 0; };
$("yan-ac").onclick = yanAc;
$("yan-kapat").onclick = () => yanBirak(0);
let yanCekis = null;
$("yan-tut").onpointerdown = (e) => {
  yanCekis = { x: e.clientX, en: yanEn };
  $("yan-tut").setPointerCapture(e.pointerId); document.body.classList.add("cekiliyor");
};
$("yan-tut").onpointermove = (e) => { if (yanCekis) yanAyarla(Math.max(60, yanCekis.en + yanCekis.x - e.clientX)); };
$("yan-tut").onpointerup = $("yan-tut").onpointercancel = () => {
  if (!yanCekis) return;
  yanCekis = null; document.body.classList.remove("cekiliyor"); yanBirak(yanEn);
};
$("yan-tut").onkeydown = (e) => {
  const f = { ArrowLeft: 40, ArrowRight: -40 }[e.key];
  if (f) { e.preventDefault(); yanBirak(yanEn + f); }
};
function seritYaz(d, k) {
  const y = k ? k.map((x) => x[2]) : [], ilk = Math.min(...y), son = Math.max(...y);
  $("ad").textContent = d ? yerAdi(d.la, d.lo) : D("Aslan balığı Doğu Akdeniz'de", "Lionfish in the Eastern Mediterranean");
  $("ozet").textContent = !d ? OZET : d.tip === "balik" ? D("Balığı sürükleyin ya da denizde başka bir yere tıklayın", "Drag the fish or click somewhere else in the sea")
    : k.length ? `${say(k.length)} ${D("aslan balığı kaydı", k.length === 1 ? "lionfish record" : "lionfish records")}, ${ilk === son ? ilk : `${ilk}–${son}`}` : D("Aslan balığı kaydı yok", "No lionfish records");
}
const sakin = matchMedia("(prefers-reduced-motion:reduce)");

/* Haritadaki balık: sürüklenince ya da başka yere tıklanınca yeni yerin puanı gösterilir. */
const balikEl = document.createElement("div");
balikEl.className = "balik"; balikEl.setAttribute("aria-hidden", "true"); // klavyede balık Enter ile taşınır
balikEl.innerHTML = `<img class='secili-balik' alt='${D("Haritaya koyduğunuz aslan balığı", "The lionfish you placed on the map")}' draggable='false'>`;
const balik = new maplibregl.Marker({ element: balikEl, draggable: true });
/* Balığın boyu çerçeveye göre değişir, hep içinde kalır; dar ekranda ekranın yarısını pek geçmez. */
function balikBoyu() {
  if (!simdi || simdi.tip !== "balik") return;
  const [a, b] = cerceve(simdi), en = harita.project(b).x - harita.project(a).x;
  balikEl.style.setProperty("--en", (balikHucresi(simdi) ? Math.max(18, Math.min(260, en * 0.8, harita.getContainer().clientWidth * 0.55)) : 80) + "px");
}
harita.on("move", balikBoyu);
/* Çerçevenin sağ alt köşesi: çekilince çerçeve (ve balık) büyür, puan yeniden hesaplanır. */
const tutamacEl = document.createElement("div");
tutamacEl.className = "tutamac"; tutamacEl.setAttribute("aria-hidden", "true"); // klavyede çerçeve çubuğu var tutamacEl.title = D("Çerçeveyi büyütmek için çekin", "Drag to enlarge the frame");
const tutamac = new maplibregl.Marker({ element: tutamacEl, draggable: true });
function cerceveCiz(d) {
  const var_ = d.tip === "balik" && balikHucresi(d);
  if (var_ || d.tip === "bolge") { const [a, b] = var_ ? cerceve(d) : bolgeKutusu(d); if (!suruklenen) tutamac.setLngLat([b[0], a[1]]).addTo(harita); } else tutamac.remove();
  const b = d.tip === "balik" ? cerceve(d) : bolgeKutusu(d);
  harita.getSource("secili").setData(d.tip === "nokta" || (d.tip === "balik" && !var_) ? BOS : { type: "Feature", properties: {},
    geometry: { type: "Polygon", coordinates: [[b[0], [b[1][0], b[0][1]], b[1], [b[0][0], b[1][1]], b[0]]] } });
}
function boyDegistir(kare) {
  if (kare === (simdi.kare || 1)) return;
  simdi = { ...simdi, kare }; history.replaceState(simdi, "");
  const odak = document.activeElement && document.activeElement.id === "boy", y = $("yan-ic").scrollTop;
  $("icerik").innerHTML = balikYaz(simdi); boyBagla();
  if (odak) $("boy").focus();
  $("yan-ic").scrollTop = y;
  if (!suruklenen) cerceveCiz(simdi);
  balikBoyu();
}
function boyBagla() { secimCiz(); if ($("boy")) $("boy").onchange = (e) => boyDegistir(BOYLAR[+e.target.value]); }
let suruklenen = false;
tutamac.on("drag", () => {
  suruklenen = true;
  const { lat, lng } = tutamac.getLngLat();
  if (simdi.tip === "bolge") { bolgeEnDegistir(2 * 111.2 * Math.max((lng - simdi.lo) * Math.cos(simdi.la * Math.PI / 180), simdi.la - lat)); return; }
  const k = Math.max(lng - simdi.lo, simdi.la - lat) / HUCRE;
  boyDegistir(BOYLAR.reduce((a, b) => (Math.abs(b - k) < Math.abs(a - k) ? b : a)));
});
tutamac.on("dragend", () => { suruklenen = false; cerceveCiz(simdi); if (simdi.tip === "bolge") yerlestir(simdi, sakin.matches ? 0 : 300); });
/* Balık seçimi: okla açılan küçük resimler. Seçim bu tarayıcıda hatırlanır. */
let balikNo = 1;
function balikSec(i) {
  balikNo = TEMSILI[i] ? i : 1;
  try { localStorage.setItem("balik", balikNo); } catch { /* gizli pencere: hatırlanmaz */ }
  document.body.style.setProperty("--imlec", `url(${new URL(`imlec${balikNo}.png`, location.href)}) 32 22`);
  balikEl.querySelector("img").src = `balik${balikNo}.png`;
  secimCiz();
}
function secimCiz() {
  const [, ceken, lisans] = TEMSILI[balikNo].f;
  document.querySelector("#koy img").src = `imlec${balikNo}.png`;
  for (const e of document.querySelectorAll(".balik-kunye")) e.textContent = `${ceken}, ${lisans}, ${D("arka planı çıkarıldı", "background removed")}`;
  for (const e of document.querySelectorAll("#secim button")) e.setAttribute("aria-pressed", String(+e.dataset.no === balikNo));
}
function secimKapat() { $("secim").hidden = true; $("sec-ac").setAttribute("aria-expanded", "false"); }
document.addEventListener("click", (e) => {
  const sec = e.target.closest("#secim button");
  if (sec) balikSec(+sec.dataset.no);
  const ac = e.target.closest("#sec-ac") && $("secim").hidden;
  secimKapat();
  if (!ac) return;
  $("secim").innerHTML = TEMSILI.map((t, i) => `<button type="button" data-no="${i}" aria-label="${D(`${i + 1}. balık`, `Fish ${i + 1}`)}"><img src="imlec${i}.png" alt=""></button>`).join("");
  $("secim").hidden = false; $("sec-ac").setAttribute("aria-expanded", "true"); secimCiz();
});
let koyma = false;
function koymaAyarla(acik) {
  koyma = acik;
  document.body.classList.toggle("koyma", acik);
  $("koy").querySelector("span").textContent = acik ? D("Vazgeç", "Cancel") : D("Balık koy", "Place a fish");
  nisanYaz();
  if (acik) $("ozet").textContent = D("Balık nereye bırakılsın? Denizde bir yere tıklayın.", "Where should the fish go? Click somewhere in the sea."); else if (!simdi) $("ozet").textContent = OZET;
}
$("koy").onclick = async (e) => {
  const klavye = e.detail === 0; // düğme gizlenecek: klavyede odak haritaya geçer
  if (simdi && simdi.tip !== "balik") {
    if (klavye) harita.getCanvas().focus();
    if (await balikKoy(simdi.la, simdi.lo, !balikHucresi(simdi)) && klavye) duyur(durum());
    return;
  }
  koymaAyarla(!koyma);
  if (koyma && klavye) { // klavyeyle basıldı: yer seçmek için haritaya geçilir
    harita.getCanvas().focus();
    duyur(D("Balık nereye bırakılsın? Haritayı oklarla kaydırıp Enter'a basın.", "Where should the fish go? Move the map with the arrow keys and press Enter."));
  }
};
async function karaMi(la, lo) {
  try { const { m } = await derinlik(la, lo); return m === null || m >= 0; } catch { return false; /* servis yanıt vermedi: yine de göster */ }
}
async function balikKoy(la, lo, bak = true) { // bak: tıklanan yer kara mı diye bakılsın
  const no = ++sira, kara = bak && await karaMi(la, lo);
  if (no !== sira) return; // bu arada başka yere tıklandı
  if (kara) {
    if (simdi && simdi.tip === "balik") goster(simdi, false); // balık eski yerine döner
    uyar(D("Burası kara. Balığı denize bırakın.", "This is land. Place the fish in the sea.")); return false;
  }
  const h = yakinHucre(la, lo, 20), d = { tip: "balik", la: h ? h[0] : la, lo: h ? h[1] : lo }; // balık karenin ortasına oturur
  if (simdi && simdi.tip === "balik") { d.kat = simdi.kat; d.kare = simdi.kare; history.replaceState(d, ""); simdi = d; } else ekle(d);
  goster(d);
  return true;
}
balik.on("dragend", () => { const { lat, lng } = balik.getLngLat(); balikKoy(lat, lng); });

/* Görünümler: null = bütün harita, "bolge" = kare, "nokta" = tek nokta, "balik" = konan balığın puanı.
   Tarayıcının geri tuşu da çalışsın diye her görünüm geçmişe eklenir. */
const yerKayitlari = (d) => (d.tip === "nokta" ? VERI.kayit.filter((x) => x[0] === d.la && x[1] === d.lo) : icinde(bolgeKutusu(d))).sort(yeniden);
const icerikYaz = (d, k) => (d.tip === "balik" ? balikYaz(d) : d.tip === "nokta" ? noktaYaz(d, k) : bolgeYaz(d, k));
let simdi = null, sonTip = null; // sonTip: ekranda en son gösterilen görünüm
function goster(d, uc = true) {
  const no = ++sira, gezinti = sonTip && d && (sonTip === d.tip); // noktadan noktaya, balıktan balığa: ekran olduğu gibi kalır
  const yanYeni = d && !telefon() ? // telefonda önce harita görünür, bilgi istenince açılır
    (gezinti ? yanEn : yanIlk()) : 0;
  simdi = d; sonTip = d && d.tip;
  koymaAyarla(false); yanAyarla(yanYeni); gecisYaz(d);
  if (d && d.tip === "balik") { balik.setLngLat([d.lo, d.la]).addTo(harita); balikBoyu(); } else balik.remove();
  for (const i of ["geri", "tumu"]) $(i).hidden = !d;
  $("koy").hidden = !!d && d.tip === "balik";
  document.body.classList.toggle("acik", !!d);
  kayitSuz();
  if (!d) {
    canli.dur(); tutamac.remove(); seritYaz(null); yukAyarla(yuk);
    harita.getSource("secili").setData(BOS);
    nisanYaz();
    if (uc) yerlestir(null, sakin.matches ? 0 : 1500);
    return;
  }
    cerceveCiz(d);
  const k = yerKayitlari(d);
  $("icerik").innerHTML = icerikYaz(d, k);
  $("yan-baslik").textContent = (EN ? { bolge: "Area", nokta: "Point", balik: "The fish's score" } : { bolge: "Bölge", nokta: "Nokta", balik: "Balığın puanı" })[d.tip];
  $("ayar").hidden = d.tip !== "bolge";
  $("bolge-en").value = d.en || BOLGE_KM; $("bolge-km").textContent = (d.en || BOLGE_KM) + " km";
  $("icerik").getAnimations().forEach((a) => a.cancel());
  if (!sakin.matches) $("icerik").animate([{ opacity: 0 }, { opacity: 1 }], 250);
  seritYaz(d, k);
  yukAyarla(yuk);
  if (d.tip === "balik") { canli.dur(); $("foto").hidden = true; boyBagla(); } else { $("foto").hidden = false; albumAc(k, d.la, d.lo); }
  $("yan-ic").scrollTop = 0;
  nisanYaz();
  if (uc) yerlestir(d, sakin.matches ? 0 : 1800);
  if ($("derin")) derinlik(d.la, d.lo).then(derinlikYaz, () => D("alınamadı", "unavailable")).then((y) => { if (no === sira) $("derin").textContent = y; });
  if ($("kzemin")) kibrisZemin(d.la, d.lo).catch(() => D("alınamadı", "unavailable")).then((y) => { if (no === sira && $("kzemin")) $("kzemin").textContent = y; });
}
function ekle(d) { d.kat = (simdi ? simdi.kat : 0) + 1; history.pushState(d, ""); simdi = d; }
history.replaceState(null, "");
addEventListener("popstate", (e) => { goster(e.state); if (haritadaMi()) duyur(durum()); });
const hepsineDon = () => { if (simdi) history.go(-simdi.kat); };
$("geri").onclick = () => history.back();
$("tumu").onclick = hepsineDon;
addEventListener("keydown", (e) => { if (e.key !== "Escape") return;
  if (!$("secim").hidden) { secimKapat(); return; }
  if (koyma) koymaAyarla(false); else if (yanEn) { const h = haritadaMi(); yanBirak(0); if (h) harita.getCanvas().focus(); } else if (simdi) history.back(); });
harita.on("resize", () => {
  yukAyarla(yuk); yanAyarla(yanEn && !telefon() ? Math.min(yanEn, yanSon || yanEn) : yanEn); if (simdi) yerlestir(simdi, 0); });

/* Fareyle tıklama ve klavyede Enter aynı işi yapar. p: ekrandaki yer; yaricap: nokta ne kadar yakından yakalansın.
   Sonuç: true = yeni görünüm açıldı, false = kara, undefined = bir şey olmadı. */
async function yerSec(p, lngLat, yaricap) {
  if (koyma || (simdi && simdi.tip === "balik")) return balikKoy(lngLat.lat, lngLat.lng);
  const bulunan = harita.queryRenderedFeatures([[p.x - yaricap, p.y - yaricap], [p.x + yaricap, p.y + yaricap]], { layers: ["kayit"] });
  const uzak = (g) => { const q = harita.project(g.geometry.coordinates); return Math.hypot(q.x - p.x, q.y - p.y); };
  const f = yaricap > 4 ? bulunan.sort((a, b) => uzak(a) - uzak(b))[0] : bulunan[0]; // klavyede ortaya en yakın nokta
  if (f) {
    const [la, lo] = f.properties.a.split(",").map(Number);
    if (simdi && simdi.tip === "nokta") return;
    const d = { tip: simdi ? "nokta" : "bolge", la, lo }; // büyük haritada önce bölge, bölgedeyken tek nokta
    if (simdi) { // çerçevenin dışındaki noktaya basıldıysa bölge o noktanın çevresi olur
      const [a, b] = bolgeKutusu(simdi), icte = lo >= a[0] && lo <= b[0] && la >= a[1] && la <= b[1];
      d.bolge = icte ? { la: simdi.la, lo: simdi.lo, en: simdi.en } : { la, lo, en: simdi.en };
    }
    ekle(d); goster(d);
    return true;
  }
  const { lat: la, lng: lo } = lngLat, no = ++sira;
  const kara = await karaMi(la, lo);
  if (no !== sira) return; // bu arada başka yere tıklandı
  if (kara) { uyar(D("Burası kara. Denizde bir yere ya da turuncu bir noktaya tıklayın.", "This is land. Click somewhere in the sea or on an orange dot.")); return false; }
  const d = { tip: "bolge", la, lo };
  ekle(d); goster(d);
  return true;
}
harita.on("click", (e) => { yerSec(e.point, e.lngLat, 4); });

/* Klavye: harita seçiliyken ortada bir nişangâh görünür (yalnız klavyeyle gelinince, stil.css). Oklar ve +/− haritanın
   kendi tuşları; Enter nişangâhın altındaki yeri fareyle tıklanmış gibi açar. Odak haritada kalır, sonuç sesli okunur. */
const haritadaMi = () => document.activeElement === harita.getCanvas();
const durum = () => {
  if (!simdi || simdi.tip !== "balik") return `${$("ad").textContent}. ${$("ozet").textContent}`;
  const puan = $("icerik").querySelector(".puan b"), ilk = $("icerik").querySelector("p");
  return `${$("ad").textContent}. ${puan ? `${D("Balığın puanı", "The fish's score")}: ${puan.textContent} / 100` : ilk ? ilk.textContent : ""}. `
    + D("Taşımak için haritayı kaydırıp Enter'a basın.", "To move it, move the map and press Enter.");
};
function duyur(yazi) { // aynı cümle art arda gelse de yeniden okunsun
  $("duyuru").textContent = ""; setTimeout(() => { $("duyuru").textContent = yazi; }, 50);
}
function nisanYaz() {
  $("nisan-yazi").textContent = koyma || (simdi && simdi.tip === "balik") ? D("Enter: balığı buraya bırak", "Enter: place the fish here")
    : D("Enter: burayı aç", "Enter: open this place");
}
harita.getCanvas().addEventListener("keydown", async (e) => {
  if (e.key !== "Enter" || e.repeat || e.altKey || e.ctrlKey || e.metaKey) return;
  e.preventDefault();
  const c = harita.getContainer(), p = { x: (c.clientWidth - yanYer()) / 2, y: (c.clientHeight - $("serit").offsetHeight - yuk) / 2 };
  if (await yerSec(p, harita.unproject([p.x, p.y]), 20)) duyur(durum());
});
harita.on("mousemove", "kayit", () => { harita.getCanvas().style.cursor = "pointer"; });
harita.on("mouseleave", "kayit", () => { harita.getCanvas().style.cursor = ""; });

const yillar = VERI.kayit.map((x) => x[2]);
const OZET = D(`${Math.min(...yillar)}–${Math.max(...yillar)} arasında ${say(VERI.kayit.length)} kayıt. Bir yeri büyütmek için bir noktaya ya da denize tıklayın.`, `${say(VERI.kayit.length)} records, ${Math.min(...yillar)}–${Math.max(...yillar)}. Click a dot or the sea to zoom in on a place.`);
seritYaz(null); yukAyarla(0); nisanYaz();
let sonBalik = null;
try { sonBalik = localStorage.getItem("balik"); } catch { /* gizli pencere */ }
balikSec(sonBalik === null ? 1 : +sonBalik);
