# Aslan balığı ilerliyor: Doğu Akdeniz'de istila cephesi ve kış deniz sıcaklığı

[English](README.md) · **Türkçe**

İstilacı aslan balığı (*Pterois miles*) Doğu Akdeniz'de ne hızla yayılıyor ve bu yayılım kış deniz sıcaklığıyla nasıl ilişkili? Bu bağımsız veri bilimi araştırması soruyu açık biyoçeşitlilik kayıtları (GBIF, OBIS, Türkçe literatür) ve 40 yıllık uydu deniz yüzeyi sıcaklığı (DYS) verisiyle yanıtlıyor. Emeğin büyük kısmı genelde atlanan adıma harcandı: **veriye güvenmeden önce onu temizlemek**.

Geliştiren: **Tuğba Tuana Kaygısız**. Kod ve analizde yapay zekâ desteği kullanıldı.

**Canlı demo:** https://tugbatuanakaygisiz-web.github.io/lionfish-mediterranean/

![İstila cephesinin kuzeye ilerleyişi (öncü ve yerleşik kenar), 2010–2026](sekiller/2_yayilim_cephesi.png)

**Etkileşimli harita:** [Canlı haritayı açın](https://tugbatuanakaygisiz-web.github.io/lionfish-mediterranean/simulasyon/index.html), bir kıyıya tıklayıp "burada yaşar mı?" sorusunu deneyin. Daha sade, internetsiz çalışan sürümü [`harita/index.html`](harita/index.html) dosyasında (indirip tarayıcıda açın); onun yıl kaydırıcısı o yılın yeni kayıtlarını, önceki kayıtları ve iki cephe çizgisini gösterir.

## Öne çıkan bulgular

- **Temizlik önemli.** Ham kayıtların %47'si, aynı gözlemin kopyasıydı, çoğu veri tabanları arasında; genellikle tarih hassasiyeti farklı, koordinatlar birkaç yüz metre kaymış. Türün bölgesine ulaşmasından önceye tarihlenen 12 kayıt işaretlenip analiz dışında tutuldu; geri konunca öncü kenarın hızı 44,8'den 1,8 km/yıl'a düşüyor. Temiz kayıt 2.077, analize giren 2.065.
- **Tür 2013–2025'te kuzeye yılda yaklaşık 45 km ilerledi.** Öncü kenar (kayıtlı hücrelerin en kuzeydeki 5'inin ortalama enlemi) **44,8 km/yıl** (hücre bootstrap'i %95 aralık 34,9–50,1); yerleşik kenar (en az iki ayrı yılda kaydı olan hücrelerde aynısı) **44,9 km/yıl** (30,4–56,2). Kayıtların %78'i iki kaynaktan (ORMEF, iNaturalist) geldiği için veri seti düzeyindeki aralık geniş (26,3–49,0 ve 0,5–56,5).
- **Hız gözlem miktarına duyarlı, ama gözlem artışının hızdaki payı bu veriyle ölçülemiyor.** Her yıldan en çok 20 kayıt alınınca hız öncüde 29,1, yerleşikte 15,9 km/yıl; kuzeye ilerleme her çaba düzeyinde var. Ama kayıt azaltmak hızı kendiliğinden de düşürüyor: çabanın sabit, gerçek cephenin yılda 45 km ilerlediği yapay bir seride yılda 20 kayıtla 29,7 çıkıyor. Bu sayılar "düzeltilmiş hız" **değildir**.
- **Cephenin durup durmadığı söylenemiyor.** Öncü kenar 2021'den beri 40,2°K'de yatay; aynı yıllarda gözlem çabası da düştü. Kırılma anlamlı değil (permütasyon p = 0,69) ve testin gücü düşük (~%17).
- **Kış minimumu, türün ulaştığı yerleri yıllık ortalamadan daha iyi açıklıyor** (ΔAIC 332; 16 °C üstü ay sayısı yakın rakip, ΔAIC 17). Ulaşma olasılığının 0,5'i geçtiği kış minimumu 17,2 °C (16,8–17,9). **Bu, balığın geçemediği bir sınır değildir**: 2013–2025 birlikte alındığı için yüksek, 2025'te 15,9 °C'ye iniyor. 14,5 °C de (kayıtlı kıyı hücrelerinde kış minimumunun 5. yüzdeliği) bir yerleşme sınırı değil: en soğuk kayıtlı kıyı hücresi 12,3 °C görüyor.
- **Gözlem çabasına göre düzeltilmiş dağılım modeli AUC ≥ 0,75 hedefinin çevresinde (H-5).** İlk deneme 0,733 (rastgele orman, hedef-grup arka planı, 2°'lik mekânsal blok çapraz doğrulama). Tuzluluk ve klorofil eklenen, önceden planlanan ikinci deneme 0,762 (bölümlemelerin %95'i 0,701–0,810); başka 20 bölümlemede 0,751, yani tutup tutmadığı bölümlemeye bağlı. Yalnız gözlem çabasını bilen bir model bile 0,718'e ulaşıyor.
- **Isınma senaryoları ve H2.** Türkiye kıyısında uygun kıyı bugün 1.832 km, +1,0 °C'de 2.108 km; ama net artış belirsiz: +102 km (%95 −424 – +385), her bootstrap tekrarının kendi içindeki farkların ortancası, yukarıdaki iki sayının farkı değil. Ayrıca sonuç modele çok bağlı (lojistik regresyon bugün için 2.491 km veriyor). H2 (Türkiye'de kayıt az, çünkü bakan az) önceden planlanan testte desteklenmedi (p = 0,40; 5 hücre, güç düşük).
- **Temizleme adımları başka bir türde de çalışıyor.** Balon balığıyla (*Lagocephalus sceleratus*) küçük test hatasız çalıştı (500 → 361 kayıt; 30 kayıt tek tek kontrol edildi). Bu, o türün analizi değildir ([`docs/ikinci-tur-testi.md`](docs/ikinci-tur-testi.md)).
- **Başka çalışmalarla karşılaştırma.** OBIS'in ayrı kurulmuş mpaeu modeli uygun kıyılarda bizimle yalnız kısmen uyuşuyor (κ 0,23; kuzey Ege'nin daha çoğunu uygun buluyor) ve ikisi de aynı OBIS/GBIF kayıtlarını kullandığı için bu bir doğrulama değil. ~45 km/yıl ile karşılaştırılacak, kuzeye km/yıl cinsinden yayımlanmış bir hız bulunamadı ([`docs/analiz-mpaeu.md`](docs/analiz-mpaeu.md), [`docs/literatur-karsilastirma.md`](docs/literatur-karsilastirma.md)).

