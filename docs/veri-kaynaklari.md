# Veri Kaynakları ve Atıflar

| Kaynak | Ne için | Erişim | Atıf durumu |
|---|---|---|---|
| GBIF | *Pterois miles* görülme kayıtları | `scripts/01_indir.py` | Resmi indirme, DOI [10.15468/dl.8yec2h](https://doi.org/10.15468/dl.8yec2h) (aşağıda). |
| OBIS | *Pterois miles* görülme kayıtları | `scripts/01_indir.py` | API indirmesi, 2026-10-31, 2.926 kayıt; dondurulmuş (aşağıda). |
| GBIF + OBIS (hedef grup) | Arka plan: 19 kıyı balığının kayıtları (#17) | `scripts/arka_plan.py` | Açık API, 2026-12-28; GBIF 9.625, OBIS 3.192 kayıt; dondurulmuş (aşağıda). |
| NOAA NCEI World Ocean Atlas 2023 | Yüzey tuzluluğu (#18, ikinci deneme) | `scripts/ek_degiskenler.py` | Açık dosya sunucusu, 2026-12-28 (aşağıda). |
| ESA Ocean Colour CCI v6.0 | Klorofil-a (#18, ikinci deneme) | `scripts/ek_degiskenler.py` (NOAA PIFSC OceanWatch ERDDAP) | Açık, 2026-12-28 (aşağıda). |
| NOAA Coral Reef Watch CoralTemp (aylık, 5 km) | Deniz yüzeyi sıcaklığı, 1985– | `scripts/02_sicaklik.py` (NOAA PIFSC OceanWatch ERDDAP, `CRW_sst_v3_1_monthly`; aşağıda) | NOAA CRW atıf biçimi kullanılacak. |
| OBIS mpaeu dağılım modeli (*P. miles*) | Yalnız karşılaştırma (#106); analize girmez | `scripts/mpaeu.py --indir` (açık S3) | 2026-12-29; CC BY-NC 4.0; Zenodo DOI (aşağıda). |
| NOAA NCEI ETOPO 2022 (60″) | Deniz derinliği | `scripts/05_degiskenler.py` (aynı ERDDAP, `ETOPO_2022_v1_60s`; aşağıda) | NCEI atfı (aşağıda). |
| Türkçe literatür | Uluslararası veri tabanlarında olmayan kayıtlar | `data/raw/literatur_kayitlari.csv` (elle, PDF'lerden; #5) · liste `docs/literatur-listesi.md` | Her kayıt kendi yayınına atıflı (`liste_no`, `kaynak_kunye`, `yayindaki_yer`). PDF'ler telif nedeniyle repoda yok; yalnız yayındaki olgular (yer, tarih, derinlik) çıkarıldı. Yer adından konumlananlar OpenStreetMap (Nominatim) ile kontrol edildi (2026-11-06, #38). |
| GBIF içindeki ORMEF veri seti | GBIF kayıtlarının 1.754'ü (`8ce8e762-…`) | GBIF indirmesinin parçası | *Occurrence Records of Mediterranean Exotic Fishes* v1.1, literatürden derlenmiş bir veri tabanı. Bu yüzden Türkçe literatür kayıtlarının bir kısmı GBIF'te zaten var; `03_temizle.py` bunları ayrı bir adımla eliyor (#38 madde 1). |

## GBIF resmi indirmesi

- **DOI:** [10.15468/dl.8yec2h](https://doi.org/10.15468/dl.8yec2h)
- **İndirme anahtarı:** `0019936-261023074918325` · [indirme sayfası](https://www.gbif.org/occurrence/download/0019936-261023074918325)
- **İndirme tarihi:** 2026-10-31 (GBIF saatiyle 21:45 UTC; Türkiye saatiyle 1 Kasım 00:45)
- **Filtre:** tür *Pterois miles* (taksonomi: Catalogue of Life); koordinatlı kayıtlar; alan `POLYGON((22 30,37 30,37 41,22 41,22 30))`
- **Biçim:** Simple occurrence data (sekmeyle ayrılmış CSV)
- **Kayıt sayısı:** 3.162 · 12 veri seti
- **Lisans:** CC BY-NC 4.0 (ticari olmayan kullanım, atıf zorunlu)
- **Saklama:** GBIF zip dosyasını 2027-04-30'a kadar tutuyor; DOI kalıcı. Zip `data/raw/` altına iner ve repoya girmez (`.gitignore`).
- **Zip silinince:** `01_indir.py` zip'i indiremezse hata vermez; repodaki `data/raw/gbif.csv`'yi kullanır ve "UYARI: GBIF zip'i indirilemedi" yazar. Bu dosya zip'in içeriğiyle aynıdır (seçilen sütunlar, `key`'e göre sıralı).
- **Lisans uyarısı:** Kayıtların bir kısmı CC BY-NC 4.0 lisanslı olduğu için bu veriden türetilen temiz veri seti de (`data/temiz_kayitlar.csv` ve açık depoda yayımlanacak hali) en az **CC BY-NC 4.0** ile yayımlanmalı; CC BY ya da CC0 seçilemez. Ticari kullanım yok, atıf zorunlu.
- **Atıf:** GBIF.org (31 October 2026) GBIF Occurrence Download https://doi.org/10.15468/dl.8yec2h
- **Ön çalışmayla karşılaştırma:** API aramasıyla aynı 3.162 kayıt; koordinat, yıl, kayıt türü ve belirsizlik değerleri birebir aynı. Temizleme ve analiz sonuçları değişmedi (2.472 temiz kayıt).
- **Sitede aynı aramayı kurmak:** `taxon_key=2334433` içeren bağlantı yeni gbif.org arayüzünde 0 sonuç veriyor. "Scientific name" filtresine *Pterois miles* yazıp listeden seçmek gerekir.

## OBIS indirmesi

- **Yöntem:** OBIS API (`api.obis.org/v3/occurrence`), `scientificname=Pterois miles`, aynı alan (`POLYGON((22 30,37 30,37 41,22 41,22 30))`)
- **İndirme tarihi:** 2026-10-31 (dosyanın repoya girdiği commit `57131a3`)
- **Kayıt sayısı:** 2.926
- **Dondurma:** OBIS indirmeleri DOI almıyor ve her indirme biraz farklı olabiliyor. Bu yüzden `data/raw/obis.csv` repoda saklanıyor ve `01_indir.py` bu dosya varsa OBIS'i yeniden indirmiyor. Yeniden indirmek için `python scripts/01_indir.py --yeniden`; yapılırsa yeni tarih ve kayıt sayısı buraya yazılmalı.

## Hedef-grup kayıtları (#17)

- **Yöntem:** giriş gerektirmeyen açık API'ler. GBIF: `api.gbif.org/v1/occurrence/search`, her tür için `scientificName=<tür>`, `geometry=POLYGON((22 30,37 30,37 41,22 41,22 30))`, `hasCoordinate=true`, `year=2016,2025`, `datasetKey=` aslan balığının temiz kayıtlarındaki 11 GBIF veri seti. OBIS: `api.obis.org/v3/occurrence`, aynı tür ve alan, `startdate=2016-01-01`, `enddate=2025-12-31`, `datasetid=` ORMEF v1.1 (`e054ac7c-…`). Türler ve gerekçe: `docs/analiz-model.md` §1.
- **Erişim tarihi:** 2026-12-28.
- **Kayıt sayısı:** GBIF 9.625 (10 veri setinden: iNaturalist 7.705, Yunan denizlerinin yabancı türleri 1.300, Observation.org 292, INPA 168, BioObs 71, NABU naturgucker 25, Diveboard 22, iBOL 22, Seawatchers 17, CBMR-AFORO 3), OBIS 3.192 (ORMEF). Temizlik sonrası kıyı hücrelerinde 8.287.
- **Dondurma:** `data/raw/hedef_grup_gbif.csv` (1,5 MB) ve `hedef_grup_obis.csv` (0,5 MB) repoda; varsa yeniden indirilmez. Yenilemek: `python scripts/arka_plan.py --yeniden`; yapılırsa tarih ve sayılar buraya yazılmalı.
- **Kişisel bilgi:** gözlemci adı dosyaya yazılmaz; yalnız kopya ayıklama için adın kısa özeti (SHA-1, 10 karakter) tutulur. Dış servise ad, e-posta ya da proje adı gönderilmedi.
- **Atıf:** GBIF.org (28 December 2026) GBIF Occurrence Search, https://api.gbif.org/v1/occurrence/search, veri setleri yukarıda. OBIS (2026) Ocean Biodiversity Information System, Intergovernmental Oceanographic Commission of UNESCO, www.obis.org, erişim 2026-12-28; ORMEF v1.1 kendi künyesiyle. Lisans: iNaturalist kayıtlarının bir kısmı CC BY-NC; türetilen dosyalar da en az CC BY-NC 4.0.
- **DOI yok:** arama API'si DOI vermez. Yayından önce GBIF'te "derived dataset" kaydıyla bu kayıtlar için DOI alınabilir; bu adım GBIF hesabıyla giriş ister, Yürütücü yapar.

## Tuzluluk ve klorofil (#18, ikinci deneme)

- **Tuzluluk:** NOAA NCEI World Ocean Atlas 2023, 2015–2022 on yılı (`B5C2`), yıllık ortalama `s_an`, 0,25°, yüzey (0 m). Dosya `https://www.ncei.noaa.gov/data/oceans/woa/WOA23/DATA/salinity/netcdf/B5C2/0.25/woa23_B5C2_s00_04.nc` (811 MB). Dosyanın tamamı indirilmedi; HTTP aralık istekleriyle yalnız gereken parçalar okundu (`UzakDosya`). Erişim 2026-12-28. Saklanan: çalışma alanının yüzey kesiti `data/raw/tuzluluk.csv` (1.221 deniz noktası).
  - *Not:* aynı sunucunun THREDDS alt kümeleme servisi 2026-12-28'de yanıt vermedi. Ifremer'in SeaDataCloud ERDDAP'ı 503 verdi. Uydu tuzluluğu (SMOS, SMAP) kıyıda karadan etkilendiği için kullanılmadı.
  - *Atıf (cilt):* Reagan, J.R., D. Seidov, Z. Wang, D. Dukhovskoy, T.P. Boyer, R.A. Locarnini, O.K. Baranova, A.V. Mishonov, H.E. Garcia, C. Bouchard, S.L. Cross ve C.R. Paver, 2024. World Ocean Atlas 2023, Volume 2: Salinity. A. Mishonov, teknik editör. NOAA Atlas NESDIS 90. https://doi.org/10.25923/70qt-9574
  - *Atıf (veri seti, NCEI'nin önerdiği):* Reagan, J.R., T.P. Boyer, H.E. García, R.A. Locarnini, O.K. Baranova, C. Bouchard, S.L. Cross, A.V. Mishonov, C.R. Paver, D. Seidov, Z. Wang ve D. Dukhovskoy, 2024. World Ocean Atlas 2023. NOAA National Centers for Environmental Information. Dataset. NCEI Accession 0270533.
  - *Doğrulama (#42 K1, 2026-12-29):* NCEI'nin kendi sayfalarıyla karşılaştırıldı (`ncei.noaa.gov/products/world-ocean-atlas`, `ncei.noaa.gov/access/world-ocean-atlas-2023/`). Eski satırdaki yıl, başlık ve seri numarası doğruydu; tam yazar listesi, teknik editör ve DOI eklendi. Yıl yalnız ürün sayfasında yazıyor (2024). Sayfa sayısı sayfalarda yok; PDF'in kendisi açılmadı.
- **Klorofil:** ESA Ocean Colour CCI v6.0, aylık, 1/24° (~4 km), `chlor_a`. NOAA PIFSC OceanWatch ERDDAP `esa-cci-chla-monthly-v6-0`, sorgu `chlor_a[(YYYY-01-01):1:(YYYY-12-01)][(41):1:(30)][(22):1:(37)]`, 2016–2025, yıl başına bir istek. Erişim 2026-12-28. Saklanan: pikselde aylık log10 değerlerinin ortalaması `data/raw/klorofil.csv` (47.546 deniz pikseli); yıllık `.nc` dosyaları geçici klasörde kalır, repoya girmez.
  - *Lisans ve atıf:* ESA CCI veri politikası, serbest ve açık erişim. Sathyendranath, S. vd. 2019. An ocean-colour time series for use in climate studies: the experience of the Ocean-Colour Climate Change Initiative (OC-CCI). *Sensors* 19, 4285. Veri: ESA Ocean Colour CCI v6.0, Plymouth Marine Laboratory.
- Dış servise ad, e-posta ya da proje adı gönderilmedi.

## OBIS mpaeu dağılım modeli (#106; yalnız karşılaştırma, analize girmez)

- **Ne:** OBIS'in MPA Europe projesi için ürettiği *Pterois miles* (AphiaID 218077) dağılım modeli, `model=mpaeu`, ensemble (rastgele orman + XGBoost ortancası), bugünkü iklim; model tarihi 2025-06-16 (`log.json`), dosyalar S3'te 2025-09-28 tarihli.
- **Erişim:** `https://obis-maps.s3.amazonaws.com/sdm/species/taxonid=218077/model=mpaeu/` (açık S3, giriş yok), 2026-12-29. İndirilen 6 dosya (tahmin 11,0 MB, maske 1,0 MB, eşikler, log, değişken önemi, CV ölçüleri): `python scripts/mpaeu.py --indir` → `data/raw/mpaeu/` (`.gitignore`'da; depoda yok). Dosya adları ve SHA-256 özetleri `data/mpaeu_karsilastirma.json`'da. Depoya giren yalnız türetilmiş 0,25° hücre tablosu `data/mpaeu_hucre.csv`.
- **Yöntem bilgisi kaynağı:** modelin kendi `log.json`'ı (değişkenler, derinlik katmanı `depthmean`, nokta sayısı, blok boyu) ve mpaeu belgesi (`github.com/iobis/mpaeu_docs`, `sdms.qmd`: Bio-ORACLE 2000–2020, mekânsal blok, CBI; `datause.qmd`: değerler ×100, maske bantları), 2026-12-29.
- **Lisans:** veri seti bütünüyle **CC BY-NC 4.0**; *P. miles* için `species-details.csv`'de `possibleLicense = CC-BY-NC` (`github.com/iobis/mpaeu_maps`, 2026-12-29). Kod (mpaeu_sdm) CC BY 4.0 IGO. Bizim türetilmiş tablomuz da CC BY-NC 4.0 altında, atıfla.
- **Atıf:** Principe, S. C., Provoost, P., Appeltans, W., Assis, J., Burrows, M. T., Stephenson, F., Addamo, A. ve Costello, M. J. (2026). Species distribution models for marine species occurring in European waters – OBIS/MPA Europe (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.23018410 (yazar listesi `mpaeu_maps` README'sinden; DataCite kaydında ilk üç yazar aynı). mpaeu, modelde kullanılan OBIS/GBIF veri setlerinin de birlikte atfedilmesini istiyor (`mpaeu_sdm` README).
- Dış servise ad, e-posta ya da proje adı gönderilmedi.

## Sıcaklık indirmesi (#11)

- **Ürün:** CoralTemp v3.1 aylık ortalama, 5 km. **Erişim:** `https://oceanwatch.pifsc.noaa.gov/erddap/griddap/CRW_sst_v3_1_monthly`, 2026-12-25; her 5. hücre (0,25°), 1985-01 – 2026-11 (503 ay, ~55 MB).
- **Neden değişti:** ilk indirme `coastwatch.pfeg.noaa.gov` (`NOAA_DHW_monthly`, yalnız Şubat, Mart, Ağustos) idi; bu sunucu 2026-12-25'te açılmadı.
- **Karşılaştırma:** eldeki 126 ayın tamamı (42 yıl × Şubat, Mart, Ağustos) yeni kaynakla karşılaştırıldı: ızgara ve kara/deniz hücreleri birebir aynı; 169.596 deniz değerinden 169.578'i aynı, 18'i (hepsi 2022 Şubat) 0,01 °C farklı. `04_analiz.py`'nin sonuç dosyaları ve şekilleri değişmedi.
- **Lisans:** NOAA Coral Reef Watch verisi kısıtsız kullanılabilir; kaynak gösterilmesi istenir.

## Derinlik (#11)

- **Veri:** ETOPO 2022, 60 yay-saniyesi (~1,8 km), buz yüzeyi sürümü. Erişim: NOAA PIFSC OceanWatch ERDDAP, `ETOPO_2022_v1_60s`, 2026-12-25.
- **İşleme** (`data/raw/derinlik.csv`; ham indirme ~18 MB, saklanmaz):
  - her 0,25° hücre karesine düşen deniz noktalarının (yükseklik < 0) medyanı (`derinlik_m`);
  - karedeki 0–30/50/100 m deniz payı (`sig_pay_*`, ilk tanım);
  - **toplama alanındaki** 0–30/50/100 m nokta sayısı (`sig_nokta_*`; kıyı tanımı, #89). Toplama alanı: en yakın hücre merkezi, < 0,3°; merkez içermeyen kapalı bölgeler sayılmaz.
- **İndirme kutusu:** 29,875–41,158°K, 21,875–37,158°D. Batı kenarındaki 3 hücrenin toplama alanı kutunun dışına taşıyor (ör. 33,025°K 22,025°D: 0–50 m nokta 29 yerine 19). Bu hücrelerin kıyı durumu değişmiyor (#89).
- **Lisans:** serbestçe kullanılabilir ve dağıtılabilir; hukuki kullanım ve seyrüsefer için değildir, hata içerebilir.
- **Atıf:** NOAA National Centers for Environmental Information (2022). ETOPO 2022 15 Arc-Second Global Relief Model. NOAA National Centers for Environmental Information. https://doi.org/10.25921/fd45-gt74. Erişim: 2026-12-25. NOAA bu tek atfı ve DOI'yi 15, 30 ve 60 yay-saniyelik sürümlerin hepsi için öneriyor (ürün sayfası, #41'de denetlendi); projede **60 yay-saniyelik sürüm** kullanıldı.
- **Elle karşılaştırma (analize girmez):** Yürütücü sığ şeridi EMODnet Bathymetry'nin harita görüntüleyicisinde denetledi (H5). Erişim: yaklaşık 2026-12-25/26 (Yürütücünün hatırladığı, Hafta 5 raporunun tarihleriyle uyumlu; o gün not edilmedi). Kullanılan EMODnet DTM sürümü kaydedilmedi; yayında anılacaksa sürüm yeniden bakılarak yazılmalı (#27).

## Atıf biçimleri

- **OBIS:** OBIS (2026) Ocean Biodiversity Information System. Intergovernmental Oceanographic Commission of UNESCO. https://obis.org. Erişim: 2026-10-31.
- **NOAA CoralTemp:** NOAA Coral Reef Watch (2018, sürekli güncelleniyor). NOAA Coral Reef Watch Version 3.1 Monthly Global 5km Satellite Coral Bleaching Heat Stress Monitoring Product Suite (CoralTemp aylık SST, `CRW_sst_v3_1_monthly`). NOAA PIFSC OceanWatch ERDDAP. Erişim: 2026-12-25. Kara maskesi aynı ürün ailesinden (`NOAA_DHW_monthly`, `mask`, 2020-02), 2026-10-31.
- **ORMEF (OBIS'teki güncel sürüm, `e054ac7c-…`; temiz kayıtların %57'si):** Azzurro E, D'Amen M, Biancone N (2026). ORMEF_v1: Occurrence Records of Mediterranean Exotic Fishes (updated to 01/01/2026). Version 1. Occurrence dataset. https://ipt.medobis.eu/resource?r=ormefmediterraneanexoticfishes. Lisans CC BY-NC 4.0. (OBIS veri seti sayfasından, 2026-12-29.)

> Biçimler son kullanımdan önce kaynakların kendi atıf sayfalarından kontrol edilmeli.

## Bölgelerin yayımlanmış ilk kayıt yılları (`03_temizle.py` → `FIRST_RECORDS`; K2, #58)

Bu tablo kayıt **silmek** için değil, **işaretlemek** için kullanılır: bölgenin ilk kayıt yılından önceye tarihlenen kayıt `ilk_kayittan_once = True` olur ve temiz dosyada kalır.
Kural: bölge için yerel PDF'lerde (`literatur/pdf/`, numara = `docs/literatur-listesi.md`) geçen **en erken gözlem yılı**; tek kalmış bir kayıt ya da yayında aktarılan kişisel bildirim de sayılır. Sayfa = PDF sayfası (s.); dergi sayfası yalnız PDF'te okunabildiyse yazıldı. Kontrol tarihi 2026-11-12.

| Sıra | Bölge | Kutu (°K / °D) | İlk yıl | Kaynak ve sayfa |
|---|---|---|---|---|
| 1 | Kıbrıs | 34,4–35,8 / 32,0–34,7 | 2013 | Bariche vd. 2013 (#27) s.3: Şubat 2013'te Kıbrıs'ta iki kayıt (Evripidou 2013). Kletou vd. 2016 (#29) s.3, Şekil 2: Amathounta (Limasol), Şubat 2013, "Kıbrıs'ın ilk iki kaydından biri" |
| 2 | Girit | 34,5–35,75 / 23,0–26,4 | 2015 | Yapıcı 2018 (#30) s.4 (dergi s.470), Tablo 1: Kavo Sidero (KD Girit), Kasım 2015 (Dailianis vd. 2016) |
| 3 | Güneydoğu Ege (Onikiadalar, Muğla–Aydın kıyısı) | 34,5–37,5 / 26,4–28,5 | 2008 | Dimitriadis vd. 2020 (#31) s.4: 2014'e kadar yalnız Levant'ta, "Ege'den tek istisna Kalimnos 2008". Sürekli varlık 2015'te başlar: Yapıcı 2018 (#30) dergi s.470, Tablo 1, Rodos 2015-07-15 (Crocetta vd. 2015) |
| 4 | Türkiye güney kıyısı | 36,0–37,5 / 28,5–36,3 | 2004 | Turan & Öztürk 2015 (#2) s.2 (dergi s.335): Gazipaşa (Antalya), Mayıs 2004 gözlemi (kişisel bildirim). Belgelenmiş ilk örnek: Turan vd. 2014 (#1) s.2, İskenderun (Kaleköy) 2014-04-13 |
| 5 | Orta, batı ve kuzey Ege | 35,0–41,0 / 22,0–28,5 (1–3 dışında kalan) | 2016 | Dimitriadis vd. 2020 (#31) s.4: Ege'de 2014'e kadar yalnız Kalimnos 2008, 2015'te güney Ege, 2016'da güney Mora; s.5: orta ve güney Ege'ye 2016–2018'de yayıldı |
| 6 | Libya / Mısır batısı | 30,0–35,0 / 22,0–32,0 | **kaynaksız** | Yapıcı 2018 (#30) s.3 (dergi s.469): 2018'e kadar Libya ve Mısır kıyısında yayımlanmış kayıt yok. Libya'nın ilk kaydı Al Mabruk & Rizgalla 2019 yalnız atıf olarak görüldü (Dimitriadis vd. 2020 s.5; Bottacini vd. 2024 #33 kaynakçası); gözlem yılı yerel PDF'lerde doğrulanamadı. Bölge adı yazılır, kayıt işaretlenmez |
| 7 | Levant | 30,0–37,5 / 32,0–37,0 | 1991 | Golani & Sonin 1992: Turan vd. 2014 (#1) s.1 (Hayfa Körfezi, 1991); Yapıcı 2018 (#30) dergi s.470, Tablo 1 (Herzliya, Temmuz 1991). Yer adı iki kaynakta farklı, yıl aynı |

**Eski tablodan farklar.**
- "Ege / Yunanistan 2015" satırı Corsini-Foka & Kondylatos 2015'e dayanıyordu; bu yayın bulunamadı. Satır üçe bölündü (2, 3, 5) ve her parça bulunan bir kaynağa bağlandı. Rodos'un 2015 kaydının kaynağı Crocetta vd. 2015'tir.
- "Libya / Mısır batısı 2012" bir varsayımdı ("Kıbrıs eşiği varsayıldı"); artık **kaynaksız**.
- Kıbrıs 2012 → 2013 (Jiménez vd. 2016 yerel PDF'lerde yok; bulunan iki kaynak Şubat 2013 diyor). Veride Kıbrıs'ın en eski kaydı 2013 olduğu için sonuç değişmedi.
- Türkiye güney kıyısı 2014 → 2004 ve Güneydoğu Ege 2015 → 2008: kural "yayında geçen en erken gözlem". 2004 tarihi kesin değil: aynı ilk yazarın başka bir yayını aynı gözleme 2014 diyor (`docs/literatur-listesi.md`, "Tarih çelişkisi"). Eski tablo belgelenmiş ilk örneği kullanıyordu. Katı sürüm (Türkiye 2014, GD Ege 2015) seçilseydi işaretli kayıt 12 değil 17 olurdu (Antalya 2005, Kaş 2009, Fethiye 2013, Kalimnos 2008, Rodos 2014). Kalimnos 2008 kaydı Dimitriadis vd.'nin bildirdiği kayıtla aynı yerde ve yılda.
- Ham verideki 39,1°K kuzeyi 2008–2010 tarihli ORMEF kayıtlarının kaynağı olarak Ragkousis vd. 2023 görünüyor (`docs/analiz-kuzey-kayitlari.md` §6); bu yayın yerel PDF'lerde yok, doğrulanamadı. Bu kayıtlar 5. bölgede işaretli.

**Kutu kontrolü (2026-11-12).** Kutular kara maskesinin (`data/kara_maskesi.npz`) ve temiz kayıtların üstüne çizilerek bakıldı.
- Eski Ege kutusu (35–41°K, 22–28,5°D) Girit'i, Rodos'u ve Kuzey Ege'yi tek yıla bağlıyordu. Literatürde bu üç alanın ilk yılları farklı: Rodos/Onikiadalar 2008 (tek kayıt) ve 2015, Girit 2015, orta ve kuzey Ege 2016 ve sonrası. Bu yüzden kutu bölündü. Girit kutusunun doğu sınırı (26,4°D) adanın doğu ucunun (Sidero Burnu ~26,3°D) hemen doğusunda; Kasos–Kerpe 26,4°D'nin doğusunda kalır. GD Ege kutusunun kuzey sınırı (37,5°K) Didim'i (37,35°K) içine alır, Sisam'ı (37,7°K) dışarıda bırakır. Kiklad adaları 26,4°D'nin batısında olduğu için 5. bölgededir; Dimitriadis vd. 2020 orta ve güney Ege'yi 2016–2018'e bağlıyor.
- Türkiye güney kıyısı kutusu 28,5°D'den (Dalaman–Dalyan) Hatay'a (36,3°D) kadar kıyıyı tutuyor; Levant kutusuyla çakışan yerde (36–37,5°K, 32–36,3°D) önce geldiği için Türkiye yılı kullanılır.
- Libya kutusunun kuzey kenarı (34,5–35°K) Girit'in güney açıklarına girer; o şerit önce gelen Girit ve GD Ege kutularına düşer.
- Kutu sınırındaki kayıt sıradaki ilk kutuya düşer (sınırlar dahil); testleri `tests/test_temizle.py` (T-03b).

## Simülasyon haritasının görüntüleri ve ek kaynakları (#115)
Analizde kullanılmaz.

| Ne | Kaynak | İzin | Not |
|---|---|---|---|
| Uydu görüntüsü | EOX Sentinel-2 cloudless (2024) | CC BY-NC-SA 4.0 (https://cloudless.eox.at/license-non-commercial, erişim 2026-12-31); künyesi haritada | İnternetten yüklenir, depoda yok |
| Deniz tabanı ve derinlik | EMODnet Bathymetry | Künyesi haritada | İnternetten yüklenir, depoda yok |
| Kıbrıs zemin haritası (bilgi kutusundaki "Zemin haritası" satırı) | DFMR (Kıbrıs Balıkçılık ve Deniz Araştırmaları Dairesi), EMODnet Seabed Habitats üzerinden: "Habitat map of the coastal waters of Cyprus in the Eastern Mediterranean Sea" (CY005001), https://emodnet.ec.europa.eu/geonetwork/srv/api/records/decd1149-b37e-41b5-a379-b068d9782920 | CC-BY 4.0 (kayıt sayfası, erişim 2027-01-02); künyesi kutuda | Yalnız Kıbrıs'ın güney ve batı kıyıları, 0–250 m, 100 m'lik kareler. Tıklanan nokta haritanın sunucusuna sorulur, depoda yok. Model ve puan kullanmaz |
| Kayıt fotoğrafları | GBIF (çoğu iNaturalist) | Fotoğraf başına CC ya da kamu malı; çeken ve izin fotoğrafın altında yazar | Yalnız adresleri `data/raw/gbif_foto_dip.csv`'de |
| Temsili balıklar ve deniz dibi | GBIF/iNaturalist | CC BY 4.0; künyeler `simulasyon/canli.js` | "TEMSİLİ" diye işaretli. Balık fotoğraflarında yüzgeçler hafifçe hareketlendirildi; künyede yazar |
| Haritaya konan balıklar (`simulasyon/balik0–4.png`, `imlec0–4.png`) | Yukarıdaki beş balık fotoğrafı | CC BY 4.0 | Arka planı çıkarıldı; künyede yazar |
| Harita kütüphanesi (`simulasyon/lib/`) | MapLibre GL JS | BSD-3-Clause | Depoda |
| Av türleri (`data/simulasyon_av_turleri.csv`) | Koilakos vd. 2024 (10.3390/fishes9100380); Zannaki vd. 2025 (10.3390/oceans6040084); Savva vd. 2020 (10.1111/jfb.14340) | — | Savva vd.'nin tam metnine ulaşılamadı; yalnız metninden alıntı görüldü (av tablosu okunmadı) |
| Yerli balık kayıtları (`data/raw/yerli_balik_gbif.csv`) | GBIF, aslan balığının veri setleri | Kayıt başına GBIF lisansı | 2026-12-30'da çekildi: kardinal balığı ve iskorpit. Öteki üç tür hedef grubun ham dosyalarından. OBIS'e bu iki tür için bakılmadı |
