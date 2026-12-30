# K1 — 39,1°K'nin kuzeyindeki kayıtların incelenmesi

*Hazırlanma: 2026-11-11 · Konu: düzeltme planı K1 (bulgu 1) · Çatı issue: #58*
*Bu belge yalnız okuma sonucudur; hiçbir program ya da veri dosyası değiştirilmedi.*

## Kısa sonuç

- `data/temiz_kayitlar.csv` içinde, `04_analiz.py`'nin hücre eşlemesiyle 39,1°K'nin kuzeyindeki 11 hücreye düşen **24 kayıt** var.
- Önerilen sınıflama: **2 hata**, **1 tek seferlik**, **21 yerleşik** (17'si aynı hücrede en az iki yılda görülüyor, 4'ü aynı körfezde başka yıllarda görülüyor). Hiçbirine "belirsiz" demedim, ama bir hücrenin (Meriç ağzı açığı) konumu kaba.
- En kuzeydeki kayıt (40,66°K, Strymonikos Körfezi, 2018) büyük olasılıkla **hata**: kaynağı olan veri seti (ORMEF) bu kaydı güncel sürümünde artık içermiyor ve kaydı doğrulayan bir yayın bulamadım.
- Bu kayıt çıksa bile kuzeyde gerçek ve tekrarlanan kayıtlar var: Kassandra ve Sithonia çevresinde (yaklaşık 40,0–40,25°K) 2020–2026 arasında, Meriç ağzı açığında (40,61°K) 2019–2022 arasında her yıl.
- **"Cephe 2021'den beri 39°K'de duruyor" ifadesi ölçüm yönteminden kaynaklanıyor.** 95. yüzdelik, işgal edilen hücrelerin en kuzeydeki %5'ini dışarıda bırakıyor. Toplam yaklaşık 210–230 hücre olduğu için bu yaklaşık 11 hücre ediyor; 39,1°K'nin kuzeyinde de tam 10–11 hücre var. Ölçüm bu yüzden hep hemen alttaki 39,025 sırasına düşüyor.
- Ek olarak, 2017–2020'de yeni işgal edilen hücrelerin %96'sı (144'ün 138'i) tek bir derleme veri setinden (ORMEF) geliyor. Bu derlemenin kapsamı 2021–2022'de bitiyor. Yıllık kayıt sayısı 2021'de 363 (K1 tarihindeki veriyle; #82'den önceki temiz veride 362, ORMEF tek sürümle 217) iken 2022'de 81'e düşüyor. "Duruş" gözlem çabasındaki düşüşle aynı zamana denk geliyor.

---

## 1. Yöntem

- Kayıtlar, `04_analiz.py`'deki gibi en yakın 0,25° deniz hücresine bağlandı (uzaklık < 0,3°). Kış sıcaklığı = o hücrede, kaydın yılındaki Şubat–Mart aylık ortalamalarının küçüğü (`data/raw/sst.csv`). 2026 için sıcaklık verisi yok.
- Her kayıt için `data/raw/gbif.csv` ve `data/raw/obis.csv` içindeki ham satır bulundu. Bunun için GBIF kayıt servisi (`api.gbif.org/v1/occurrence/<key>`) ve OBIS kayıt servisi (`api.obis.org/v3/occurrence/<id>`) 2026-11-11'de okundu.
- **Önemli not — ORMEF bağlantıları şu an açılmıyor:** ORMEF veri seti (`8ce8e762…`) 2026-10-05'te GBIF'e yeniden kaydedilmiş ve şu an GBIF'te **0 kayıtla** görünüyor. Bu yüzden ham dosyamızdaki ORMEF anahtarları (`6249…`) GBIF'te "bulunamadı" (404) veriyor. Aynı veri setinin güncel sürümü OBIS'te duruyor (`e054ac7c…`, güncelleme 2026-10-05). ORMEF kayıtlarının kaynak yayınını OBIS kopyasından okudum. GBIF bağlantılarını yine de tabloya yazdım; GBIF yeniden dizinlediğinde açılabilirler ya da yeni anahtar alırlar (doğrulanamadı).
- Literatür: `docs/literatur-listesi.md` ve yerel PDF'ler (#15, #19, #21, #31, #33 ve diğerleri) metin olarak tarandı. Aranan yer adları: Kuzey Ege, Selanik, Halkidiki, Kassandra, Sithonia, Athos, Strymon, Kavala, Limni, Midilli, Meriç, Sporadlar, Edremit, Ayvalık, Çanakkale, Saros.
- Sınıflama kuralı (benim yorumum):
  - `hata`: kaynak kaydı geri çekmiş, kayıt bir kopya ya da yanlış.
  - `yerleşik`: aynı hücrede en az iki farklı yılda bağımsız kayıt var **ya da** aynı körfezde (yaklaşık 30 km içinde) başka yıllarda da kayıt var ve bu yayınla destekleniyor.
  - `tek seferlik`: gözlem gerçek, ama ne hücrede ne yakın çevrede başka yılda kayıt var.
  - `belirsiz`: kanıt yok.

## 2. Hücre ve kayıt tablosu

Kısaltmalar — Bayrak: CR = COORDINATE_ROUNDED, CD = CONTINENT_DERIVED_FROM_COORDINATES, TNF = TAXON_ID_NOT_FOUND, CCM = COUNTRY_COORDINATE_MISMATCH, GDI = GEODETIC_DATUM_INVALID. Kayıt türünün hepsi "insan gözlemi" (HUMAN_OBSERVATION); literatür kayıtları "yayından" (MATERIAL_CITATION). "Kış" = o yılın kış minimumu (°C).

### A. 40,775 / 23,775 — Strymonikos Körfezi (ilk yıl 2018) → **hata**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 1 | GBIF / ORMEF | [gbif 6249847605](https://www.gbif.org/occurrence/6249847605) (şu an 404) | 2018-10-18 | 40,6623 / 23,8715 | yok | yok | boş | 11,85 |

**Gerekçe:** ORMEF'in OBIS'teki güncel sürümünde bu koordinatta ya da bu tarihte (2018-10-18) hiçbir *P. miles* kaydı yok. Aynı sürüm, bu belgedeki öteki bütün kuzey ORMEF kayıtlarını içeriyor. GBIF ve OBIS'te Strymonikos Körfezi'nde (40,5–40,9°K, 23,5–24,2°D) başka hiçbir aslan balığı kaydı yok. Kaynak yayın bilgisi yok. 2018'de bu kayıt hariç en kuzey hücre 38,775°K'de; yani kayıt, o yılın öteki bütün kayıtlarından ~200 km kuzeyde ve 39°K'nin kuzeyindeki öteki kayıtlardan en az bir yıl önce. O yıl hücrenin kış minimumu 11,85 °C; bu, öteki tüm kayıtlardan soğuk. Güven: orta. Kaynağın kaydı neden çıkardığını bilmiyorum; istersen `belirsiz` de denebilir. İki durumda da cephe hesabına girmemeli.

### B. 40,525 / 26,025 — Kuzeydoğu Ege, Meriç ağzı açığı (2019) → **yerleşik (konum kaba)**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 2 | GBIF / ORMEF | [gbif 6249849145](https://www.gbif.org/occurrence/6249849145) · OBIS `0c46b82b` | 2019 (yıl) | 40,6098 / 26,0603 | yok (hassasiyet 0,1°) | CCM; CD | boş | 11,88 |
| 3 | GBIF / ORMEF | [gbif 6249855363](https://www.gbif.org/occurrence/6249855363) · OBIS `827f0731` | 2020 (yıl) | aynı | aynı | CCM; CD | boş | 13,06 |
| 4 | GBIF / ORMEF | [gbif 6249854669](https://www.gbif.org/occurrence/6249854669) · OBIS `8693da7b` | 2021 (yıl) | aynı | aynı | CCM; CD | boş | 12,71 |
| 5 | GBIF / ORMEF | [gbif 6249846785](https://www.gbif.org/occurrence/6249846785) · OBIS `23bd66de` | 2022 (yıl) | aynı | aynı | CCM; CD | boş | 11,61 |

**Gerekçe:** OBIS kopyasında yer "Northeastern Aegean Sea", kaynak Evangelopoulos vd. (2024, *Frontiers in Marine Science* 11, doi 10.3389/fmars.2024.1398037; yayımlanmamış balıkçılık verisini bir araya getiren bir derleme). Birey sayıları 1, 2, 4, 1. Dört ardışık yıl → bölgede **yerleşik**. Ama:

- Dört yılda da koordinat aynı ve hassasiyeti 0,1° (~11 km). Bu nokta büyük olasılıkla bir avlanma sahasını temsil ediyor, balığın tutulduğu yeri değil.
- "Ülke–koordinat uyuşmazlığı" bayrağı var: nokta Türkiye–Yunanistan deniz sınırına çok yakın.
- Balıkçılıkta tutulan balık dipte, yüzeydeki kış sıcaklığından daha ılık suda yaşıyor olabilir.
- Bu yayın yerel PDF'lerde yok, okunmadı; künye OBIS'ten.

### C. 40,275 / 24,025 — Athos batısı, Singitik Körfez (2019) → **tek seferlik**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 6 | GBIF / ORMEF | [gbif 6249852685](https://www.gbif.org/occurrence/6249852685); aynı gözlem: [gbif 5195136233](https://www.gbif.org/occurrence/5195136233) (ALAS), OBIS `45cb91ce`, `3dcea398` | 2019 (yıl) | 40,3636 / 23,9166 | yok | CD | boş (ALAS kopyasında UAegean) | 13,14 |

**Gerekçe:** Katsanevakis vd. (2020, *BioInvasions Records* 9(2), "Unpublished Mediterranean records…") yayınında var: 5 birey, 10 m, su kolonunda. Gözlem gerçek ve yayınlı, ama bu hücrede başka yılda kayıt yok. En yakın sonraki kayıt (2021, Sithonia güney ucu) ~45 km güneyde. Plandaki tanıma ("yayınla doğrulanmış") göre `yerleşik` de denebilir; ben yerleşme kanıtı olmadığı için `tek seferlik` öneriyorum.

### D. 40,275 / 23,775 — Toroneos (Kassandra) Körfezi kuzeyi (2020) → **yerleşik (körfez ölçeğinde)**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 7 | GBIF / ORMEF | [gbif 6249860390](https://www.gbif.org/occurrence/6249860390); aynı gözlem: [gbif 5195138641](https://www.gbif.org/occurrence/5195138641) (ALAS), OBIS `86fd7572`, `4ea81a13` | 2020 (yıl) | 40,2517 / 23,7242 | yok | CD (ALAS'ta GDI) | Tomtsis Vasilis (UAegean–ALAS) | 14,64 |

**Gerekçe:** 4 birey, 12 m, kayalık dip. Kaynak: Ragkousis vd. (2023, *Diversity* 15:353). Hücrede tek yıl var, ama aynı körfezde ~25 km güneyde (hücre E) 2021, 2025 ve 2026'da kayıt var.

### E. 40,025 / 23,775 — Toroneos Körfezi, Toroni (2021) → **yerleşik**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 8 | GBIF / iNaturalist | [gbif 3343841096](https://www.gbif.org/occurrence/3343841096) · [inat 92009299](https://www.inaturalist.org/observations/92009299) | 2021-08-21 | 40,0229 / 23,8344 | 31 m | CR; CD; TNF | George Manavopoulos (3 foto) | 14,75 |
| 9 | GBIF / iNaturalist | [gbif 5827870594](https://www.gbif.org/occurrence/5827870594) · [inat 311754013](https://www.inaturalist.org/observations/311754013) | 2025-07-18 | 39,9053 / 23,6813 | 6 532 m | CD; TNF | Milorad Djuknic (1 foto) | 14,32 |
| 10 | GBIF / iNaturalist | [gbif 5827632748](https://www.gbif.org/occurrence/5827632748) · [inat 311754017](https://www.inaturalist.org/observations/311754017) | 2025-07-18 | 39,9061 / 23,6696 | 6 531 m | CD; TNF | Milorad Djuknic (1 foto) | 14,32 |
| 11 | GBIF / iNaturalist | [gbif 6479999684](https://www.gbif.org/occurrence/6479999684) · [inat 387848974](https://www.inaturalist.org/observations/387848974) | 2026-08-03 | 40,0214 / 23,8351 | 190 m | CR; CD; TNF | ivandimitroff ("Toronis Bay", 1 foto) | — |

**Gerekçe:** Fotoğraflı, "araştırma düzeyi", yabani gözlemler (iNaturalist'te bu düzey, en az iki kişinin türü onayladığı anlamına gelir). Üç ayrı yıl (2021, 2025, 2026). Bu hücre, en kuzey kayıt çıkınca kalan en sağlam kuzey kanıtı. 9 ve 10 aynı kişinin aynı gün girdiği iki kayıt: aynı balık da olabilir, iki balık da (doğrulanamadı).

### F. 40,025 / 24,025 — Sithonia güney ucu, Porto Koufo (2021) → **yerleşik**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 12 | OBIS / ORMEF | GBIF anahtarı yok · OBIS `f2cc9b46-70c5-4d1f-97f5-6f305facc278` | 2021-08-16 | 39,9385 / 23,9499 | yok | DEPTH_EXCEEDS_BATH | boş | 14,51 |
| 13 | GBIF / iNaturalist | [gbif 5231198311](https://www.gbif.org/occurrence/5231198311) · [inat 296778441](https://www.inaturalist.org/observations/296778441) | 2025-07-02 | 39,9591 / 23,9244 | 13 m | CR; CD; TNF | moisidisioannis1 (2 foto) | 13,93 |

**Gerekçe:** 12'nin kaynağı Ragkousis vd. (2023, *BioInvasions Records* 12(2); 10 m, kayalık dip). 13 fotoğraflı. İki ayrı yıl ve iki bağımsız kaynak var.

### G. 40,025 / 23,275 — Kassandra batı kıyısı (2022) → **yerleşik (zayıf)**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 14 | GBIF / iNaturalist | [gbif 3888750914](https://www.gbif.org/occurrence/3888750914) · [inat 129589218](https://www.inaturalist.org/observations/129589218) | 2022-08-04 | 40,0691 / 23,3229 | 869 m | CR; CD; TNF | Marek Koszorek (foto) | 13,88 |
| 15 | GBIF / iNaturalist | [gbif 4137633236](https://www.gbif.org/occurrence/4137633236) · [inat 168627690](https://www.inaturalist.org/observations/168627690) | 2023-06-21 | 40,0663 / 23,3109 | 217 m | CR; CD; TNF | Marek Koszorek (foto) | 14,78 |

**Gerekçe:** İki ayrı yılda fotoğraflı gözlem var, ama ikisini de aynı kişi aynı kıyıda yapmış. Yerleşme belirtisi, fakat bağımsız ikinci kaynak yok.

### H. 39,525 / 26,775 — Edremit Körfezi (2020) → **yerleşik (körfez ölçeğinde)**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 16 | OBIS / ORMEF | GBIF anahtarı yok · OBIS `c26df317-5670-4aba-b65e-420f680f8295` | 2020-04-10 | 39,4745 / 26,7709 | yok | — | boş (Türkiye) | 14,53 |
| 17 | Literatür #15 (LIT-026) | aynı kayıt: [gbif 6249855810](https://www.gbif.org/occurrence/6249855810), OBIS `49b65f0f` | 2020-10-07 | 39,473 / 26,623 | 100 m | — | Aydın, Ağdamar & Yapıcı 2022 | 14,53 |

**Gerekçe:** 16'nın kaynağı Ragkousis vd. (2023, *BioInvasions Records*; 28 m, alg örtüsü). 17 dip trolüyle, ~70 m'den yakalanmış ve genetik olarak doğrulanmış bir örnek (#15). Hücrede tek yıl var, ama körfezin geneli için:

- #19 (Aydın vd. 2022, MASTEB): 2022-02-05'te Edremit Körfezi'nde 30 m'de fanyalı ağla yakalanmış ve müzeye konmuş bir örnek. Yayında koordinat yok, bu yüzden verimizde yok. #19 listede hâlâ "aday".
- #21 (2023, hücre I).

Yani körfezde üç ayrı yılda kayıt var.

### I. 39,275 / 26,525 — Ayvalık, Güneş Adası (2023) → **yerleşik (körfez ölçeğinde)**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 18 | Literatür #21 (LIT-029) | GBIF'te yok | 2023-06-11 | 39,3329 / 26,5363 | 50 m | — | Öztekin vd. 2023 (foto: M. Hezer) | 15,11 |

**Gerekçe:** Bilimsel dalışta 12 m'den zıpkınla alınmış ve fotoğraflanmış. Yazarlar bunu "Edremit Körfezi'nde ikinci kez görülen birey" diye veriyor ve "türün körfezde yaygınlaşmaya başladığını destekler" diyor. Aynı yayına göre o tarihte Türkiye kıyısında Edremit'in kuzeyinde kayıt yok.

### J. 39,275 / 25,775 — Midilli batısı, Sığrı (2020) → 1 **hata** + 2 **yerleşik**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış | Öneri |
|---|---|---|---|---|---|---|---|---|---|
| 19 | GBIF / ORMEF (eski sürüm) | [gbif 6249851257](https://www.gbif.org/occurrence/6249851257) | 2020-09-28 | 39,1985 / 25,8447 | yok | CD | boş | 15,57 | **hata** (kopya) |
| 20 | OBIS / ORMEF | OBIS `0dec5ba0-ac6f-4445-89ca-3b9bde758327` | 2021-06-21 | 39,1639 / 25,8669 | yok | — | boş | 15,82 | yerleşik |
| 21 | OBIS / ORMEF | OBIS `2b67266b-dd1f-4cc3-830e-1c2bb63c5094` | 2022-09-28 | 39,1985 / 25,8447 | yok | — | boş (2 birey, 10 m) | 14,85 | yerleşik |

**Gerekçe:** 19 ve 21'in koordinatı ve gün–ayı aynı; yalnız yılları farklı (eski sürümde 2020, güncel sürümde 2022). Güncel sürümde 2020-09-28 tarihli kayıt yok. Bu yüzden 19, 21'in yılı yanlış girilmiş bir kopyası. 20 ve 21'in kaynağı Ragkousis vd. (2023, *BioInvasions Records*). Hücrede 2021 ve 2022 kalıyor; hücrenin ilk yılı 2020'den 2021'e kayıyor. Hemen güneydeki hücrede (39,025) 2019 ve 2020–2021'de de kayıt var.

### K. 39,275 / 24,025 — Alonissos–Skopelos, Kuzey Sporadlar (2020) → **yerleşik**

| # | Kaynak / veri seti | Bağlantı | Tarih | Konum | Belirsizlik | Bayrak | Gözlemci / kurum | Kış |
|---|---|---|---|---|---|---|---|---|
| 22 | GBIF / ALAS | [gbif 5195135080](https://www.gbif.org/occurrence/5195135080) · OBIS `ac7c4b69` | 2020 (yıl) | 39,2054 / 23,9714 | yok | GDI | UAegean (1 birey) | 14,74 |
| 23 | GBIF / iNaturalist | [gbif 5206430253](https://www.gbif.org/occurrence/5206430253) · [inat 291415695](https://www.inaturalist.org/observations/291415695) | 2025-06-21 | 39,1888 / 23,9273 | 23 m | CR; CD; TNF | sakellarakis marios (foto) | 14,70 |
| 24 | GBIF / iNaturalist | [gbif 5830865713](https://www.gbif.org/occurrence/5830865713) · [inat 314752419](https://www.inaturalist.org/observations/314752419) | 2025-09-16 | 39,1641 / 23,9716 | 15 m | CR; CD; TNF | ikiondiving (foto; OBIS'te ON_LAND bayrağı) | 14,70 |

**Gerekçe:** 2020 ve 2025'te bağımsız kaynaklar var. 22'nin dayandığı kaynak ELNAIS (Zenetos vd. 2015). Ham veride bu hücrede iki kayıt daha var: 2025-10-04 ve 2026-08-12 tarihli, belirsizliği 13–19 km olan iNaturalist kayıtları; temizlemede elenmişler. Hemen güneydeki hücrede bir Skopelos dalış merkezinin 2021 kaydının notu şöyle: "adada sekiz yıldır sık dalış yapıyoruz, ilk kez görüyoruz" ([inat 89515140](https://www.inaturalist.org/observations/89515140)). Bu not, türün buraya 2020–2021 civarında geldiğini destekliyor.

### Özet sayılar

| Öneri | Kayıt | Hücre |
|---|---|---|
| hata | 2 (#1 Strymonikos 2018; #19 Sığrı kopyası) | A tümüyle düşer; J'nin ilk yılı 2021 olur |
| tek seferlik | 1 (#6 Athos 2019) | C |
| yerleşik — aynı hücrede ≥2 yıl | 17 | B, E, F, G, J, K |
| yerleşik — körfez ölçeğinde | 4 | D, H, I |
| belirsiz | 0 | — |

Önerilere göre 11 hücreden 10'u kalır. En kuzey hücre 40,525 olur (Meriç ağzı açığı, konumu kaba). Konumu kaba bu noktaya da güvenilmezse en kuzey hücre 40,275 olur (Toroneos ve Athos).

## 3. Literatürle karşılaştırma

- **#21 Öztekin vd. 2023:** Türkiye kıyısında en kuzey kayıt Edremit Körfezi; "Edremit'in kuzeyinde henüz kayıt yok" diyor. Verimizde de Türkiye tarafında 39,5°K'nin kuzeyinde kayıt yok.
- **#15 ve #19 Aydın vd. 2022:** Edremit'te 2020 (trol, 70 m) ve 2022 (fanyalı ağ, 30 m) örnekleri. #15, "kışın kıyı suyu soğuk olan Kuzey Ege'de bulunması, yayılımın sıcaklığa bağlı olmadığını gösteriyor" yorumunu yapıyor. Bu yorum projenin hipoteziyle doğrudan ilgili; taslakta tartışılmalı (K5).
- **#33 Bottacini vd. 2024:** Dalış merkezleri anketine göre Kuzey Ege'deki merkezlerin çoğu 2021'de aslan balığı görmemiş, 2023'te ise neredeyse hepsi görmüş. Kuzey Ege'de ilk görülme 2020–2022. Görmediğini söyleyen yalnız iki merkez kalmış ve bunlar en kuzeydeki merkezler (koordinatları yayında yok). Bu, Halkidiki–Sporadlar kayıtlarının gerçek bir yayılmayı gösterdiğini destekliyor. Ayrıca 2021–2023'te cephenin durmadığını, ilerlediğini düşündürüyor.
- **#31 Dimitriadis vd. 2020:** 2019'a kadar olan kayıtlarda Kuzey Ege yok. Yazarlar 15,3 °C kış (Aralık–Şubat ortalaması) eş sıcaklık çizgisini sınır alıyor ve Kuzey Ege'yi yüzyıl sonuna kadar "uygun değil" sayıyor. Bizim kuzey kayıtlarımız 11,6–15,8 °C kış minimumuna denk geliyor. #31'in ölçütü Aralık–Şubat *ortalaması*, bizimki Şubat–Mart aylık ortalamalarının *küçüğü*. Aynı hücre ve yılda bizim ölçü hep daha düşük: kendi uydu verimizde 2000–2026'daki bütün deniz hücresi × yıllarda minimum, Aralık–Şubat ortalamasının altında (ortanca 1,3 °C, %90'ı 0,6–2,0 °C; 39°K'nin kuzeyinde de 1,3 °C). Yani tanım farkı aradaki farkı **açıklamaz, büyütür**: aynı ölçüye çevrilince kuzey kayıtları (39,1°K'nin kuzeyi, 22 kayıt) Aralık–Şubat ortalamasıyla 12,8–17,4 °C'ye denk geliyor ve 22'nin 9'u 15,3'ün altında kalıyor (kış minimumuyla 21'i). Doğru okuma: tür, #31'in sınır aldığı 15,3 °C'den soğuk sularda da kaydedilmiş; bu, o değerin bir dayanma ya da yerleşme sınırı olarak tutmadığını gösteriyor. 15,3 °C de sınanmış bir Akdeniz bulgusu değil: #31 onu laboratuvar sonuçlarından (Kimball vd. 2004, beslenmenin kesildiği sıcaklık) varsayıyor. Bizim 17,21 °C'lik eşiğimiz de bir sınır değil; yılların havuzlandığı bir ulaşma olasılığı eşiği (`docs/analiz-olcutler.md`, "Eşiği okurken"); 2016–2025'te kaydı olan hücrelerin çoğu onun altında. *(Düzeltme #43: önceki cümle "tanımlar farklı, doğrudan karşılaştırılamaz" diyordu.)*
- Selanik Körfezi, Limni ve Strymonikos için hiçbir yerel PDF'de kayıt bulamadım.

## 4. Soru 1 — Mevcut ölçüm neden 2021'den beri 39,02'de sabit?

Tüm alan, temiz veri, `04_analiz.py`'deki gibi birikimli hücreler. p95 ve p99, hücre enlemlerinin 95. ve 99. yüzdeliğidir.

| Yıl | Hücre | p95 | p99 | En kuzey | 39,1'in kuzeyindeki hücre | Hücre sayısının %5'i |
|---|---|---|---|---|---|---|
| 2013 | 8 | 34,78 | 34,78 | 34,78 | 0 | 0,4 |
| 2014 | 24 | 36,74 | 36,78 | 36,78 | 0 | 1,2 |
| 2015 | 45 | 36,78 | 36,78 | 36,78 | 0 | 2,2 |
| 2016 | 57 | 36,78 | 36,89 | 37,03 | 0 | 2,9 |
| 2017 | 91 | 36,90 | 37,28 | 37,28 | 0 | 4,5 |
| 2018 | 117 | 37,28 | 38,58 | 40,78 | 1 | 5,9 |
| 2019 | 165 | 38,03 | 40,37 | 40,78 | 3 | 8,2 |
| 2020 | 201 | 38,78 | 40,28 | 40,78 | 7 | 10,1 |
| 2021 | 210 | **39,03** | 40,28 | 40,78 | 9 | 10,5 |
| 2022 | 213 | **39,03** | 40,28 | 40,78 | 10 | 10,7 |
| 2023 | 217 | 39,08 | 40,28 | 40,78 | 11 | 10,9 |
| 2024 | 220 | 39,04 | 40,28 | 40,78 | 11 | 11,0 |
| 2025 | 226 | **39,03** | 40,28 | 40,78 | 11 | 11,3 |
| 2026 | 230 | **39,03** | 40,28 | 40,78 | 11 | 11,5 |

**Açıklama:**
1. p95, en kuzeydeki hücrelerin yaklaşık %5'ini dışarıda bırakır. 2021'den sonra bu, 10–11 hücre demek.
2. 39,1'in kuzeyinde tam 9–11 hücre var. Yani bu hücrelerin hepsi p95'in "dışarıda bıraktığı" kısma düşüyor. p95 de bir alttaki enlem sırasına, 39,025'e (3–4 hücre) oturuyor.
3. p95'in yükselmesi için 39,1'in kuzeyindeki hücre sayısı, toplam hücre sayısının %5'inden hızlı artmalı. Oysa güneyde de her yıl yeni hücre ekleniyor; bu, kuzeydeki artışı "seyreltiyor".
4. Hücreler 0,25°'lik basamaklarla dizildiği için p95 de yalnız 38,775 / 39,025 / 39,275 gibi değerler arasında atlıyor. Küçük ilerlemeler görünmüyor.
5. Aynı dönemde en kuzey hücre 40,78'de, p99 40,28'de sabit. Yani "kuzey kenarı" 2019–2020'de zaten 40°K'nin üzerine çıkmış; p95 bunu hiç göstermiyor.

**Gözlem çabası:** Her yıl ilk kez işgal edilen hücrelerin hangi veri setinden geldiğine baktım:

| Yıl | Yeni hücre | ORMEF'ten | iNaturalist'ten | Diğer | Temiz kayıt (K1 tarihindeki veri; 2021 #82'den önce 362, şimdi 217) |
|---|---|---|---|---|---|
| 2017 | 34 | 33 | 1 | 0 | 117 |
| 2018 | 26 | 26 | 0 | 0 | 131 |
| 2019 | 48 | 45 | 0 | 3 | 441 |
| 2020 | 36 | 34 | 0 | 2 | 567 |
| 2021 | 9 | 7 | 2 | 0 | 363 |
| 2022 | 3 | 1 | 2 | 0 | 81 |
| 2023 | 4 | 0 | 3 | 1 | 55 |
| 2024 | 3 | 1 | 2 | 0 | 96 |
| 2025 | 6 | 1 | 5 | 0 | 172 |
| 2026 | 4 | 0 | 4 | 0 | 123 |

ORMEF, yayınları ve balıkçılık verisini toplayan bir derleme; kapsamı fiilen 2021–2022'de bitiyor. Ondan sonra yeni hücreleri yalnız iNaturalist ekliyor, o da az sayıda. "2021'den sonra durma", gözlem kaynağının kurumasıyla aynı zamana denk geliyor. Bu yüzden durmayı tek başına sıcaklıkla açıklamak doğru olmaz.

## 5. Soru 2 — Üç alternatif cephe ölçümü (2013–2026)

Hepsi aynı hücre eşlemesiyle ve temiz veriyle hesaplandı. Sağdaki iki sütunda, bu belgenin önerdiği 2 hata kaydı (#1 ve #19) çıkarılmış.

| Yıl | (a) Yeni hücrelerin en kuzeyi | (a) En kuzey 3 yeni hücrenin ortalaması | (b) Yerleşik hücrelerin en kuzeyi | (b) Yerleşik hücrelerin p95'i | (c) Ege şeridi p95 | (c) Ege şeridi en kuzey | (c) Ege şeridi yerleşik en kuzey | (c) Ege p95, 2 hata çıkmış | (a) Yeni en kuzey, 2 hata çıkmış |
|---|---|---|---|---|---|---|---|---|---|
| 2013 | 34,78 | 34,69 | 34,53 | 34,53 | — | — | — | — | 34,78 |
| 2014 | 36,78 | 36,69 | 34,78 | 34,73 | — | — | — | — | 36,78 |
| 2015 | 36,78 | 36,69 | 36,28 | 36,28 | 35,28 | 35,28 | — | 35,28 | 36,78 |
| 2016 | 37,03 | 36,78 | 36,78 | 36,53 | 36,65 | 37,03 | 35,28 | 36,65 | 37,03 |
| 2017 | 37,28 | 37,28 | 36,78 | 36,78 | 37,28 | 37,28 | 35,53 | 37,28 | 37,28 |
| 2018 | 40,78 | 39,03 | 37,28 | 36,84 | 37,51 | 40,78 | 37,28 | 37,28 | 38,78 |
| 2019 | 40,53 | 39,94 | 38,78 | 37,03 | 39,03 | 40,78 | 37,53 | 38,46 | 40,53 |
| 2020 | 40,28 | 39,69 | 40,53 | 37,78 | 39,28 | 40,78 | 40,53 | 39,03 | 40,28 |
| 2021 | 40,03 | 39,61 | 40,53 | 38,33 | 39,68 | 40,78 | 40,53 | 39,36 | 40,03 |
| 2022 | 40,03 | 37,94 | 40,53 | 38,78 | 40,03 | 40,78 | 40,53 | 39,65 | 40,03 |
| 2023 | 39,28 | 38,03 | 40,53 | 38,78 | 40,03 | 40,78 | 40,53 | 39,55 | 39,28 |
| 2024 | 38,53 | 34,94 | 40,53 | 38,78 | 40,00 | 40,78 | 40,53 | 39,53 | 38,53 |
| 2025 | 38,28 | 37,94 | 40,53 | 39,03 | 39,90 | 40,78 | 40,53 | 39,48 | 38,28 |
| 2026 | 39,03 | 37,69 | 40,53 | 39,03 | 39,83 | 40,78 | 40,53 | 39,44 | 39,03 |

(b) "Yerleşik" = o yıla kadar en az iki farklı yılda kaydı olan hücre. (c) Ege şeridi = 23–27,5°D.

**Her ölçüm neyi ölçüyor, zayıf yanı ne:**

- **(a) O yıl ilk kez işgal edilen hücrelerin en kuzeyi.** *Ölçtüğü:* türün o yıl ulaştığı en uzak yeni yer, yani "öncü" yayılma. *Zayıf yanı:* tek bir kayda bağlı, çok oynak. Bölge doldukça yeni hücreler içeride açılır ve değer düşer. Nitekim 2023'ten sonra 38–39°K'ye iniyor; bu bir geri çekilme değil, boşlukların dolması.
- **(b) En az iki yılda kaydı olan hücrelerin kuzey sınırı.** *Ölçtüğü:* türün tutunduğu, kalıcı hale geldiği alanın sınırı. *Zayıf yanı:* "en kuzey" sürümü 2020'den beri tek bir kaba balıkçılık noktasına (Meriç ağzı açığı, 40,53) takılı. p95 sürümü ise yerleşme gecikmeli göründüğü için yayılmanın birkaç yıl gerisinden gelir. Bir de ORMEF'in yıl hataları (bkz. §6) aynı gözlemi "iki yıl" gibi gösterebilir. Yine de p95 sürümü 2019'dan 2025'e kesintisiz yükseliyor (37,0 → 39,0); "durma" görünmüyor.
- **(c) Yalnız Ege şeridinde (23–27,5°D) aynı hesap.** *Ölçtüğü:* Ege'deki kuzey yayılımı, batı Yunanistan ve Kıbrıs–Levant hücrelerinin karışması olmadan. *Zayıf yanı:* hücre sayısı az (~120), bu yüzden p95 de yüzdelik gibi seyrelir. 2022'den sonra güneyde yeni hücreler açıldıkça hafifçe düşüyor (40,03 → 39,83; hatalar çıkınca 39,65 → 39,44). Yine de tüm alandaki p95'ten 0,4–1,0° daha kuzeyde.

**K3 için sonuç (öneri, programa işlenmedi):** Tek bir yüzdelik "cephe" sayısı yeterli değil. En az iki ölçüm birlikte raporlanmalı: (a) gibi bir öncü ölçüsü ve (b) gibi bir yerleşik alan ölçüsü. Ege şeridi ayrı gösterilmeli. Hatalı iki kayıt çıkarılmalı. "2021'den beri duruyor" cümlesi ise, 2022 sonrası gözlem çabası ölçülmeden kullanılmamalı.

## 6. Yan bulgu (K2'ye devredilecek)

ORMEF'in iki sürümü farklı:

- Ham verimizde ORMEF iki sürümden geliyor: GBIF'ten eski sürüm (1 754 satır) ve OBIS'ten yeni sürüm (1 957 satır).
- Koordinatlar aynıyken **178 satırda yıl farklı**. Fark çoğunlukla ±1, bazen ±2 yıl; örneğin 2021-09-20 ↔ 2020-09-20.
- Eski sürümdeki **324 koordinat** yeni sürümde hiç yok.
- `03_temizle.py` kaynaklar arası kopyaları "aynı yer + aynı yıl" ile yakalıyorsa, bu satırlar iki ayrı kayıt olarak kalıyor. Hücre J'deki #19 bunun bir örneği.
- Bu durum hem kayıt sayısını hem hücrelerin "ilk yılını" etkiliyor. K2'de ORMEF'in tek sürümünün (güncel OBIS sürümünün) kullanılması önerilir.
- Ayrıca ham veride 39,1°K'nin kuzeyinde 2008–2010 tarihli 7 ORMEF/UAegean kaydı var (Ragkousis vd. 2023 kaynaklı). Bunlar "ilk kayıttan önce" kuralıyla eleniyor. Tarihleri bir yer tutucu gibi duruyor; Karar 3 ile birlikte bakılmalı.

## 7. Yürütücü kararları

### Karar 1 — Kuzeydeki kayıtlar

**Soru:** §2'deki öneriler onaylanıyor mu?
- #1 (Strymonikos 2018) ve #19 (Sığrı 2020 kopyası) **hata** → cephe hesaplarından çıkar.
- #6 (Athos 2019) **tek seferlik** → kayıt kalır, gerçek gözlem.
- Geri kalan 21 kayıt **yerleşik**.
- Meriç ağzı açığı (B) konumu kaba olarak işaretlensin.

**Yanıt (2026-11-12, Yürütücü):** **Onaylandı.** #1 ve #19 hata olarak cephe hesaplarından çıkar; #6 tek seferlik; kalan 21 kayıt yerleşik; Meriç ağzı açığı (B) "konum kaba" diye işaretlenir. Uygulama K2 (işaretleme) ve K3'te (cephe ölçümü) yapılır.

### Karar 2 — Batı sınırı

**Soru:** Çalışma alanı batıya 18°D'ye genişletilsin mi (K4), yoksa batı hızı sonuçlardan kalıcı olarak çıkarılsın mı?

Planın §3'teki önerisi: ya **şimdi** genişlet ya da **kalıcı olarak** çıkar. "Yedek haftada bakarız" seçeneği en kötüsü, çünkü o zaman bütün analiz baştan yapılır. Vakit kısıtlıysa çıkarmak daha güvenli.

K1'in bu karara katkısı sınırlı. Bu belgedeki bulgular kuzey cephesiyle ilgili ve projenin ana sorusu kuzey yayılımı ile kış sıcaklığı. Batı hızı çıkarılsa da bu belgedeki alternatif kuzey ölçümleri aynen geçerli kalır. K4 ise sıcaklık verisini yeniden indirmeyi gerektirir. Bu yüzden K1 açısından **kalıcı olarak çıkar** daha az riskli.

**Yanıt (2026-11-12, Yürütücü):** **Batı hızı sonuçlardan kalıcı olarak çıkarılır; alan genişletilmez (K4 yapılmaz).** Batı tarafı şöyle anlatılır:
1. 2013–2019 batı ilerlemesi (~156 km/yıl) yalnız **alt sınır** olarak verilir: "2019'da alan sınırına (22°D) ulaştı; gerçek hız bundan küçük değildir."
2. 22°D'nin batısındaki ilk kayıtlar (Kefalonya, Korfu, Sicilya, Malta, Tunus, Hırvatistan) literatürden bir tabloyla taslağa eklenir; hız ya da sıcaklık analizi yapılmaz.
3. Alanı batıya genişletmek ve batıda sıcaklık ilişkisini sınamak "proje sonrası" işlere yazılır.

Bunun bedeli: batıdaki yayılmanın kış sıcaklığına bağlı olup olmadığı bu projede sınanmaz.