Ayrıntılar: [`docs/analiz-yayilim.md`](docs/analiz-yayilim.md) (hız), [`docs/analiz-olcutler.md`](docs/analiz-olcutler.md) (sıcaklık ölçütleri), [`docs/analiz-model.md`](docs/analiz-model.md) (model, senaryolar, H2), [`docs/kalite-raporu.md`](docs/kalite-raporu.md) (100 kaydın elle kontrolü).

## Veri temizleme

Bütün kurallar [`scripts/03_temizle.py`](scripts/03_temizle.py) içinde; her adımın elediği kayıt `data/temizleme_ozeti.csv`'ye toplam ve kaynak bazında yazılır.

| Adım | Elenen | Kalan |
|---|---:|---:|
| Ham kayıt (GBIF 1.408 + OBIS 2.926 + literatür 86); ORMEF yalnız OBIS'teki güncel sürümünden | – | 4.420 |
| Yokluk kayıtları (ayrı saklandı) | 108 | 4.312 |
| Yılı eksik | 2 | 4.310 |
| Konum belirsizliği > 10 km | 66 | 4.244 |
| Karada, denize ~10 km'den uzak (hepsi bir DNA barkod projesinin laboratuvar konumları) | 70 | 4.174 |
| Kopyalar (aynı yıl, ~500 m, uyumlu tarih; aynı gün farklı gözlemcinin kaydı korunur) | 2.056 | 2.118 |
| Literatür kaydı GBIF/OBIS'te zaten var | 41 | **2.077** |
| İşaretlendi, silinmedi: bölgenin ilk yayımlanmış kaydından önce (12), elle inceleme (4), veri tabanında eşi olan literatür kaydı (13) | 0 | 2.077 |

Kayıt silmeyen adımlar (koordinat eksik, alan dışı, enlem = boylam, *P. volitans* bildirimi) özet dosyasında. Analize 2.065 kayıt giriyor: ilk kayıttan önceki 12 işaretin 11'i ve hiçbir hücreye bağlanamayan 1 kayıt dışarıda.

## Kısaca yöntem

