# Analiz yöntem notu (K3)

*Hazırlanma: 2026-11-13 · Konu: düzeltme planı K3 (bulgu 1, 2, 5, 6, 15) · Çatı issue: #58*
*Program: `scripts/04_analiz.py` · Sonuçlar: `data/sonuclar.json`, `data/yayilim_cephesi.csv` · Testler: `tests/test_analiz.py`*

Her değişiklik dört satırla anlatılıyor: **ne yapıyorduk · sorun neydi · şimdi ne yapıyoruz · sonuç nasıl değişti.**
"Önce" sayıları repodaki eski `sonuclar.json`'dan (K2 öncesi) alındı.

## Kısa sonuç

- Kuzeye yayılım hızı tek bir sayı değil, iki ölçümle veriliyor: **öncü kenar 45 km/yıl (2013–2025)** ve **yerleşik alanın kenarı 45 km/yıl (2015–2025)**. Aralık seçimine göre hız yaklaşık **40–60 km/yıl** arasında oynuyor.
- Kış sıcaklığı eşiği **15,5 °C'den 14,5 °C'ye** indi (hesabın belirsizlik aralığı 14,3–15,2 °C). Yerleşik cephenin bugünkü hücreleri kışın ortalama **14,3 °C** (12,5–14,6 °C) görüyor.
- Yani "cephe 15–15,5 °C izotermini izliyor" savı bu veriyle **tutmuyor**. Tür, bu değerin yaklaşık 1 °C altına kadar kaydedilmiş (14,5 °C kayıtlı kıyı hücrelerinin 5. yüzdeliği; en soğuk kayıtlı kıyı hücresi 12,3 °C). Bu bir yerleşme sınırı ölçüsü değil.
- Kıyı hücreleriyle sınırlanınca basit model biraz daha iyi ama hâlâ zayıf (AUC 0,65–0,71). Kıyı tanımındaki küçük bir değişiklik bile AUC'yi 0,05 oynatıyor. *#89'dan sonra:* rastgele blok bölümlemelerinin ortancası lojistikte 0,693 (%95: 0,630–0,740), ormanda 0,716 (0,650–0,755); hattın tek bölümlemesi 0,605 / 0,710 (#82'den sonraki sayılar).
- 2026'nın 123 kaydı artık sıcaklıkla eşleşiyor; eşleşmeyen kayıt kalırsa program sayısını yazıyor.

---

## 0. Programın bölünmesi

- **Ne yapıyorduk:** `04_analiz.py` baştan sona tek parça bir betikti; hiçbir parçası ayrı denenemiyordu.
- **Sorun neydi:** Test yazılamıyordu; bir sayının nereden geldiğini bulmak zordu.
- **Şimdi ne yapıyoruz:** Hücre eşleme, cephe, hız, niş, model ve şekiller ayrı fonksiyonlarda. Bölmeden sonra program aynı girdiyle çalıştırıldı.
- **Sonuç nasıl değişti:** Değişmedi. `sonuclar.json`, `yayilim_cephesi.csv` ve 5 şeklin hepsi bayt bayt aynı çıktı (commit `9b55831`).

## a. Cephe ölçümü

- **Ne yapıyorduk:** Kuzey cephesi = o yıla kadar kayıt düşen hücrelerin enleminin 95. yüzdeliği.
- **Sorun neydi:** Bu sayı en kuzeydeki ~11 hücreyi hep dışarıda bırakıyor. Güneyde yeni hücreler doldukça sabit kalıyor; "2021'den beri 39°K'de duruyor" görüntüsü buradan geliyordu (K1).
- **Şimdi ne yapıyoruz:** İki ölçüm birlikte:
  1. **Öncü:** kayıt düşen hücrelerin en kuzeydeki 5'inin ortalama enlemi. Türün ulaştığı en uzak yerleri ölçer; tek bir kayda bağlı kalmaz, güneyin dolmasından etkilenmez.
  2. **Yerleşik:** en az iki ayrı yılda kaydı olan hücrelerin en kuzeydeki 5'inin ortalaması. Türün tutunduğu alanın kenarını ölçer.
  Aynı ölçümler Ege şeridi (23–27,5°D) için ayrıca var. Eski 95. yüzdelik karşılaştırma için tabloda ve şekilde (gri) duruyor.
  Neden "en kuzeydeki 5": 1 hücre tek bir hatalı kayda bağlı kalıyor; yüzdelik ise güney doldukça seyreliyor. 5 hücre, ikisinin arası. 3 ve 10 hücreyle de bakıldı; tablo aynı biçimde ilerliyor.
- **Sonuç nasıl değişti:** Son tam yılda (2025) öncü **40,23°K**, yerleşik **39,98°K**; eski ölçüm 39,02°K. Öncü ölçüsü 2021'den beri 40,23'te sabit; yerleşik ölçüsü 2025'e kadar yükselmeye devam ediyor (39,28 → 39,98).
  **"Cephe duruyor" cümlesi bu hâliyle kalmamalı:** öncü durmuş görünüyor ama bu yıllar gözlem çabasının düştüğü yıllar (bkz. Sınırlılıklar); tutunulmuş alan ise ilerliyor.

Batı cephesi (Karar 2): 2019'da çalışma alanının sınırına (22°D) dayandığı için batı hızı **ölçülmüyor**. `bati_*` anahtarları ve Şekil 2'nin batı paneli kaldırıldı. `yayilim_cephesi.csv`'de `bati_cephe` sütunu duruyor, ama hız için kullanılmaz. 2013–2019 ilerlemesi (~156 km/yıl) yalnız alt sınır olarak anlatılır.

## b. Hızın yıl aralığı

- **Ne yapıyorduk:** Hız 2013–2021 arasından hesaplanıyordu (`SPREAD_YEARS`).
- **Sorun neydi:** Bu aralık sonuç görüldükten sonra seçilmişti. Aralığı biraz kaydırınca hız 33–48 km/yıl arasında oynuyordu.
- **Şimdi ne yapıyoruz:** Veriye bakmadan uygulanabilen bir kural:
  **başlangıç = ölçümün dayandığı hücre sayısının ilk kez 10'a ulaştığı yıl; bitiş = son tam yıl.**
  Son tam yıl = en son kaydın yılı − 1. Veri 2026'da indirildiği için 2026 eksik bir yıl: tabloda ve şekilde (gri) görünüyor ama hıza girmiyor.
  Kural, 1991–2012 arasındaki tek tük erken kayıtların (ör. Türkiye güney kıyısı 2004) cepheyi erken başlatmasını da önlüyor: o yıllarda 10 hücre yok. Kuralla öncü 2013'te, yerleşik 2015'te, Ege öncü 2017'de, Ege yerleşik 2018'de başlıyor.
- **Sonuç nasıl değişti:** Kuralla: öncü **44,8 km/yıl** (2013–2025, R² 0,88), yerleşik **44,9 km/yıl** (2015–2025, R² 0,95); Ege şeridinde 42,4 ve 51,9 km/yıl. Eski ölçüm aynı kuralla 27,2 km/yıl. (Sayılar #82'den sonraki veriyle.)

Bütün makul aralıklar (km/yıl; `sonuclar.json` → `hiz_araliklari` tam tablo):

| Başlangıç | Ölçüm | –2019 | –2021 | –2023 | –2025 | –2026 (eksik yıl dahil) |
|---|---|---|---|---|---|---|
| 2011 | öncü / yerleşik / eski | 45,1 / 40,3 / 8,0 | 56,7 / 48,8 / 21,2 | 53,1 / 52,0 / 25,6 | 46,2 / 48,5 / 24,5 | 42,7 / 46,0 / 23,4 |
| 2013 | öncü / yerleşik / eski | 41,4 / 40,3 / 11,7 | 57,0 / 48,8 / 26,2 | 52,6 / 52,0 / 29,6 | **44,8** / 48,5 / 27,2 | 41,1 / 46,0 / 25,5 |
| 2015 | öncü / yerleşik / eski | — | 72,7 / 40,0 / 38,7 | 59,7 / 47,5 / 38,1 | 46,6 / **44,9** / 31,7 | 41,2 / 42,6 / 28,6 |
| 2016 | öncü / yerleşik / eski | — | 85,0 / 45,4 / 46,3 | 63,2 / 52,1 / 42,0 | 46,3 / 47,2 / 32,9 | 40,0 / 44,1 / 29,0 |

Okuma: 2021'de biten aralıklar hızı büyük gösteriyor (2018–2020 sıçraması içeride, sonraki düzlük dışarıda). Son tam yıla kadar giden aralıklarda iki ölçüm de 45–49 km/yıl çevresinde birleşiyor. Öncü çizgisi düz bir çizgi değil: 2013–2017 yavaş, 2018–2020 hızlı, 2021'den sonra düz. "Hız" bunun ortalaması; tek başına okunmamalı.

## c. İşaretli kayıtlar

- **Ne yapıyorduk:** Analiz K2'nin koyduğu işaretlere hiç bakmıyordu. K2'den sonra cephe 2003'ten başlıyor, kuzey hızı −12,4 km/yıl çıkıyordu.
- **Sorun neydi:** Tarihi bölgedeki ilk kayıttan önceye düşen kayıtlar (kuzeyde 2008–2010 tarihli ORMEF kayıtları gibi) cepheyi yapay olarak erken ve kuzeyde başlatıyordu.
- **Şimdi ne yapıyoruz:** Karar 1: `hata` işaretli 2 kayıt (Strymonikos 2018, Sığrı kopyası) her analizden çıkıyor; ikisi de yalnız ORMEF'in eski sürümündeydi, #82'den beri veride yok. `konum_kaba` 4 kayıt (Meriç ağzı açığı) kalıyor; Athos 2019 kaydı tek seferlik bir gerçek gözlem olarak kalıyor. Karar 3: `ilk_kayittan_once` işaretli 11 kayıt ana analizde dışarıda. (12. kayıt İzmir Körfezi'nin içinde; hiçbir deniz hücresine bağlanamıyor, zaten giremiyor.) Analiz bir de bu 11 kayıt katılarak çalışıyor; sonuç `ilk_kayittan_once_dahil` altında.
- **Sonuç nasıl değişti:**

| | Ana analiz (işaretliler dışarıda) | `ilk_kayittan_once` dahil |
|---|---|---|
| Analize giren kayıt | 2.065 | 2.076 |
| Öncü hızı | 44,8 km/yıl (2013–2025) | 1,8 km/yıl (2008–2025) |
| Yerleşik hızı | 44,9 km/yıl (2015–2025) | 40,0 km/yıl (2015–2025) |
| Kış SST 5. yüzdeliği / eşik | 14,70 / 14,5 °C | 14,27 / 14,5 °C |
| AUC lojistik / orman (tek bölümleme) | 0,605 / 0,710 | 0,605 / 0,710 |

İşaretli kayıtlar katılınca öncü ölçüsü 2008'den itibaren kuzeyde başlıyor ve hız anlamsızlaşıyor. Bu, Karar 3'ün neden gerekli olduğunu gösteriyor. Yerleşik ölçüsü daha az etkileniyor.

## d. Kıyı etkisi

- **Ne yapıyorduk:** Kayıtların kış sıcaklığı bütün deniz hücreleriyle karşılaştırılıyordu. Mann–Whitney testi her kaydı ayrı sayıyordu. Model de bütün deniz hücreleriyle kuruluyordu.
- **Sorun neydi:** Aslan balığı kıyıda yaşar ve kıyıda görülür. Açık deniz hücreleri "yok" sayılınca model kıyı ile açık denizi ayırmayı öğreniyordu, sıcaklığı değil. Aynı hücreden yüzlerce kayıt testi şişiriyordu (p = 10⁻²⁸).
- **Şimdi ne yapıyoruz:** Yalnız **kıyı hücreleri** kullanılıyor: merkezi, kara maskesindeki en yakın kara noktasına en fazla 25 km olan hücreler (1.346 deniz hücresinin 376'sı). *Güncelleme (#89):* tanıma derinlik eklendi (≤ 25 km ve toplama alanında en az bir 0–50 m nokta; 351 hücre); bkz. `docs/analiz-kiyi-tanimi.md`. Her kayıtlı hücre bir kez sayılıyor: kayıt yıllarındaki kış sıcaklığının ortalaması. Arka plan, bütün kıyı hücrelerinin 2016–2025 ortalaması. Eşik, kayıtlı hücrelerin 5. yüzdeliği. Hücreler 1.000 kez yeniden örneklenerek eşiğin belirsizlik aralığı da hesaplanıyor.
- **Sonuç nasıl değişti:**

| | Eski (kayıt düzeyi, bütün deniz) | Yeni (hücre düzeyi, kıyı) |
|---|---|---|
| Kış SST 5. yüzdeliği | 15,55 °C | 14,67 °C (%95 aralık 14,33–15,10) |
| Eşik | 15,5 °C | **14,5 °C** |
| Mann–Whitney p | 1,4 × 10⁻²⁸ | 1,5 × 10⁻⁵ |
| Kayıtlı / arka plan medyanı | 17,03 / 16,73 °C | 16,49 / 16,18 °C |
| AUC lojistik | 0,517 | **0,711** |
| AUC rastgele orman | 0,656 | **0,649** |
| Eşiğin üstündeki deniz alanı, 1985–94 → 2016–25 | %63,7 → %86,9 | %87,0 → %92,6 |

Kayıtlı hücreler arka plandan hâlâ biraz daha sıcak; fark gerçek ama küçük. Eşik düşünce "eşiğin üstündeki alan büyüdü" sonucu da zayıfladı: alanın büyük kısmı 1985–94'te de zaten eşiğin üstündeydi. Model sonucu kıyı tanımına duyarlı: uzaklık hesabındaki bir hata düzeltilince (hata varken 386 kıyı hücresi çıkıyordu, düzeltilince 376) lojistik AUC 0,660'tan 0,711'e çıktı. Bu yüzden AUC "0,64–0,71, zayıf–orta" diye okunmalı.

Not: Tablodaki "Eski" AUC (0,517 / 0,656) K3'ten önceki yöntemin o günkü kayıtlarla verdiği sonuçtur. `data/sonuclar.json`'daki `eski_auc_lojistik` / `eski_auc_rastgele_orman` (0,520 / 0,655) ise aynı eski yöntemin (bütün deniz hücreleri) **bugünkü** temiz kayıtlarla yeniden hesabıdır; küçük fark kayıtların değişmesinden gelir.

## e. 2026 kayıtları

- **Ne yapıyorduk:** Sıcaklık verisi 1985–2025 arasıydı.
- **Sorun neydi:** 2026'nın 123 kaydı termal analizden sessizce düşüyordu; hiçbir yerde yazmıyordu.
- **Şimdi ne yapıyoruz:** `02_sicaklik.py` 2026'yı da indiriyor. NOAA sunucusunda 2026-11-13 itibarıyla son yayımlanmış ay 2026-10; Şubat, Mart ve Ağustos 2026 indirildi. Program, sıcaklıkla eşleşmeyen ve hiçbir hücreye bağlanamayan kayıt sayısını ekrana ve `sonuclar.json`'a yazıyor (`sicakliksiz_kayit`, `hucreye_baglanamayan_kayit`).
- **Sonuç nasıl değişti:** Sıcaklıksız kayıt 123 → 0. Hücreye bağlanamayan 1 kayıt (İzmir Körfezi içi, 2015; zaten işaretli). Kayıtlı kıyı hücresi 189 → 193; eşik değişmedi. Kış ısınması 0,31 → 0,32, yaz 0,44 → 0,43 °C/10 yıl. 1985–2025 sıcaklık satırları birebir aynı kaldı.

## f. Testler

- **Ne yapıyorduk:** Analiz programının hiç testi yoktu.
- **Sorun neydi:** Bir değişikliğin sonucu bozup bozmadığını anlamanın yolu yoktu.
- **Şimdi ne yapıyoruz:** `tests/test_analiz.py`'de 7 test var: elle kurulmuş hücrelerde cephe ve hız, işaret süzme, kıyı filtresi, sıcaklıksız kaydın sayılması, hücre düzeyi niş, aynı girdiyle iki çalıştırmanın aynı sonucu vermesi. Senaryolar: `tests/test-cases.md` A-01–A-04.
- **Sonuç nasıl değişti:** 65 test geçiyor (eski 58 + yeni 7). Kıyı testi bir hata buldu: uzaklık hesabı her noktayı kendi enlemiyle ölçekliyordu. Düzeltildi; kıyı hücresi 386 → 376.

---

## g. Isınma eğiliminin güven aralığı (H4, #12)

- **Ne yapıyorduk:** Bölge ortalamasının yıla göre eğimi tek sayı olarak veriliyordu (kış +0,32, Ağustos +0,43 °C/10 yıl).
- **Sorun neydi:** Belirsizliği yazmıyordu. Sıcak bir yılı sıcak bir yıl izliyorsa düz regresyonun aralığı olduğundan dar çıkar.
- **Şimdi ne yapıyoruz:** Önce bağımlılık ölçüldü: eğilimden sapmaların bir yıl gecikmeli özilişkisi kışta 0,06, Ağustos'ta 0,00; 1–8 yıllık gecikmelerde Ljung–Box testi anlamlı değil (bütün p > 0,3). Belirgin bir bağımlılık görülmedi. 42 yıllık seri zayıf bir bağımlılığı kaçırabileceği için ana aralık yine de **Newey–West** ile veriliyor: eğim aynı kalır, yalnız standart hata ardışık bağımlılığa ve eşit olmayan yayılıma dayanıklı hesaplanır. Gecikme veriye bakmayan yaygın kuralla 3 yıl; n/(n−2) düzeltmesi ve t dağılımı. Blok bootstrap seçilmedi: 42 yılda uzun bloklarda aralık yapay olarak daralıyor (kış, 10 yıllık blok: 0,26–0,39) ve sonuç blok uzunluğu seçimine bağlı kalıyor. Newey–West'te rastgelelik de yok.
- **Sonuç nasıl değişti:**

| °C/10 yıl (1985–2026) | Eğim | %95 aralık (Newey–West) | %95 aralık (düz regresyon) |
|---|---|---|---|
| Kış minimumu (Şubat–Mart) | 0,32 | **0,22 – 0,42** | 0,22 – 0,42 |
| Ağustos | 0,43 | **0,33 – 0,53** | 0,33 – 0,53 |

  İki yöntem aynı sonucu veriyor (fark 0,005 °C/10 yıldan küçük). Gecikme 0–8 yıl arasında değiştirilince kışın alt sınırı 0,22–0,24, üst sınırı 0,40–0,43 arasında kalıyor. Eğimler değişmedi; `sonuclar.json`'daki diğer değerler de aynı.

**Bölge ortalaması.** Her deniz hücresi eşit sayılıyor; oysa 0,25°'lik hücrenin alanı kuzeye gidildikçe küçülüyor. Hücreler alanlarıyla (cos enlem) ağırlıklandırılınca kış eğimi 0,321 yerine 0,320, Ağustos eğimi 0,430 yerine 0,431 °C/10 yıl çıkıyor; ortalama sıcaklık yalnız 0,02–0,04 °C yükseliyor. Fark önemsiz olduğu için tanım değiştirilmedi.

**Aralık neyi kapsamıyor:** yalnız yıldan yıla oynamadan gelen belirsizliktir. Uydu sıcaklık ürününün ölçüm hatası ve başlangıç yılının seçimi (1985: verinin ilk yılı) içinde değil. Başlangıç yılı kaydırılınca eğim değişiyor (#40): kış 1990'dan 0,34, 1995'ten 0,35, 2000'den 0,41; Ağustos 0,49, 0,46, 0,40 °C/10 yıl (bitiş 2026). Hepsi 1985–2026 eğiminin %95 aralığı içinde; "ısınma var" sonucu değişmiyor, hızın kesin değeri başlangıca bağlı. Şekil 5'teki bant eğilim çizgisinin bandıdır; tek tek yılların içinde kalacağı aralık değildir.

---

## h. ORMEF'in iki sürümü (#82)

ORMEF derlemesi iki yerde var: GBIF'te eski sürüm (1.754 satır), OBIS'te yeni sürüm (1.957 satır). #82'ye kadar hat ikisini birlikte kullanıyordu; aynı yıl ve ~500 m içindeki kopyalar zaten eleniyordu, ama yılı farklı yazılmış aynı gözlem iki ayrı kayıt olarak kalıyordu.

**Yılı farklı satırlar.** Kural (`scripts/ormef_surum.py`): koordinat ~100 m'ye yuvarlanır, aynı yerde önce tarihi aynı satırlar eşlenir, kalanlar arasında yılı 1–2 farklı olanlar. Sonuç: 1.229 satır iki sürümde aynı tarihle var; **133 çiftte yıl farklı** (yeni sürümde 1 yıl önce 70, 1 yıl sonra 44, 2 yıl önce 6, 2 yıl sonra 13). Liste: `data/ormef_yil_farki.csv`. Eski nottaki "178 satır" bu kuralla tekrar üretilemedi (hangi kuralla sayıldığı kayıtlı değil); daha gevşek bir sayım (aynı yerde tarih eşi olmayan eski satır) 201 veriyor. "±1–2 yıl" doğru.

**Yürütücü kararı (2026-12-26): tek sürüm.** ORMEF artık yalnız OBIS'teki sürümden alınıyor; hat baştan çalıştırıldı ve `data/` ile `sekiller/` güncellendi. Eski hâl duyarlılık için kalıyor: `python scripts/03_temizle.py --ormef-iki-surum`, sonra hattın geri kalanı ayrı bir kopyada.

**Eski → yeni (hat baştan, aynı kodla):**

| | İki sürüm (#82 öncesi) | Tek sürüm (OBIS, şimdiki) |
|---|---|---|
| Temiz kayıt / analize giren | 2.530 / 2.516 | 2.077 / 2.065 |
| Kayıtlı hücre / yerleşik hücre (≥ 2 yıl) | 230 / 155 | 222 / 139 |
| Öncü hız, km/yıl (hücre %95; veri seti %95) | 44,6 (33,0–50,3; 24,1–49,3) | 44,8 (34,9–50,1; 26,3–49,0) |
| Yerleşik hız, km/yıl (hücre %95; veri seti %95) | 45,2 (35,8–56,3; 0,0–56,6) | 44,9 (30,4–56,2; 0,5–56,5) |
| Kış eşiği, °C (blok %95) | 17,08 (16,66–17,81) | 17,21 (16,80–17,94) |
| En iyi ölçüt | kış minimumu | kış minimumu |
| 1. İlk iki ölçüt arası ΔAIC (kış min. − 16 °C üstü ay) | 46,2 | 17,3 |
| 2. Blok bootstrap'te birinci çıkma: kış min. / 16 °C | %81 / %15 | %63 / %34 |
| 2. Marmara'sız tanımda ilk iki arası ΔAIC | 29,3 | 4,7 |
| 3. Uzaklık + yıl modelinde en iyi | ayırt edilemedi (ΔAIC 0,2) | 16 °C üstü ay (ΔAIC 23,1) |
| 3. Yalnız gün/ay kayıtlarıyla kış min. sırası | 2. | 3. |
| 4. Yıl yıl eşik, 2020 | 15,93 (bantla örtüşüyor) | 16,21 (bandın üstünde) |
| 4. Yıl yıl eşik, 2025 | 15,77 (14,86–16,69) | 15,92 (14,87–16,90) |
| 5. Yerleşik kırılma yılı (Davies p) | 2021,5 (0,30) | 2017,9 (0,43) |
| 5. Ege yerleşik hızı, km/yıl | 47,7 | 51,9 |
| 5. Cephenin başladığı yıl (≥ 5 hücre) | 2009 | 2012 |
| 5. Çıkarılan "hata" kaydı | 2 | 0 |
| Kış − yıllık ortalama ΔAIC (H1 2. kısım) | 284,7 | 331,6 |
| Kayıtlı hücrelerin kış 5. yüzdeliği / eşik | 14,67 / 14,5 °C | 14,70 / 14,5 °C |

**Okuma.** Hızlar ve eşik için geçiş sonuçları neredeyse değiştirmiyor; hepsi eski güven aralıklarının içinde. Ölçüt karşılaştırması ise zayıfladı: kış minimumu ana karşılaştırmada hâlâ en iyi, ama 16 °C üstü ay sayısı yakın bir rakip ve uzaklık + yıl eklenince öne geçiyor. AIC, blok bootstrap'in gösterdiği mekânsal bağımlılığı hesaba katmıyor; bu yüzden ΔAIC tek başına farkı büyük gösteriyor. Ayrıntı: `docs/analiz-olcutler.md`. Yerleşik kırılmanın 2017,9'a kayması anlamlı değil (önce 22, sonra 51 km/yıl; yavaşlama değil). Cephe 2009 yerine 2012'de başlıyor, çünkü 2009'a kadarki 5. hücreyi dolduran tek kayıt düştü: GBIF:6249851499 (2001-01-12, Gazze–Aşkelon açığı, 31,76°K 34,42°D); yalnız eski ORMEF sürümünde var, yeni sürümde eşi yok. Hız penceresi 2013'te başladığı için hızı etkilemiyor.

**Yerleşik hücreler neden 155'ten 139'a indi?** İki ayrı nedenden, yarı yarıya. Yeni sürümde eşi olmayan 360 eski kayıt OBIS tablosuna geri eklenince yerleşik hücre 147 oluyor. Yani 8 hücre aynı gözlemin iki yılda sayılması giderildiği için, 8 hücre de bu 360 kayıt düştüğü için yerleşiklikten çıkıyor.

**OBIS'e geçince ne kaybedildi.** Eski sürümde olup yeni sürümde eşi bulunmayan 392 satır var; 360'ı eski temiz tablodaydı. Çoğu günü belli (342) ve 2019–2021 tarihli (336); yalnız 9'u 38°K'nin kuzeyinde. 20 km içinde aynı tarihli yeni sürüm satırı olan yalnız 32'si, yani çoğu yer değiştirmiş değil, yeni sürümde hiç yok. Neden çıkarıldıkları bilinmiyor; K1'de incelenen biri (Strymonikos 2018) yayımcının düzelttiği bir hataydı. Elle incelemede GBIF kimliğiyle işaretli 6 ORMEF kaydının 2'si "hata" idi (yeni sürümde ya yok ya doğru yılla var, kendiliğinden düşüyor); Meriç ağzındaki 4 "konum kaba" kaydının OBIS eşleri zaten işaretli (aynı koordinat, her yıla bir kayıt). `ayri_gozlem.csv`'de eski ORMEF kimliği yok. #9'un elle kontrol örneklemi değişmedi: 75 temiz kaydın 39'u yeni tabloda, kalanlarda hatalı oranı 1/36 (%2,8; `docs/kalite-raporu.md`).

**Gerekçe (önerildiği gibi):** (1) Aynı gözlemi iki yılda saymak "yerleşik" ölçüsünü yapay olarak şişiriyordu (8 hücre; öteki 8 hücre düşen kayıtlardan). (2) Yeni sürüm yayımcının güncel ve düzelttiği hâli. (3) Eski sürüm artık GBIF'te yok; `01_indir.py` yeniden çalışırsa gelmez, yani iki sürümlü hat baştan üretilemezdi. (4) Hızlar ve eşik değişmiyor. Bedeli: 360 eski kayıt (%14) ve 8 hücre kaybı ve ölçüt karşılaştırmasındaki farkın daralması.

## H1 için ne anlama geliyor

H1, cephenin 15–15,5 °C kış izotermini izlediğini söylüyordu. Yeni ölçümle:

- Kayıtlı kıyı hücrelerinin kış sıcaklığının alt sınırı (5. yüzdelik) **14,7 °C**. Belirsizlik aralığı 14,3–15,2 °C; yani 15 °C dışlanamıyor ama 15,5 °C dışarıda.
- Yerleşik cephenin bugünkü 5 hücresi kışın **14,3 °C** (12,5–14,6 °C) görüyor. Bu, K1'in bulduğu 13,9–14,8 °C ile uyumlu.
- En dürüst okuma şu: tür, literatürde varsayılan 15–15,5 °C kış değerinin yaklaşık 1 °C altına kadar kaydedilmiş. Ya bu varsayım gerçek bir sınır değil, ya da uydu ölçüsü kıyıdaki koşulu tutturamıyor (yerel sığ su, akıntılar; hücre değeri hücre ortalaması değil, merkezdeki tek 5 km'lik piksel). Bu veriyle ikisi ayırt edilemiyor. *(#43: uydu ürününün kendi içinde kayıt yerindeki 5 km'lik piksel, kaydın bağlandığı hücrenin değerinden farksız: 2017, 2020, 2025 kışlarında ortanca fark 0,01 °C, %90'ı ±0,2 °C içinde. Yani belirsizlik uydu ile yerinde ölçüm arasında; Kemer'de yerinde ölçüm 14,9–16,0 °C, uydu 16,6 °C.)* Sıcaklıkla ilişki var ama zayıf; "cephe izotermi izliyor" denmemeli.
- **Faz 4 testi (#15, sonradan):** ölçüt karşılaştırmasında kış minimumu yıllık ortalamadan açıkça iyi çıktı (H1'in ikinci kısmı desteklendi). Kış minimumu ana karşılaştırmada en iyi ölçüt, ama 16 °C üstü ay sayısı yakın rakip ve Levant'a uzaklık + yıl eklenince öne geçiyor (#82'den sonra). Ulaşma olasılığının 0,5'i geçtiği kış minimumu 17,21 °C (16,80–17,94). Bu sayı **dayanma sınırı değil**; bu nottaki 14,5 °C'lik eşikle (kayıtlı hücrelerin 5. yüzdeliği) aynı şeyi ölçmez. Yıl yıl bakınca 2025'te 15,9 °C (14,9–16,9). Ayrıntı: `docs/analiz-olcutler.md`.

## Sınırlılıklar

- **ORMEF tek sürümden; 360 eski kayıt düştü.** Yürütücü kararıyla (2026-12-26, #82) ORMEF yalnız OBIS'teki güncel sürümden alınıyor. Eski GBIF sürümündeki 360 temiz kayıt (çoğu 2019–2021, günü belli) yeni sürümde yok ve analizden çıktı; yayımcının bunları neden çıkardığı **bilinmiyor**. Hata olarak çıkarıldılarsa kayıp değil düzeltme; gerçek gözlemlerse 8 hücre ve yerleşik ölçüsünde 8 hücre eksik kalıyor (bölüm h).
- **Gözlem çabası 2021–2022'de düştü.** Yeni hücrelerin çoğunu ekleyen ORMEF'in kapsamı bu yıllarda bitiyor; yıllık kayıt 2021'de 217, 2022'de 79. Öncü ölçüsünün 2021'den sonra düz olması bununla açıklanabilir; gerçek bir duruş olup olmadığı bu veriyle söylenemez. Parçalı regresyon ve testin gücü için bkz. `docs/analiz-yayilim.md` (#14).
- **Kıyı tanımı.** #89 ile derinlik eklendi: ≤ 25 km **ve** toplama alanında en az bir 0–50 m ETOPO noktası (351 hücre). Eşik ve aralık değişmedi. AUC tek bir bölümlemede çok oynuyor (#89'daki veride tek bölümleme 0,575, sabit bölümler 0,726); ana değer artık rastgele blok bölümlemelerinin ortancası (`auc_*_rastgele_bolum`). Ayrıntı: `docs/analiz-kiyi-tanimi.md`.
- **Konum kaba kayıtlar.** Meriç ağzı açığındaki 4 kayıt (0,1° hassasiyet) analizde kalıyor. Bu nokta yerleşik ölçüsünün 5 hücresinden biri; ölçüm 5 hücrenin ortalaması olduğu için onu tek başına belirlemiyor, yine de raporda belirtilmeli.
- **Batı.** Batı hızı ölçülmüyor; batıda sıcaklık ilişkisi bu projede sınanmıyor (Karar 2).
- **"En kuzeydeki 5 hücre" ve "10 hücre" sayıları** bir tercih. Gerekçesi yukarıda; başka seçimlerin etkisi hız tablosunda görülüyor.

## Yürütücü özeti

Tür kuzeye ilerlemeye devam ediyor; "cephe durdu" görüntüsü ölçüm yönteminden geliyordu. Tutunabildiği en soğuk kış suyu yaklaşık 14,5 °C.

*Kaynak: Yürütücünün 2026-11-16'da ana oturumda verdiği yanıtlardan ("devam ediyor", "14.5 derece").*
