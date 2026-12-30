/* Haritanın dili: adreste ?dil=en varsa İngilizce, yoksa Türkçe. Site İngilizce sayfada haritayı ?dil=en ile açar.
   D("Türkçe", "English") seçili dildeki yazıyı verir. Veri dosyası (veri.js) Türkçe kalır; İngilizcede buradaki karşılıklar kullanılır. */
const EN = new URLSearchParams(location.search).get("dil") === "en";
const D = (tr, en) => (EN ? en : tr);
const YEREL = EN ? "en-GB" : "tr-TR";

const SEHIR_EN = { "İzmir": "Izmir", "Atina": "Athens", "Beyrut": "Beirut", "İskenderiye": "Alexandria", "Lefkoşa": "Nicosia",
  "Kandiye": "Heraklion", "Hayfa": "Haifa", "İskenderun": "Iskenderun", "Rodos": "Rhodes", "Baf": "Paphos", "Limasol": "Limassol",
  "Girne": "Kyrenia", "Gazimağusa": "Famagusta", "Trablusşam": "Tripoli", "Lazkiye": "Latakia", "İstanbul": "Istanbul", "Selanik": "Thessaloniki" };

if (EN) {
  document.documentElement.lang = "en";
  document.title = "Lionfish in the Eastern Mediterranean";
  const yaz = (sec, metin, nitelik) => { const e = document.querySelector(sec); if (!e) return; if (nitelik) e.setAttribute(nitelik, metin); else e.textContent = metin; };
  [["#harita", "Map of the Eastern Mediterranean", "aria-label"],
    ["#geri", "Back", "aria-label"], ["#geri", "Back", "title"],
    ["#gecis", "Points in the area", "aria-label"],
    ["#onceki", "Previous point", "aria-label"], ["#onceki", "Previous point", "title"],
    ["#sonraki", "Next point", "aria-label"], ["#sonraki", "Next point", "title"],
    ["#yan-ac", "Show details"], ["#tumu", "Whole map"], ["#koy span", "Place a fish"],
    ["#sec-ac", "Choose the fish", "aria-label"], ["#sec-ac", "Choose the fish", "title"],
    ["#tut", "Set up a scenario"], ["#secim", "Fish options", "aria-label"],
    ["#senaryo", "Scenario", "aria-label"], ["#kip", "Scenario type", "aria-label"],
    ['[data-kip="uygun"]', "Warming"], ['[data-kip="yayil"]', "Year-by-year spread"],
    ["#oynat", "Play"], ["#isi-ad", "Sea water"],
    ["#yan-tut", "Panel width", "aria-label"], ["#yan-tut", "Drag left or right to resize", "title"],
    ["#yan-kapat", "Hide"], ["#temsili", "ILLUSTRATIVE"],
    ["#once", "Previous photo", "aria-label"], ["#sonra", "Next photo", "aria-label"]].forEach((x) => yaz(...x));
  const yilEtiket = document.querySelector('label[for="yil"]'); if (yilEtiket) yilEtiket.firstChild.textContent = "Year ";
  const eksen = document.querySelectorAll("#isi-kutu .eksen span");
  ["1 °C colder", "today", "1 °C warmer"].forEach((t, i) => { if (eksen[i]) eksen[i].textContent = t; });
  const renk = document.querySelector("#renk-kutu"); if (renk) renk.lastChild.textContent = " Colour the coasts on the map";
  const ayar = document.querySelector("#ayar"); if (ayar) ayar.firstChild.textContent = "Frame ";

  /* Veri dosyasındaki Türkçe yazıların karşılıkları */
  const AV = { "papaz balığı": "damselfish", "gün balığı": "ornate wrasse", "kardinal balığı": "cardinalfish",
    "iskorpit": "black scorpionfish", "iskaroz": "parrotfish" };
  const YER = { "Messinia Körfezi": "Gulf of Messinia", "Rodos": "Rhodes", "Kıbrıs": "Cyprus" };
  for (const a of VERI.av) {
    a[0] = AV[a[0]] || a[0];
    for (const k of a[2]) { k[0] = k[0].replace(" vd. ", " et al. "); k[1] = YER[k[1]] || k[1]; }
    const m = a[3].match(/^Yunanistan'da incelenen (\d+) aslan balığının (\d+)'\S+ midesinden çıktı\.$/);
    a[3] = m ? `Found in the stomachs of ${m[2]} of ${m[1]} lionfish examined in Greece.`
      : a[3] === "Kıbrıs'taki çalışmada avları arasında sayılıyor." ? "Listed among its prey in the study in Cyprus." : a[3];
  }
  const ZEMIN = { "kum ya da çamur": "sand or mud", "mağara": "cave", "kayalık": "rocky", "yapay yapı": "artificial structure" };
  for (const k of VERI.kayit) if (k[5]) k[5] = ZEMIN[k[5]] || k[5];
  const NE = { "yumuşak mercanlar (Eunicella)": "soft corals (Eunicella)", "yumuşak mercan (Eunicella)": "soft coral (Eunicella)",
    "deniz çayırı (Posidonia oceanica)": "seagrass (Posidonia oceanica)", "taş mercan (Cladocora caespitosa)": "stony coral (Cladocora caespitosa)",
    "kumda deniz çayırı (Cymodocea nodosa)": "seagrass on sand (Cymodocea nodosa)", "deniz çayırı (Cymodocea nodosa)": "seagrass (Cymodocea nodosa)",
    "mercan akrabası sarı polipler (Parazoanthus axinellae)": "yellow polyps, relatives of corals (Parazoanthus axinellae)" };
  for (const m of MANZARA) m.ne = NE[m.ne] || m.ne;
}