- **Izgara:** 0,25°'lik deniz hücresi × yıl, 30–41°K, 22–37°D. Sıcaklık karşılaştırmaları ve model yalnız kıyı hücrelerinde (351 hücre; `docs/analiz-kiyi-tanimi.md`).
- **Cephe ve hız (H-3):** öncü ve yerleşik kenar yukarıdaki gibi; sabit kuralla seçilen yıl penceresinde doğrusal eğilim (hücre sayısının ilk kez 10'a ulaştığı yıl → son tam yıl, 2025). Hücreler ve veri setleri üzerinden %95 yüzdelik bootstrap (1.000 tekrar, tohum 0); kırılma yılı için parçalı regresyon ve permütasyon testi (`scripts/yayilim.py`).
- **Sıcaklık ölçütleri (H-4):** kış minimumu (Şubat ve Mart'ın düşüğü), yıllık ortalama, Ağustos ortalaması, 14/15/16 °C üstü ay sayısı; kıyı hücresi × yıl tablosunda her ölçüt için ayrı lojistik regresyon, AIC ile karşılaştırma; eşik için blok bootstrap (`scripts/olcutler.py`). Yöntem önceden planlandı.
- **Model (H-5):** hedef-grup arka planı (aynı veri setlerinde kaydedilen 19 kıyı balığı), MaxEnt eşdeğeri, rastgele orman ve lojistik regresyon; 2°'lik mekânsal bloklarla 200 rastgele bölümlemede çapraz doğrulama (`scripts/model.py`).
- **DYS:** NOAA Coral Reef Watch CoralTemp v3.1, aylık, 5 km.

## Repo yapısı

| Yol | İçerik |
|---|---|
| `scripts/01_indir.py`, `02_sicaklik.py` | Kayıtları ve aylık DYS'yi indirir |
| `scripts/03_temizle.py` | Temizleme hattı ve adım özeti |
| `scripts/05_degiskenler.py` | Hücre ve yıl başına sıcaklık ölçütleri, derinlik, kıyı işareti |
| `scripts/arka_plan.py`, `yayilim_bandi.py`, `04_analiz.py` | Hedef-grup arka planı; Şekil 2'nin bandı; cephe, niş ve şekiller |
| `scripts/yayilim.py`, `olcutler.py` | Hız aralıkları ve kırılma yılı; sıcaklık ölçütlerinin karşılaştırması |
| `scripts/model.py`, `ek_degiskenler.py`, `yokluk.py`, `senaryo.py`, `h2_testi.py` | Dağılım modeli, ek değişkenler, yokluk ziyaretleri, ısınma senaryoları, H2 testi |
| `scripts/harita.py` | Etkileşimli haritayı (`harita/index.html`) üretir |
| `scripts/ikinci_tur.py` | Temizleme adımlarını başka bir türe uygular: `--tur "Lagocephalus sceleratus"` |
| `scripts/06_elle_kontrol.py`, `ormef_surum.py` | Tek seferlik kontroller (elle kontrol örneği; ORMEF sürümleri), hattın parçası değil |
| `data/` | Ham (dondurulmuş) ve temiz veri, sonuçlar (`sonuclar.json`); sözlük `docs/veri-sozlugu.md` |
| `harita/`, `sekiller/` | Etkileşimli harita; şekiller |
| `docs/` | Analiz notları, veri kaynakları, veri sözlüğü. `#12` ya da `H5` gibi işaretler çalışma sırasındaki iç iş ve hafta numaralarıdır |
| `simulasyon/`, `site/` | "Burada yaşar mı?" haritası; araştırmanın sitesi |
| `tests/` | Birim testleri |

## Çalıştırma

Python 3.11 ya da daha yenisi (3.12 ile denendi). Yeni bir sanal ortamda:

```
python -m venv .venv
.venv\Scripts\activate          # Windows; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Yukarıdaki sayıları `data/raw/` altındaki dondurulmuş dosyalardan (31 Ekim ve 28 Aralık 2026'da indirildi) üretmek için bu sırayla çalıştırın (toplam 30–40 dakika):

```
python scripts/03_temizle.py
python scripts/05_degiskenler.py
python scripts/arka_plan.py
python scripts/yayilim_bandi.py      # ~2 dk
python scripts/04_analiz.py
python scripts/yayilim.py            # ~4 dk
python scripts/olcutler.py           # ~1,5 dk
python scripts/model.py              # ~13 dk
python scripts/model.py --duyarlilik
python scripts/ek_degiskenler.py
python scripts/model.py --ikinci
python scripts/yokluk.py
python scripts/senaryo.py            # ~4 dk
python scripts/h2_testi.py           # ~3 dk
python scripts/harita.py             # etkileşimli harita
python scripts/ikinci_tur.py --tur "Lagocephalus sceleratus"
pytest tests/
```

Şekil 6 `04` tarafından `olcutler`'in yazdığı dosyadan çizilir: `olcutler` sayıları değiştirdiyse `04`'ü bir kez daha çalıştırın. `01_indir.py` ve `02_sicaklik.py` güncel veriyi indirir (veri tabanları büyüdükçe sonuçlar kayar); yalnız `data/raw/`'u yenilemek için gerekir. Bütün hat Hafta 8'de baştan çalıştırıldı ve aynı dosyaları üretti (#43); başka paket sürümlerinde ya da başka bir bilgisayarda model puanları üçüncü basamakta farklı çıkabilir.

## Sınırlılıklar

- "Önceden planlanan" testlerin tarihleri çalışma sırasındaki kapalı depodadır; bu depo geçmişsiz açıldığı için dışarıdan doğrulanamaz. Belgelerdeki commit numaraları da o depoya aittir.
- Kayıtlar balığın nerede olduğu kadar insanların nereye baktığını da gösterir; temiz kayıtların %57'si tek bir derlemeden (ORMEF). Kayıt yok, tür yok demek değildir.
- Tür hâlâ yayıldığı için model "henüz ulaşılmadı"yı "uygun değil" diye öğrenebilir; senaryolar iklim projeksiyonu değil, alt sınırdır.
- Öncü kenar bir uç değer ölçüsü olduğu için yüzdelik bootstrap aralığı dar çıkabilir.
- 0,25°'lik DYS küçük koyları yakalamaz; ilk kayıt bölgeleri kaba dikdörtgenler; 2026 eksik bir yıl.

## Veri kaynakları ve lisans

- Kayıtlar: GBIF.org (31 October 2026) GBIF Occurrence Download https://doi.org/10.15468/dl.8yec2h; OBIS (API, 31 Ekim 2026, dondurulmuş); ORMEF: Azzurro E, D'Amen M, Biancone N (2026) ORMEF_v1, CC BY-NC 4.0; yokluk ziyaretleri ClimateFish ([10.15468/wphfqt](https://doi.org/10.15468/wphfqt)); Türkçe literatür (`docs/literatur-listesi.md`).
- DYS: NOAA Coral Reef Watch CoralTemp v3.1. Derinlik: ETOPO 2022 ([10.25921/fd45-gt74](https://doi.org/10.25921/fd45-gt74)). Tuzluluk: World Ocean Atlas 2023 ([10.25923/70qt-9574](https://doi.org/10.25923/70qt-9574)). Klorofil: ESA Ocean Colour CCI v6.0.
- **Kod:** MIT ([`LICENSE`](LICENSE)). **Veri ve harita:** CC BY-NC 4.0 ([`LICENSE-DATA.md`](LICENSE-DATA.md)); kaynak veri setlerinin lisansları da geçerli. Ayrıntı: [`docs/veri-kaynaklari.md`](docs/veri-kaynaklari.md).

## Seçilmiş kaynaklar

- Bariche, M., Torres, M. & Azzurro, E. (2013). The presence of the invasive lionfish *Pterois miles* in the Mediterranean Sea. *Mediterranean Marine Science*, 14(2), 292–294. https://doi.org/10.12681/mms.428
- Golani, D. & Sonin, O. (1992). New records of the Red Sea fishes, *Pterois miles* (Scorpaenidae) and *Pteragogus pelycus* (Labridae) from the eastern Mediterranean Sea. *Japanese Journal of Ichthyology*, 39(2), 167–169. https://doi.org/10.1007/BF02906001
- Oruç, A. Ç., Şensurat-Genç, T., Özgül, A. & Lök, A. (2022). The northernmost dispersal record of the lionfish, *Pterois miles* (Bennett, 1828) for the Aegean Sea. *Ege Journal of Fisheries and Aquatic Sciences*, 39(1), 84–87. https://doi.org/10.12714/egejfas.39.1.12

Tam liste: [`docs/literatur-listesi.md`](docs/literatur-listesi.md).
