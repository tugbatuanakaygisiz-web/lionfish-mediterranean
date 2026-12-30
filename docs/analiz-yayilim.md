# Yayılım hızının belirsizliği ve cephenin kırılma yılı (#13, #14)

*Program: `scripts/yayilim.py` · Testler: `tests/test_yayilim.py`*
*Cephe ve hız `scripts/04_analiz.py`'deki fonksiyonlarla (`spread_front`, `speed_window`, `front_speed`) hesaplanır; burada kopyalanmaz, çağrılır.*

Bu belgenin **1. bölümü sonuçlara bakmadan yazıldı** ve ilk commit olarak ayrı atıldı. Sonuçlar 2. bölümde.
(Not: `data/yayilim_cephesi.csv`'deki yıllık cephe tablosu ve 44,6 / 45,2 km/yıl hızları önceden biliniyordu; bootstrap ve kırılma sonuçları bilinmiyordu.)

---

## 1. Yöntem (sonuçlardan önce)

### 1.1 Neyin belirsizliği ölçülüyor

Hız = cephe enleminin yıla göre doğrusal eğimi × 111 km. Cephe iki ölçümle izlenir (Faz 4):
**öncü** (kayıtlı hücrelerin en kuzeydeki 5'inin ortalama enlemi) ve **yerleşik** (en az iki ayrı yılda kaydı olan hücrelerin en kuzeydeki 5'i).
Batı hızı ölçülmez (Karar 2).

Düz regresyonun verdiği aralık burada kullanılamaz: cephe birikimlidir (bir yılın değeri öncekinin üstüne kurulur), yıllar birbirinden bağımsız değildir.
Bu yüzden belirsizlik "gözlenen hücreler ya da veri setleri başka olsaydı hız ne olurdu" sorusuyla, **yeniden örnekleme (bootstrap)** ile ölçülür.
İki yol, ikisi de 1.000 tekrar, tohum 0:

**(a) Hücre düzeyinde.** Kayıtlı hücreler (her hücre bütün kayıt yıllarıyla birlikte) yerine koyarak yeniden çekilir; çekilen hücre sayısı gerçekteki kadardır.
Her tekrarda cephe, hız aralığı ve hız baştan hesaplanır.

**(b) Veri seti düzeyinde.** Veri setleri (GBIF/OBIS veri seti kimliği; literatürde her yayın bir birim) yerine koyarak yeniden çekilir; çekilen setin bütün kayıtları tekrara girer.
Bu, kayıtların büyük kısmının tek bir derlemeden (ORMEF) gelmesinin sonuca etkisini gösterir.

### 1.2 Verilmesi gereken kararlar

**K-1. Aynı hücre iki kez çekilirse.** *Seçim: kopyalar ayrı hücre sayılır.* İki kez çekilen hücre "en kuzeydeki 5" içinde iki yer tutabilir, 10 hücre eşiğinde de iki kez sayılır.
Gerekçe: bootstrap'in standart biçimi budur; ölçüm (ilk 5'in ortalaması) tekrara olduğu gibi uygulanır. Kopyaları tek sayıp yalnız farklı hücrelerle hesaplamak, örneği ortalama %63'üne küçültür ve cepheyi sistematik olarak güneye çeker.
*Duyarlılık:* kopyalar tek sayılır (yalnız farklı hücreler).

**K-2. Yıl penceresi.** *Seçim: her tekrarda kural yeniden uygulanır* (başlangıç = hücre sayısının ilk kez 10'a ulaştığı yıl). Gerekçe: kural tahmin yönteminin parçasıdır; sabit tutulursa pencerenin belirsizliği aralığa girmez.
Bitiş her tekrarda aynıdır (son tam yıl = 2025): bu, verinin indirildiği yıla bağlıdır, örnekleme bağlı değildir.
*Duyarlılık:* pencere gözlenen değerde sabit (öncü 2013–2025, yerleşik 2015–2025).

**K-3. ORMEF'in iki sürümü.** ORMEF hem GBIF'te (`8ce8e762…`) hem OBIS'te (`e054ac7c…`) ayrı kimlikle duruyor; ikisi aynı derlemenin iki sürümü (#82).
*Seçim: ikisi tek birim sayılır* (birlikte çekilir ya da birlikte dışarıda kalır). Ayrı sayılsalar ORMEF'in tamamen dışarıda kaldığı tekrarlar yapay olarak azalır ve aralık olduğundan dar çıkar.
*Duyarlılık:* iki kimlik ayrı birim.

**K-4. Veri seti çekiminde yetersiz kalan tekrarlar.** Bazı tekrarlarda hücre sayısı hiç 10'a ulaşmayabilir ya da pencerede 3'ten az yıl kalabilir; o tekrarda hız hesaplanamaz.
*Seçim: bu tekrarlar düşer, sayısı ve oranı yazılır*; aralık kalanlardan hesaplanır. Düşen oran %5'i geçerse aralık "hız hesaplanabildiği sürece" geçerli diye açıkça belirtilir.
Bir veri setinin iki kez çekilmesi cepheyi değiştirmez (cephe yalnız hangi hücrenin hangi yıl dolu olduğuna bakar); bu yüzden bu yol fiilen "veri setlerinin rastgele bir alt kümesi" demektir. Bu bir hata değil, ölçümün doğası; yazılır.
*Duyarlılık:* tekrarlar ORMEF'in içeride ve dışarıda olduğu iki gruba ayrılıp ayrı aralık verilir; ayrıca her büyük veri seti tek tek çıkarılınca hız (biri-dışarıda tablosu).

**K-5. Aralık türü ve yanlılık.** Ana aralık yüzdelik aralıktır (tekrarların 2,5. ve 97,5. yüzdeliği).
"En kuzeydeki 5" bir uç değer ölçüsüdür; uç değerlerde bootstrap yanlı olabilir (yeniden örnek, en kuzey hücreyi ~%37 olasılıkla kaçırır).
Bu yüzden tekrarların **ortancası nokta tahminiyle karşılaştırılır**. Fark, aralığın yarı genişliğinin %10'unu geçerse "bootstrap yanlı" diye açıkça yazılır ve aralık yorumunda dikkate alınır.

### 1.3 Parçalı regresyon (#14)

Soru: öncü kenarın 2021 sonrası düzlüğü gerçek bir duruş mu, gözlem çabasının düşmesi mi?

**Model.** Hız penceresi içinde (öncü 2013–2025, yerleşik 2015–2025) tek kırılmalı, sürekli parçalı doğru:
`enlem = a + b·yıl + d·(yıl − τ)₊`. Kırılma τ, kalan kareler toplamını en küçük yapan değerdir; her iki yanda en az 3 yıl kalacak biçimde 0,01 yıl adımlı ızgarada aranır.
Kırılmadan önceki ve sonraki hız (b ve b + d) km/yıl olarak verilir.

**Kırılma yılının %95 aralığı.** Profil yöntemiyle: kalan kareler toplamı `RSS(τ) ≤ RSS_min · (1 + F₀,₉₅(1, n−4) / (n−4))` olan τ'lar.
Bu yöntem artıkların bağımsız olduğunu varsayar; o yüzden aralık iyimser olabilir (aşağıya bakın).

**Davies testi (kırılma yok mu?).** Davies (1987) üst sınırı: ızgaradaki 10 aday τ için (uç değerler hariç, eşit aralıklı) `(yıl − τ)₊` teriminin t istatistiği hesaplanır;
M = en büyük |t|, V = ardışık t'lerin farklarının mutlak toplamı; iki yönlü
`p = 2·[Φ(−M) + V·exp(−M²/2)/√(8π)]` (1'de kesilir). R'deki `segmented::davies.test` ile aynı fikir; kaynak koduna erişilemediği için formül yayından yazıldı ve
aşağıdaki benzetimle (bağımsız hatalı yapay veri) doğrulanır.

> **Sonuçlara bakmadan yapılan düzeltme (testten):** Bu normal yaklaşımlı biçim, 13 yıllık kırılmasız ve bağımsız hatalı yapay seride
> %5 yerine %9–12 oranında "kırılma var" dedi (2.000 benzetim). Nedeni: kısa seride istatistikler t dağılır, kuyrukları normalden kalındır.
> Bu yüzden t'li biçim (Davies 2002, doğrusal model) kullanılır: `p = 2·[P(T_ν > M) + V·(1 + M²/ν)^(−(ν−1)/2)/√(8π)]`, ν = n − 3.
> Aynı benzetimde yanlış alarm %2,4 (üst sınır olduğu için %5'in altında; yani temkinli). Gerçek veriye bu düzeltmeden sonra bakıldı.
>
> **Sonradan düzeltme (#41 E5, sonuçlar görüldükten sonra, Yürütücü kararıyla):** Yukarıdaki t'li formül makaledekiyle aynı değildi. Yazarın ön baskısıyla (https://www.robertnz.net/pdf/nuisance3.pdf, s. 4) karşılaştırınca sabit ve V farklı çıktı. Makaledeki biçim (iki yönlü: denklem (12)'nin p = 1 hâli, F = t²; makalede s. 4'te tek yönlü t biçimi de var):
> `p = 2·P(T_q > M) + (1 + M²/q)^(−(q−1)/2) · Γ((q+1)/2)/(√π·Γ(q/2)) · V`, q = n − 3, V = Σ |arctan(|tᵢ|/√q) − arctan(|tᵢ₋₁|/√q)|.
> q büyüdükçe yukarıdaki normal biçime iner. Aynı benzetimde yanlış alarm %5,0 (1.000 benzetim). Gerçek veride (#82 öncesi veri) öncü p 0,116 → 0,090, yerleşik 0,384 → 0,304; ikisi de %5'in üstünde, sonuç cümlesi değişmedi.
>
> **Ön baskının okunması (Yürütücünün indirdiği PDF, 8 sayfa):**
> - Koddaki biçim denklem (12)'nin p = 1 hâliyle birebir aynı (F = t², u = M²/(q + M²), V = arctan(|t|/√q)'nin toplam değişimi). İki yönlü hâl ayrıca türetilmedi; (12) zaten işarete bakmıyor.
> - (12)'nin ilk teriminde serbestlik derecesi "n − p" yazıyor; s. 2'deki tanıma göre q olmalı (dizgi hatası olabilir). Kod q kullanıyor.
> - Makalenin Tablo 1'inde (s. 5) n = 10'da %5'lik yaklaşık test %4,4 yanlış alarm veriyor; yazar küçük n'de "biraz temkinli" diyor. Bizim yapay serideki %5,0 (n = 13) bununla uyumlu.
> - Sınırlılık: dergide basılan hâliyle (Biometrika 89(2), 484–489) harfi harfine karşılaştırılamadı.

**Bağımlılık sorunu.** Davies testi, düz doğru etrafındaki sapmaların bağımsız olduğunu varsayar. Cephe birikimli bir seridir (rastgele yürüyüşe benzer):
bir sıçrama sonraki bütün yılları kaydırır, sapmalar ardışık olarak bağlıdır. Böyle bir seride kırılma olmasa da test sık sık "kırılma var" der.
Bunu üç yolla ölçeriz:
1. **Artık bağımlılığı:** düz doğru artıklarının 1 yıllık özilişkisi ve Durbin–Watson değeri.
2. **Bağımlılığı koruyan ikinci p (permütasyon):** "hız sabit" yokluk varsayımında yıllık artışlar (cephenin bir yıldan ötekine ilerlemesi) değiştirilebilirdir.
   Artışlar 10.000 kez karıştırılıp (tohum 0) yeniden birikimli seri kurulur ve aynı istatistik (en büyük |t|) hesaplanır; p = gözlenenden büyük ya da eşit olanların oranı.
   Bu, birikimli yapıyı ve artışların gerçek dağılımını (çoğu yıl sıfıra yakın, birkaç büyük sıçrama) korur.
3. **Yapay veri kontrolü:** kırılması olmayan birikimli seride Davies'in yanlış alarm oranı ölçülür.

**Gözlem çabasıyla birlikte okuma.** Yıllık kayıt sayısı, yeni hücre sayısı, ORMEF'in payı ve kuzey şeritte (cephenin 1° güneyinden kuzeyi) yıl içinde kayıt
düşen hücre sayısı yan yana verilir. Kural:
- Kırılma sonrası yıllarda kuzey şeritte kayıt **sürüyorsa** ama yeni kuzey hücre çıkmıyorsa → duruşa işaret eder.
- Kuzey şeritte kayıt da **azalmışsa** → duruş ile çabanın düşmesi bu veriyle **ayırt edilemedi** denir.

### 1.4 Testler (`tests/test_yayilim.py`)

- Bilinen hızla kurulmuş yapay cephede bootstrap ortancası ve nokta tahmini o hızı bulur.
- Bilinen kırılma yılıyla kurulmuş seride kırılma o yıla yakın bulunur ve Davies p küçüktür.
- Bağımsız hatalı seride profil aralığı gerçek kırılmayı en az %85 oranında kapsar (100 benzetim).
- Kırılmasız, bağımsız hatalı seride Davies'in yanlış alarm oranı %5 çevresindedir (formülün doğrulaması).
- Kırılmasız birikimli seride permütasyon p'sinin yanlış alarm oranı %5 civarında kalır.
- Aynı tohumla iki çalıştırma aynı sonucu verir.
- *(Sonradan eklendi)* Hızlı (vektörleştirilmiş) t hesabı tek tek hesapla aynı sayıyı verir; permütasyon testinin gücü düzgün duruşta yüksek, kırılmasız seride yanlış alarm %10'un altında.

### 1.5 Çaba eşitleme duyarlılığı (#43, Yürütücü kararı 1a; sonradan eklendi)

**Neden:** Yıllık kayıt sayısı 2013'te 12, 2020'de 406. Cephe "o yıla kadar kayıt düşen hücrelerden" kurulduğu için, aynı yayılımda bile daha çok kayıt daha çok (ve daha uzak) hücre doldurur. Hücre ve veri seti bootstrap'leri bunu ölçmez. Soru: gözlem miktarı yıllar arasında eşit olsaydı hız ne olurdu?

**Dürüstlük notu:** Bu kural keşiften **sonra** yazıldı. #43 kontrolünde kaba bir deneme yapıldı (her yıldan en çok 20 kayıt → öncü ~28 km/yıl) ve Yürütücü bunun ön kayıtla hatta eklenmesine karar verdi. Aşağıdaki kural o denemeye bakarak değiştirilmedi; K değerleri denemedekiyle aynı.

**Kural:**
1. Girdi ana analizle aynı: `filter_records` sonrası, hücreye bağlanmış kayıtlar.
2. Her tekrarda her yıldan **en çok K kayıt** yerine koymadan rastgele seçilir; K'den az kaydı olan yıl olduğu gibi kalır. 2026 (eksik yıl) da aynı kuralla seçilir ama hız penceresine girmez.
3. Seçilen kayıtlarla cephe yeniden kurulur; hız penceresi kuralı (hücre sayısının ilk kez 10'a ulaştığı yıl → son tam yıl) **her tekrarda yeniden uygulanır** (K-2 ile aynı). Son tam yıl tam veriden alınır (2025).
4. K = **20, 40, 80, 150**; her K için **200 tekrar**, tohum 0 (her K kendi üreticisiyle, `SEED + K`).
5. Rapor: her K ve iki ölçüm (öncü, yerleşik) için tekrarların ortancası ve %2,5–97,5 yüzdeliği; hız hesaplanamayan tekrar sayısı.
6. **Okuma kuralı (önceden):** ana hız değişmez. K = 20 satırı "gözlem miktarı ilk yıllarınkine yakın tutulunca" sonucu olarak ana hızın yanına yazılır. Bir K'de aralığın alt ucu 0'ın üstündeyse "o çaba düzeyinde de kuzeye ilerleme var" denir. Ortanca K büyüdükçe ana hıza yaklaşıyorsa "hızın bir kısmı gözlem miktarına bağlı" denir; ne kadarının "gerçek" olduğu söylenmez (eşitleme, gerçek bir yayılımı da yavaşlatır).
7. Sınırlılık: eşitleme rastgele seçim yapar; gözlemcilerin nereye baktığını (mekânsal çaba) eşitlemez.

**Testler:** K yıllık sayıdan büyükse veri aynı kalır ve hız ana hızla aynı çıkar; K küçüldükçe her yıl en çok K kayıt kalır; aynı tohum aynı sonucu verir.

---

## 2. Sonuçlar

*Bütün sayılar `python scripts/yayilim.py` çıktısından (`data/yayilim_belirsizlik.json`); 1.000 tekrar, tohum 0. Program iki kez çalıştırıldı, sayılar aynı çıktı. 2026-12-26'da ORMEF tek sürüme (OBIS) geçince (#82) hat baştan çalıştırıldı; aşağıdaki sayılar o koşudan.*

### Kısa sonuç

- **Hücre düzeyinde %95 aralık (ana sonuç):** öncü **44,8 km/yıl (34,9–50,1)**, yerleşik **44,9 km/yıl (30,4–56,2)**. Hiçbir tekrar düşmedi.
- **Veri seti düzeyinde %95 aralık:** öncü **26,3–49,0**, yerleşik **0,5–56,5** km/yıl. Yerleşikte 1.000 tekrarın 22'si (%2,2) düştü.
  Bu aralık çok geniş, çünkü kayıtların %78'i iki kaynaktan geliyor: ORMEF (1.165 kayıt) ve iNaturalist (446 kayıt). İkisi birlikte çıkarılınca hız öncüde 41,2, yerleşikte 0,5 km/yıl'a düşüyor.
  Yalnız birini çıkarmak öncüyü pek değiştirmiyor (ORMEF'siz 46,7, iNaturalist'siz 43,6 km/yıl), yerleşiği düşürüyor (33,8 ve 34,7 km/yıl).
- **Kırılma:** öncüde en iyi kırılma yılı **2021** (2021,6); yerleşikte 2017,9 ve bu bir yavaşlama değil hızlanma (önce 22, sonra 51 km/yıl). Ama yıllar birbirine bağlı olduğu hesaba katılınca kırılma **istatistiksel olarak gösterilemiyor** (permütasyon p = 0,69 ve 0,78).
  **Bu "duruş yok" demek değil:** test bu veride gerçek bir duruşu da çoğu zaman yakalayamıyor (gücü yalnız %17; §2.2, sonradan eklendi).
- **2021 sonrası düzlük: duruş mu, gözlem çabasının düşmesi mi? Bu veriyle ayırt edilemedi** (gerekçe §2.3).
- **Çaba eşitleme (#43, ön kayıt §1.5):** her yıldan en çok K kayıt alınınca (200 tekrar) hız ortancası ve %95 aralığı:

  | K (yıl başına en çok kayıt) | Öncü, km/yıl | Yerleşik, km/yıl |
  |---|---|---|
  | 20 | 29,1 (17,6–38,6) | 15,9 (6,7–29,5) |
  | 40 | 35,5 (28,0–41,4) | 21,4 (10,5–35,1) |
  | 80 | 39,2 (35,5–44,0) | 36,1 (26,1–42,1) |
  | 150 | 42,4 (39,0–44,8) | 41,7 (34,5–44,8) |
  | tam veri | 44,8 | 44,9 |

  Önceden yazılan okuma kuralıyla: her K'de aralığın alt ucu 0'ın üstünde, yani gözlem miktarı ilk yıllarınkine yakın tutulunca da **kuzeye ilerleme var**. Ortanca K büyüdükçe ana hıza yaklaşıyor: **hız, gözlem miktarına duyarlı.**

  > **Okuma notu (#24, #43'ün son denetimi; ön kayıt §1.5 değiştirilmedi).** Ön kayıttaki "hızın bir kısmı gözlem miktarına bağlı" okuması fazla kesin çıktı. Az kayıt almak hızı kendiliğinden de düşürüyor: #43'teki yapay denetimde çaba her yıl sabitken ve gerçek sınır her yıl tam 45 km ilerlerken, yılda yalnız 20 kayıtla öncü 29,7, yerleşik 26,0 km/yıl çıktı (bütün kayıtlarla 40,6 ve 36,9; tek yapay seri, tohum 0). Doğru okuma: **kuzeye ilerleme her çaba düzeyinde var; hız gözlem miktarına duyarlı; gözlem artışının hızdaki payı bu hesaptan söylenemez.** 29,1 ve 15,9 km/yıl "düzeltilmiş hız" değildir. Yerleşikteki düşüş yapaydakinden büyük (44,9 → 15,9'a karşı 36,9 → 26,0); çabanın payı orada olabilir, ama büyüklüğü bu denetimle ölçülmüyor.

### 2.1 Bootstrap güven aralıkları (#13)

| km/yıl | Nokta | Hücre düzeyi %95 | Ortanca | Veri seti düzeyi %95 | Ortanca | Düşen (veri seti) |
|---|---|---|---|---|---|---|
| Öncü (2013–2025) | 44,8 | **34,9 – 50,1** | 44,6 | **26,3 – 49,0** | 44,8 | 0 / 1.000 |
| Yerleşik (2015–2025) | 44,9 | **30,4 – 56,2** | 44,5 | **0,5 – 56,5** | 44,9 | 22 / 1.000 |

**Yanlılık (K-5).** Hücre düzeyinde tekrarların ortancası nokta tahmininden yalnız 0,2 (öncü) ve 0,4 km/yıl (yerleşik) aşağıda; yarı genişliğin %10'undan az, yani belirgin bir yanlılık yok.
Veri seti düzeyinde ortanca nokta tahminine eşit, ama ortalama daha düşük (43,5 ve 37,2): dağılımın uzun bir alt kuyruğu var (aşağıda).

**Duyarlılık (öbür seçenekler):**

| km/yıl, %95 | Öncü | Yerleşik | Ne değişti |
|---|---|---|---|
| Ana: kopyalar ayrı, pencere her tekrarda kuralla | 34,9 – 50,1 | 30,4 – 56,2 | — |
| Pencere sabit (K-2) | 36,2 – 53,0 | 30,1 – 56,0 | Aralık biraz kayıyor, genişliği benzer: pencerenin kendi belirsizliği aralığın küçük bir parçası |
| Kopyalar tek sayılır (K-1) | 36,5 – 48,2 (ortanca 44,0) | 28,4 – 48,9 (ortanca 41,3) | Beklendiği gibi yanlı: ortanca 0,8 ve 3,6 km/yıl aşağı kayıyor (yarı genişliğin %10'undan fazla) |
| Veri seti, ORMEF'in iki kimliği ayrı birim (K-3) | 26,0 – 48,2 | 0,5 – 57,2 | #82'den beri ORMEF tek sürümle (OBIS) geldiği için bu duyarlılığın anlamı kalmadı; satır yalnız kayıt için |

**Veri seti düzeyindeki geniş aralığın nedeni.** 24 birim var, ama kayıtların çoğu ikisinde. Her tekrarda bir birimin hiç çekilmeme olasılığı ~%36;
ikisinin birden dışarıda kalması ~%12. Aralığın alt ucu bu tekrarlardan geliyor: o zaman elde 454 kayıt kalıyor ve cephe neredeyse ölçülemiyor (yerleşik hız 0'a yakın).
ORMEF'in çekildiği 670 tekrarda öncü aralığı 40,8–44,9; çekilmediği 330 tekrarda 18,4–52,4 (bu grupta yerleşikte 22 tekrar düştü, %6,7).

Bir ayrıntı: iNaturalist tek bir "veri seti" ama içinde birbirinden bağımsız çok sayıda gözlemci var. Veri seti düzeyindeki yöntem onu tek parça sayıyor; bu yüzden bu aralık **temkinli (geniş) bir üst sınır** gibi okunmalı.

Biri dışarıda tablosu (en az 10 kayıtlı birimler; hız kuralı her seferinde yeniden uygulandı):

| Çıkarılan | Kayıt | Öncü | Yerleşik |
|---|---|---|---|
| — (hepsi) | 2.065 | 44,8 | 44,9 |
| ORMEF (OBIS sürümü) | 1.165 | 46,7 | 33,8 |
| iNaturalist (`50c9509d…`) | 446 | 43,6 | 34,7 |
| `d19b9fd8…` | 256 | 44,7 | 45,9 |
| `6c8d87be…` | 125 | 44,8 | 44,9 |
| `8a863029…` | 15 | 44,8 | 44,9 |
| `aa0eee05…` | 11 | 44,8 | 44,9 |
| ORMEF + iNaturalist birlikte | 1.611 | 41,2 | 0,5 |

**Okuma.** Hız tek bir kaynağa bağlı değil: ORMEF de iNaturalist de tek başına çıkarılsa hız 40–47 km/yıl kalıyor. İki büyük kaynak birbirini doğruluyor.
"Kuzeye yılda yaklaşık 45 km" sonucu hücre düzeyinde **öncüde 33–50, yerleşikte 36–56 km/yıl** belirsizlikle verilebilir (ikisini birlikte kapsayan aralık 33–56 km/yıl).

**Tohum duyarlılığı.** Ana sonuç kurala uygun olarak 1.000 tekrar ve tohum 0'dır. Veri seti düzeyinde aralığın alt ucu tohuma duyarlı: tohum 1–4 ile öncünün alt ucu 19,0–26,0, üst ucu 48,4–49,8 km/yıl; yerleşikte alt uç hep 0,5, üst uç 56,6–58,7, düşen tekrar 22–34. Hücre düzeyindeki aralık bu kadar oynamıyor.
Ana oturum aynı hesabı ayrı bir kodla tekrarladı (#82 öncesi veriyle, tohum 123): hücre düzeyinde 4.000 tekrarla öncü 32,9–50,6, yerleşik 35,4–56,2; veri seti düzeyinde öncü 21,5–49,9, yerleşik 0,0–56,6 (27 düşen). Sayılar tutuyor.

### 2.2 Parçalı regresyon (#14)

| | Öncü (2013–2025) | Yerleşik (2015–2025) |
|---|---|---|
| Kırılma yılı | **2021,6** | **2017,9** |
| Kırılma %95 aralığı (profil) | 2018,6 – 2023,0 | 2017,0 – 2023,0 |
| Kırılmadan önce / sonra (km/yıl) | 57,0 / 0,0 | 22,2 / 51,5 |
| Davies p (t'li, Davies 2002; #41'de düzeltildi) | 0,142 | 0,431 |
| Benzetim p, bağımsız hata | 0,112 | 0,365 |
| **Permütasyon p, bağımlılık korunarak** | **0,69** | **0,78** |
| Artıkların 1 yıllık özilişkisi / Durbin–Watson | 0,56 / 0,74 | 0,41 / 1,07 |

- **Aralık arama sınırına dayandı:** iki ölçümde de üst uç 2023,0, yani kırılmanın sağında 3 yıl kalan son nokta. Gerçek aralık bundan geniş olabilir; yerleşikte aralık arama alanının tamamı (2017–2023).
- **Artıklar güçlü biçimde bağımlı** (özilişki 0,56; Durbin–Watson 2'den çok küçük). Bu, birikimli seriden beklenen şey. Davies testi ve profil aralığı bağımsızlık varsaydığı için iyimser.
- Bağımsız hata varsayımıyla bile öncüde kırılma anlamlı değil (p = 0,11–0,14). Bağımlılığı koruyan permütasyonla p = 0,69: **kırılmasız ama birikimli bir seride bu kadar "kırılma görüntüsü" sık çıkıyor.**
  Öncü serinin biçimi (2018–2020'de iki büyük sıçrama, sonra düzlük) sabit hızlı ama sıçramalı bir yayılımla da uyumlu.
- **Testin gücü (sonradan eklendi; yöntem bölümünde yoktu, ana oturumun doğrulaması sırasında istendi).** Permütasyon testinin gerçek bir duruşu ne sıklıkla yakaladığı benzetimle ölçüldü
  (`permutation_power`; her senaryo 1.000 seri, her seride 999 permütasyon, tohum 0). Öncü serisinin kendi artışları kullanıldı:

  | Senaryo (öncü, 2013–2025) | p < 0,05 oranı |
  |---|---|
  | Gerçek duruş: ilk 8 yılın artışlarından çekilir, son 4 yıl hiç ilerleme yok | **%16,8** |
  | Gerçek duruş, ama ilerleme düzgün (yıllık artış ortalamanın ±%30'u), son 4 yıl 0 | %96,2 |
  | Kırılma yok (bütün artışlardan rastgele çekilir) | %4,4 |

  Test kırılma yokken doğru çalışıyor (%5), düzgün ilerleyen bir seride duruşu neredeyse her zaman yakalıyor. Ama bu verinin ilerleme biçimiyle (2018–2019'da tek başına ~205 km'lik bir sıçrama, öteki yılların çoğu küçük) gerçek bir duruşu yalnız **yaklaşık 6'da 1** yakalıyor.
  **Yani p = 0,69 "duruş yok" kanıtı değildir; bu veriyle test duruşu sıçramalı ilerlemeden ayıramıyor.** Güç yalnız öncü için hesaplandı (soru öncünün düzlüğüyle ilgili).
- Yapay veride (testler) Davies'in t'li biçimi bağımsız hatada %5,0 yanlış alarm verdi (#41 düzeltmesinden önce %2,4); birikimli seride permütasyondan daha sık "kırılma var" dedi. Gerçek veride de aynı örüntü görülüyor.

### 2.3 Gözlem çabasıyla birlikte (kırılma yılı neyi gösteriyor?)

Kuzey şerit = 39,225°K'nin kuzeyi (2025 öncü enlemi 40,225°K'nin 1° güneyi).

| Yıl | Kayıt | ORMEF kaydı | Yeni hücre | Kuzey şeritte kayıt | Kuzey şeritte kayıtlı hücre | Kuzey şeritte yeni hücre |
|---|---|---|---|---|---|---|
| 2018 | 111 | 47 | 18 | 0 | 0 | 0 |
| 2019 | 324 | 204 | 32 | 2 | 2 | 2 |
| 2020 | 406 | 318 | 40 | 5 | 4 | 3 |
| 2021 | 217 | 191 | 19 | 4 | 4 | 3 |
| 2022 | 79 | 25 | 4 | 3 | 3 | 1 |
| 2023 | 57 | 0 | 4 | 2 | 2 | 1 |
| 2024 | 95 | 2 | 5 | 0 | 0 | 0 |
| 2025 | 186 | 1 | 6 | 5 | 3 | 0 |
| 2026 (eksik yıl) | 124 | 0 | 4 | 1 | 1 | 0 |

- Bütün bölgede kayıt 2021'den sonra çöküyor (217 → 79 → 57) ve bu düşüşün neredeyse tamamı ORMEF'in bitmesinden (191 → 25 → 0). Yeni hücre sayısı da 19'dan 4–6'ya iniyor.
  ORMEF yayınlardan derlenen bir veri tabanı; yayınlar gözlemden birkaç yıl sonra çıktığı için son yıllar derlemede eksik kalır.
- Kuzey şeritte ise kayıt aynı ölçüde düşmüyor: 2019–2021'de 11, 2022–2025'te 10 kayıt. Ama yeni kuzey hücre 2019–2021'de 8, 2022–2023'te 2, 2024–2025'te 0.
- Yerleşik ölçüsünün 2025'e kadar yükselmesi de kuzeydeki hücrelerde yeniden gözlem yapıldığını gösteriyor.

**Önceden yazılmış kurala göre (§1.3):** kuzey şeritte kayıt sürmüş, yeni kuzey hücre çıkmamış; bu **duruşa işaret eder**. Ama:
1. Sayılar çok küçük (yılda 0–5 kayıt, 0–4 hücre). Bir ya da iki gözlem tabloyu değiştirir.
2. Kırılma, bağımlılık hesaba katılınca istatistiksel olarak anlamlı değil (p = 0,69).
3. Kuzey şeritteki kayıtlar zaten bilinen hücrelerde; cephenin ötesine (40,2°K'nin kuzeyine) bakan bir gözlem çabası ölçüsü elimizde yok.

**Sonuç: "Öncü kenar 2021'de durdu" denemez.** En dürüst cümle şu: *Öncü kenar 2021'den beri 40,2°K'de; 2022–2023'te bölgedeki kayıt sayısı (çoğu ORMEF'in bitmesi yüzünden) 2021'in üçte birinin altına düştü (217 → 79 ve 57).
Kuzey şeritte gözlem az da olsa sürüyor ve yeni kuzey hücre çıkmıyor, bu bir yavaşlamaya işaret edebilir; ama kırılma bu veriyle istatistiksel olarak gösterilemiyor, gerçek duruş ile gözlem eksikliği ayırt edilemedi.*

### 2.4 Ne söylenebilir, ne söylenemez

**Söylenebilir**
- Kuzeye yayılım 2013–2025'te yılda yaklaşık 45 km; hücre düzeyinde %95 aralık öncüde 35–50, yerleşikte 30–56 km/yıl (birlikte 30–56).
- Hız tek bir veri kaynağına dayanmıyor: ORMEF ya da iNaturalist tek başına çıkarılsa da 40–47 km/yıl.

**Söylenemez**
- "Cephe 2021'de durdu": kırılma gösterilemedi; düzlük gözlem eksikliğiyle de açıklanabiliyor.
- "Cephe durmadı": testin gücü düşük (%17); p = 0,69 duruşun olmadığını göstermez. İki yön de açık.
- "Hızın şu kadarı gözlem artışından geliyor" ya da "düzeltilmiş hız 29 km/yıl": çaba eşitleme hızı kendiliğinden de düşürüyor (§2 Kısa sonuç, okuma notu).
- Veri seti düzeyindeki aralığın dar olduğu: iki büyük kaynak birden çıkınca hız ölçülemiyor (alt uç 24 ve 0 km/yıl).
- Hızın yıldan yıla sabit olduğu: 2018–2020 sıçraması ve sonraki düzlük, "45 km/yıl"ın bir ortalama olduğunu gösteriyor.

### 2.5 Emin olunmayan noktalar

- **Uç değer bootstrap'i.** "En kuzeydeki 5 hücre" uç değer ölçüsü; bootstrap bu tür ölçülerde kuramsal olarak güvenilir değildir. Öncü kenarda yüzdelik bootstrap aralığı bu yüzden **dar çıkabilir**: yeniden örneklemede en kuzeydeki birkaç hücre ya gelir ya gelmez, en kuzeyin ötesinde hiç değer üretilemez; aralık gerçek belirsizliği eksik gösterebilir (#43). Ortancanın nokta tahminine yakın olması (en çok 0,4 km/yıl fark) iyi bir işaret, ama aralığın kapsama oranı yalnız yapay veride sınandı.
- **Hücre eşleme derece cinsinden (#43, Yürütücü kararı 5a: yalnız not).** Kayıtlar en yakın hücre merkezine enlem ve boylam aynı ölçekle bağlanıyor; 36°K'de 1° boylam ~90 km. Gerçek km uzaklığıyla bağlansaydı 2.065 kaydın 285'i başka hücreye giderdi: öncü 44,8 → 44,2, yerleşik 44,9 → 47,2 km/yıl (son enlem 39,98 → 40,17). Fark aralıkların içinde; yöntem değiştirilmedi. Kopya yarıçapı da aynı nedenle doğu–batıda ~450 m, kuzey–güneyde ~555 m.
- **Veri seti birimi.** iNaturalist'i tek birim saymak aralığı şişiriyor; ORMEF'in iki sürümünü tek saymak doğru görünüyor (#82 bunu kesinleştirecek).
- **Kırılma aralığı** bağımsızlık varsayıyor ve arama sınırına dayandı; gerçek belirsizlik daha büyük.
- Sonuçlar önce `main` `66c734d` verisiyle hesaplandı. Kıyı tanımı değişikliğinden (#89/#90, `95616d2`) sonra hat baştan çalıştırıldı (`03` → `05` → `04` → `yayilim`): deniz hücre listesi aynı (1.346), `yayilim_belirsizlik.json`'daki bütün sayılar birebir aynı (yalnız yeni `girdi_izi` eklendi). Cephe kıyı filtresi kullanmadığı için beklenen buydu.

## 3. Hat ve `sonuclar.json`

- **Sıra:** `03_temizle` → `05_degiskenler` → `04_analiz` → `yayilim`. `yayilim.py` yaklaşık 3,5 dakika sürüyor (bootstrap, 10.000 permütasyon, güç benzetimi, tohum denetimi); `04`'ün her çalıştırmasını uzatmasın diye ayrı bir adım. Birbirinden bağımsız 8 bootstrap (hücre ana ve kopyasız, veri seti ana ve ORMEF ayrı, tohum 1–4) 3 yardımcı süreçte, kırılma ve güç hesabı ana süreçte aynı anda çalışıyor (en fazla 4 süreç). Her iş kendi tohumuyla kendi üreticisini kurduğu için sonuç tek süreçli çalıştırmayla aynı: tek süreçli sürümün (11,5 dk) `yayilim_belirsizlik.json` ve `sonuclar.json` dosyalarıyla bayt bayt karşılaştırıldı.
- **Tek yol:** `yayilim.py` kendi dosyasını (`data/yayilim_belirsizlik.json`) yazar, sonra özeti `04_analiz.attach_h3` ile `sonuclar.json`'a ekler (`h3_hiz_araliklari`, `kirilma_yili`). `04` her çalıştığında aynı fonksiyonu çağırır.
- **Bayatlamaya karşı:** dosyada girdinin izi (`girdi_izi`: analize giren kayıtların hücre × yıl × veri seti tablosu, hücre koordinatları ve kural sabitleri) saklanır. `04` yalnız iz eşleşirse sayıları taşır; eşleşmezse `durum` = `bayat` (dosya yoksa `eksik`) yazar, sayı yazmaz ve `yayilim.py`'yi çalıştırın diye uyarır. Gerçek veride `04` tek başına yeniden çalıştırıldı: `sonuclar.json` bayt bayt aynı kaldı.
- **Aynı düzen H-4'te:** sıcaklık ölçütlerinin karşılaştırması (#15) `scripts/olcutler.py`'de, aynı iz kuralıyla (`04_analiz.attach_h4`); yöntem ve sonuçlar [`docs/analiz-olcutler.md`](analiz-olcutler.md). Tam hat: `03` → `05` → `04` → `yayilim` → `olcutler`.
- **Testler:** `tests/test_yayilim.py` (A-08): `04` yeniden çalışınca anahtarlar korunur; girdi değişince bayat sayılır; `yayilim` `sonuclar.json` olmadan çalışmaz.
