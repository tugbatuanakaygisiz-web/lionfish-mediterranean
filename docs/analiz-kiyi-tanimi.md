# Kıyı hücresinin tanımına derinlik (#89)

> Bu bölümün "Tanım" ve "Duyarlılık" kısımları **sonuçlara bakılmadan** yazıldı ve ayrı bir commit olarak atıldı.
> Sonuçlar ve karşılaştırma aşağıda, sonradan eklendi.

## Neden
- Kıyı hücresi şimdiye kadar yalnız uzaklıkla tanımlanıyordu: merkezi karaya en fazla 25 km olan deniz hücresi.
- Taslak, derinlik verisi gelince tanımın "kıyı ve sığ" olacağını söylüyordu. Derinlik H4'te geldi (#11), ama tanım değişmedi (#40, B2).
- Yürütücü kararı (#40, K2, 2026-12-25): derinlik #15'ten önce kıyı tanımına eklenir.
- Hücrenin **medyan** derinliği bu iş için kullanılmıyor. Dik kıyılarda kıyının dibindeki hücre de derin çıkıyor (Kaş ~1.760 m), ama orada sığ bir şerit var.

## Tanım
**Kıyı hücresi:** (1) merkezi karaya en fazla 25 km olan deniz hücresi, **ve** (2) 0,25°'lik karesinin en az **%5**'i **0–50 m** derinlikte deniz.

- **Derinlik verisi:** ETOPO 2022, 60 yay-saniyesi (~1,8 km). Kaynak `05_degiskenler.py`'dekiyle aynı (NOAA PIFSC OceanWatch ERDDAP, `ETOPO_2022_v1_60s`).
- **Sığ alan payı (`sig_pay_50m`):** hücre karesine düşen bütün ETOPO noktaları (kara dahil) içinde, yüksekliği −50 m ile 0 m arasında (0 hariç) olanların oranı.

**Sığ sınırı: 50 m.** Dayanak: türün okunmuş yayınlarda bildirilen derinliği.
- `data/raw/literatur_kayitlari.csv`'de 17 yayından 62 kayıtta derinlik var. Ortanca 14,5 m; kayıtların %92'si ≤ 30 m, **%97'si ≤ 50 m**, %98'i ≤ 100 m. En derin kayıt 110 m.
- En derin kayıt, türün derinlik aralığına ayrılmış yayından: Taşkavak, Gürkan ve Taylan 2021, *Acta Natura et Scientia* 2(1), 53–57 (literatür listesi #12; Silifke, 3–110 m).
- Kayıtların çoğu dalgıç gözlemi: Kletou, Hall-Spencer ve Kleitou 2016, *Marine Biodiversity Records* 9, 46 (#29; Kıbrıs, 4–43 m). Bilge, Filiz ve Yapıcı 2017, *J. Black Sea/Mediterranean Environment* 23(3), 201–208 (#42; 4–30 m).
- 50 m, bildirilen kayıtların neredeyse hepsini içine alan en küçük yuvarlak sınır.

**Gereken pay: %5.** Dayanak: ölçek hesabı, veriden bağımsız.
- 0,25°'lik kareye ETOPO'nun yaklaşık 15 × 15 = 225 noktası düşer.
- Karenin bir kenarı boyunca bir nokta genişliğinde (~1,8 km) kesintisiz bir sığ şerit 15/225 ≈ %6,7 eder. Bu, aşağı yuvarlanarak %5 alındı.
- Yani tanım şunu istiyor: "hücrede en az dar bir kıyı şeridi kadar, türün yaşadığı derinlikte deniz var".

## Duyarlılık (önceden belirlendi)
Ana tanım bunlardan sonra **değiştirilmez**; bunlar yalnız raporlanır.
- **Derinlik sınırı:** 30 m ve 100 m (literatür kayıtlarının %92 ve %98 noktaları), pay %5.
- **Pay:** 0'dan büyük (tek bir sığ nokta yeter) ve %10, sınır 50 m.

## Sınırlılıklar
- ETOPO'nun ~1,8 km'lik noktası, dik yamaçta kıyının dibindeki sığ şeridi ortalayıp derin gösterebilir. Böyle kıyılarda tanım sığ alanı olduğundan az sayabilir.
- Deniz seviyesinin altındaki kara noktaları ve kıyı lagünleri de "0–50 m deniz" sayılabilir. ETOPO kara/deniz ayrımı yapmaz; yalnız yükseklik verir.
- *(Sonradan eklendi)* **50 m sınırı gözlem çabasından etkilenir.** Derinliği yazılı kayıtların çoğu dalgıç gözlemi; derin sular az araştırılıyor. Sınır "türün yaşadığı en derin yer" değil, "kayıtların çoğunun bulunduğu derinlik". Ham GBIF'te derinliği yazılı 1.484 kaydın %95'i 0–50 m'de (tek seferlik sorgu; `data/raw/gbif.csv`'de derinlik sütunu yok, sayı depodan yeniden üretilemez; Yürütücü kararı, #41 B5). Atlantik'te istilacı aslan balıkları (*Pterois* spp.) denizaltıyla 304 m'ye kadar (Bermuda) görülmüş (Gress vd. 2017, *PeerJ* 5:e3683; aktaran Goodbody-Gringley vd. 2019, *Frontiers in Marine Science* 6:258). Künyeler: `docs/literatur-listesi.md` §D.
- Pay, 0,25°'lik karenin tamamına göre hesaplanır; hücrenin karaya uzaklığı ise 5 km'lik kara maskesiyle (#58) ölçülür. İki ölçüt farklı çözünürlükte.

---

## Sonuçlar: ilk tanım (tanım yazıldıktan sonra ölçüldü)
Tanım bu sonuçlardan sonra **değiştirilmedi**. Betik: `03` → `05` → `04`; karşılaştırma aynı veriyle, yalnız kıyı tanımı değiştirilerek yapıldı.

| | Eski (yalnız 25 km) | **Yeni: 50 m, pay ≥ %5** | 30 m, %5 | 100 m, %5 | 50 m, pay > 0 | 50 m, %10 |
|---|---|---|---|---|---|---|
| Kıyı hücresi | 376 | **225** | 168 | 293 | 333 | 156 |
| Kayıtlı kıyı hücresi (nişe giren) | 194 | **113** | 82 | 158 | 181 | 69 |
| Kıyı dışı kalan kayıtlı hücre (içindeki kayıt) | — | **81 (888)** | 112 (1.252) | 36 (503) | 13 (95) | 125 (1.351) |
| Kış 5. yüzdeliği, °C | 14,67 | **14,45** | 14,54 | 14,63 | 14,64 | 14,57 |
| %95 aralık, °C | 14,33–15,10 | **13,14–14,81** | 12,83–15,02 | 14,12–14,96 | 14,33–15,09 | 12,81–15,02 |
| Eşik (0,5 °C'ye yuvarlanmış) | 14,5 | **14,5** | 14,5 | 14,5 | 14,5 | 14,5 |
| Kayıtlı / arka plan medyanı, °C | 16,49 / 16,18 | **16,46 / 16,07** | 16,48 / 16,16 | 16,45 / 16,09 | 16,46 / 16,14 | 16,46 / 16,20 |
| Mann–Whitney p | 1,9·10⁻⁵ | **4,3·10⁻⁴** | 2,5·10⁻³ | 5,3·10⁻⁵ | 2,0·10⁻⁵ | 2,6·10⁻³ |
| AUC lojistik | 0,711 | **0,692** | 0,697 | 0,707 | 0,714 | 0,709 |
| AUC rastgele orman | 0,649 | **0,777** | 0,716 | 0,713 | 0,697 | 0,746 |
| AUC lojistik, sabit bölümler | 0,711 | **0,720** | 0,751 | 0,749 | 0,724 | 0,759 |
| AUC orman, sabit bölümler | 0,649 | **0,730** | 0,763 | 0,722 | 0,683 | 0,690 |

"Sabit bölümler": çapraz doğrulamanın beş bölümü eski tanımın hücrelerinde kurulup aynen kullanıldı. Böylece AUC farkı, bölümlerin yeniden dağılmasından değil, tanımdan geliyor. Hızlar, ısınma ve eşik üstü alan kıyı tanımını kullanmadığı için değişmedi.

**Ne anlama geliyor**
- **Kayıtların çok olduğu dik kıyılar tanımın dışında kaldı.** Kıyı dışı kalan en kalabalık kayıtlı hücreler şunlar: Kaş–Meis (36,025°K 29,525°D; 87 kayıt; sığ pay %0,4), Kıbrıs güneydoğusu (34,775 / 33,775; 86 kayıt; %1,8), İsrail açığı (32,025 / 34,525; 78 kayıt; %3,6), Girit güneyi (35,025 / 24,525; 53 kayıt; %1,3) ve Kerpe (35,525 / 27,275; 54 kayıt; %3,6). Tür buralarda bol, ama ETOPO'nun ~1,8 km'lik noktası dar sığ şeridi göstermiyor. Bu, "Sınırlılıklar"da önceden yazılan etki. Kayıtlı hücrelerin 81'i (%42) kıyı dışı kalıyor; içlerinde 888 kayıt var.
  > **Düzeltme (sonradan, #89):** bu açıklama eksikti. Asıl sebep ölçüm alanının uyuşmaması: kayıt en yakın hücre merkezine bağlanıyor, sığ pay ise yalnız o hücrenin kendi karesinde ölçülüyordu. Dışlanan 888 kaydın **481'i** bağlandığı hücrenin karesinin dışında. Kaş hücresinin 87 kaydından yalnız **10'u** karenin içinde. Aynı hücrenin toplama alanında 10 tane 0–50 m ETOPO noktası var. Ayrıntı ve yeni tanım: aşağıda "Ön kayıttan sapma".
- **Eşik aynı, belirsizliği büyüdü.** 5. yüzdelik 14,67'den 14,45'e indi; aralık 14,33–15,10'dan 13,14–14,81'e genişledi. 15 °C artık aralığın dışında. Hücre sayısı azaldığı için alt uç belirsizleşti.
- **Model sonucu tanıma duyarlı.** Rastgele ormanın AUC'si 0,649'dan 0,777'ye çıktı; lojistik 0,711'den 0,692'ye indi. Sınır ya da pay değişince AUC 0,69–0,78 arasında oynuyor. Bu, taslaktaki H-5 eşiğine (0,75) yakın bir aralık; bu yüzden H-5 karşılaştırması tanıma çok bağlı.
- **Duyarlılık:** tanım sınırlara duyarlı. Kıyı hücresi sayısı 30 m'de 168'e iniyor, 100 m'de 293'e, "tek sığ nokta yeter" (pay > 0) seçeneğinde 333'e çıkıyor. Pay > 0 ve 100 m seçenekleri eski tanıma en yakın sonucu veriyor.
- **Marmara:** 21 kıyı hücresinin 16'sı yeni tanımda da kıyı.

**Yürütücünün karar vermesi gereken nokta** *(karara bağlandı: ilk tanım bir ölçüm hatası yüzünden ana tanım olmaktan çıkarıldı; bkz. "Ön kayıttan sapma").* Tanım önceden yazıldığı için değiştirilmedi. Ama türün en bol olduğu hücrelerin bir kısmını dışarıda bırakıyor. #15'ten önce şunlardan biri seçilmeli: (a) tanım bu hâliyle kalsın; (b) yeni bir ön kayıtla daha ince bir derinlik ölçüsüne geçilsin (ör. kıyıya en yakın ETOPO noktası ya da 15 yay-saniyelik ETOPO); (c) #15 iki tanımla yan yana verilsin.

---

## Ön kayıttan sapma: yeni ana tanım (#89)
> Bu bölüm **#15 görülmeden, ama yukarıdaki niş ve AUC sonuçları görüldükten sonra** yazıldı. "Sonuçlara bakılmadan" yazılmış değildir. Yukarıdaki ilk tanım ve sonuçları silinmedi; karşılaştırma için duruyor. Yeni tanımın sayıları bu bölüm ayrı bir commit olarak atıldıktan sonra üretildi.

**Ne görüldü (ana oturumdaki bağımsız inceleme, burada yeniden hesaplanacak):**
- **Ölçüm alanı kaydın alanıyla aynı değil.** `assign_cells` bir kaydı en yakın SST'li hücre merkezine (< 0,3°) bağlıyor. `sig_pay_50m` ise yalnız o hücrenin kendi 0,25°'lik karesinde ölçülüyor. Dışlanan kayıtların büyük kısmı, bağlandıkları hücrenin karesinin dışında duruyor. Kaş hücresinde 87 kaydın yalnız 10'u karenin içinde. Yukarıdaki "ETOPO dar şeridi göstermiyor" açıklaması bu yüzden eksikti.
- **%5 sığ alan varlığını değil, şelf genişliğini ölçüyor.** %5 yaklaşık 31 km² ediyor. Eleme sıcaklıkla ilişkili çıktı: kayıtlı hücrelerin soğuklarında az, sıcaklarında çok hücre düşüyor. Bu yüzden eşiği kaydırabilir.

**Neden değişti:** bir ölçüm hatası düzeltiliyor; sonuç beğenilmediği için değil. Derinlik, Yürütücü kararıyla (#40, K2) ana tanımda kalıyor. "Daha az kayıt düşüyor" gerekçe olarak **kullanılmadı**.

**Yeni ana tanım.** Kıyı hücresi şunların ikisini de sağlayan SST'li deniz hücresidir:
1. merkezi karaya en fazla 25 km (değişmedi);
2. **toplama alanında** 0–50 m derinlikte (−50 ≤ z < 0) **en az bir** ETOPO 2022 deniz noktası var.

- **Toplama alanı:** her ETOPO noktası, kayıtlarla **aynı kuralla** bir hücreye bağlanır: en yakın SST'li hücre merkezi, 0,3°'den yakınsa. Kod `04_analiz.py`'deki tek fonksiyonu paylaşır. İki merkeze eşit uzaklıktaki noktada seçimi kayıtlardaki gibi aynı arama ağacı yapar. Kare merkezi yöntemi kullanılmaz. Kayıt verisi tanıma hiç girmez.
- **Kara çukuru ve kapalı lagün:** z < 0 noktaları 8 komşuluklu bağlantılı bölgelere ayrılır. İçinde hiç SST'li hücre merkezi bulunmayan bölgenin noktaları sayılmaz. "Merkez bölgenin içinde" = merkeze en yakın ETOPO noktası o bölgede. Merkezi ETOPO'da karaya düşen hücre hiçbir bölgeyi işaretlemez.
- **Sınır:** 50 m (ilk tanımla aynı dayanak: literatür kayıtlarının %97'si). En az nokta sayısı: 1.
- **Gerekçe:** ölçülen alan, kaydın atandığı alanla aynı olmalı. Soru "türün bulunabileceği derinlik bu hücrenin kıyısında var mı?"dır, şelfin ne kadar geniş olduğu değil.

**Elenen seçenekler ve gerekçeleri:**
- *%5, kendi karesi* (ilk tanım): ölçüm alanı kayıt alanından farklı; şelf genişliğini ölçüyor; eleme sıcaklıkla ilişkili.
- *Pay > 0, kendi karesi:* alan uyuşmazlığı sürüyor.
- *Yalnız 25 km:* Yürütücü kararı (K2) derinliği ana tanıma koyuyor. 25 km duyarlılık olarak raporlanır.
- *Toplama alanı, kare merkezi yöntemiyle:* noktalar kare sınırına eşit uzaklıkta düşünce sonuç oynuyor; kayıtların kuralından da farklı.
- *Daha ince derinlik verisi (15 yay-saniye) ile yeni ön kayıt:* ölçüm alanı sorununu çözmüyor; ayrı bir indirme ve karar gerektirir.

**#15 için:** H1 kararı yalnız bu ana tanımla verilir. 25 km ve "%5, kendi karesi" tanımları duyarlılık olarak yan yana verilir; kazananı seçemezler. Sonuç tanıma göre değişirse "tanıma duyarlı" diye yazılır.

## Sonuçlar: yeni ana tanım (tanım commit'i `d88d861`'den sonra ölçüldü)

> **#82'den sonra (2026-12-26):** Bu bölümdeki tablolar #89 tarihindeki veriyle (ORMEF iki sürüm). ORMEF tek sürüme (OBIS) geçince ana tanımın güncel değerleri: kayıtlı kıyı hücresi 186 (351'den), kış 5. yüzdeliği 14,70 °C (%95: 14,33–15,15), kayıtlı / arka plan medyanı 16,46 / 16,18 °C, hattın tek bölümlemesinde AUC lojistik 0,605 / orman 0,710, rastgele bölümlemelerin ortancası lojistik **0,693** (%95: 0,630–0,740), orman **0,716** (0,650–0,755). Öteki tanımlar yeniden hesaplanmadı. Güncel sayılar: `data/sonuclar.json`.
Üç tanım aynı veriyle, yalnız kıyı ölçütü değiştirilerek karşılaştırıldı. Kış sıcaklığı = hücrenin 2016–2025 ortalaması.

| | 25 km | %5 kendi karesi (ilk tanım) | **Yeni ana tanım** |
|---|---|---|---|
| Kıyı hücresi | 376 | 225 | **351** |
| Kayıtlı kıyı hücresi (nişe giren) | 194 | 113 | **192** |
| Elenen **boş** hücre (25 km'deki 182'den) | — | 70 (%38) | **23 (%13)** |
| Elenen **kayıtlı** hücre (194'ten) | — | 81 (%42) | **2 (%1)** |
| Elenen hücrelerdeki kayıt | — | 888 | **3** |
| Kayıtlı, kış < 15 °C: elenen | — | 0 / 16 | **0 / 16** |
| Kayıtlı, kış ≥ 15 °C: elenen | — | 81 / 178 | **2 / 178** |
| Boş, kış < 15 °C: elenen | — | 26 / 88 | **7 / 88** |
| Boş, kış ≥ 15 °C: elenen | — | 44 / 94 | **16 / 94** |
| Kış 5. yüzdeliği / %95 aralık, °C | 14,67 / 14,33–15,10 | 14,45 / 13,14–14,81 | **14,67 / 14,33–15,11** |
| Eşik (0,5 °C'ye yuvarlanmış) | 14,5 | 14,5 | **14,5** |
| Kayıtlı / arka plan medyanı, °C | 16,49 / 16,18 | 16,46 / 16,07 | **16,49 / 16,18** |
| Mann–Whitney p | 1,9·10⁻⁵ | 4,3·10⁻⁴ | **2,7·10⁻⁵** |
| AUC lojistik / orman, hattın tek bölümlemesi | 0,711 / 0,649 | 0,692 / 0,777 | **0,575 / 0,686** |
| AUC lojistik / orman, 25 km'nin bölümleri sabit | 0,711 / 0,649 | 0,720 / 0,730 | **0,726 / 0,662** |
| AUC lojistik, blokların 300 rastgele bölümlemesi: ortanca (%95) | 0,672 (0,607–0,725) | 0,678 (0,596–0,744) | **0,684 (0,619–0,731)** |
| AUC orman, 100 rastgele bölümleme: ortanca (%95) | 0,665 (0,588–0,712) | 0,741 (0,651–0,783) | **0,696 (0,629–0,741)** |

**Duyarlılık (yeni tanımın kendi sınırları):**
- 30 m: 343 kıyı, 189 kayıtlı, 5 kayıtlı hücre (15 kayıt) elenir; 5. yüzdelik 14,66 (14,33–15,10). 36,025°K 27,525°D hücresi 30 m'de yalnız iki eşitlik noktasına bağlı: bu noktalar ona sayılırsa kıyı hücresi 344 olur. 20 karıştırmada hep 343 çıktı. Bu bir sınırlılık; 50 m'lik ana tanımı etkilemiyor.
- 100 m: 362 kıyı, 194 kayıtlı, kayıtlı hücre elenmez; 14,67 (14,33–15,10).
- Eşitlik: iki merkeze eşit uzaklıktaki noktalar iki hücreye de sayılınca **hiçbir hücrenin durumu değişmiyor**.
- Hücre sırası: eşitlikte seçimi arama ağacı yapıyor ve bu seçim hücre sırasına bağlı olabilir. Hücre listesi karıştırılınca (tohum 0) 23 hücrenin nokta sayısı değişiyor (toplam nokta sayısı aynı), ama **kıyı kümesi değişmiyor** (351 hücre, fark yok). Sınırlılık: eşitlik noktalarının hangi hücreye gittiği sıraya bağlı; bugünkü veride kıyı tanımını etkilemiyor.
- ETOPO kutusunun batı kenarı (21,875°D): 3 batı hücresinin toplama alanı kutunun dışına taşıyor. Hücreler 33,025/22,025, 36,775/22,025 ve 38,275/22,025; 0–50 m nokta sayıları 29 yerine 19, 65 yerine 49, 29 yerine 13. Daha geniş bir kutuyla yeniden indirilip denendi: üç tanımda (30/50/100 m) kıyı durumu değişmiyor.
- Lagün kuralı kaldırılsa (bütün z < 0 noktalar sayılsa) 27 hücrenin nokta sayısı artıyor, ama yine **hiçbir hücrenin kıyı durumu değişmiyor**.

**Kara çukuru ve lagün kuralı:** ETOPO'da 60 kapalı z < 0 bölgesi var; 3'ü SST'li hücre merkezi içeriyor:
- ana deniz: 1.289 merkez; Marmara da bu bölgede, Çanakkale Boğazı'yla bağlı;
- Korint Körfezi: 4 merkez;
- Mısır kıyısında tek noktalık bir lagün pikseli: 1 merkez, 31,275°K 30,275°D.

Sayılmayan bölgelerde 1.586 tane 0–50 m nokta var: Katara çukuru, Ölü Deniz, çalışma alanının kenarındaki Karadeniz parçası ve Nil deltası lagünleri gibi. Midilli'deki Kalloni Körfezi'ne benzer, merkez içermeyen yarı kapalı körfezler de sayılmıyor. Marmara'nın 23 hücresinden 21'inin toplama alanında 0–50 m nokta var; yani Marmara yanlışlıkla elenmedi. **Boğazlar:** Çanakkale Boğazı ~1,8 km'lik ızgarada kopmuyor; Marmara ana deniz bölgesinde. Marmara hücrelerinin 7'sinin, İstanbul Boğazı hücresinin (41,025°K 29,025°D) ise merkezi ETOPO'da karaya düşüyor; bu hücreler bölge işaretlemiyor, ama noktaları ana deniz bölgesinden alıyor. İstanbul Boğazı'nın kuzey ucunda 7 noktalık bir parça ana denizden kopuk ve merkezsiz olduğu için sayılmıyor. İstanbul hücresi yine de 55 noktayla kıyı. Kural gereği SST'li merkez içeren hiçbir bölge elenmedi. Sayılmayan, kıyıya yakın küçük bölgelerin bir kısmı gerçek deniz körfezi: Midilli'de Kalloni ve Gera körfezleri. Bu körfezler ızgarada ana denizden kopuyor.

**Elenen hücreler (yeni tanım, 25 hücre).** Hepsi karaya 12–25 km uzaklıktaki derin su hücreleri. Toplama alanlarında hiç 0–50 m nokta yok: kıyıya daha yakın komşu hücre o noktaları alıyor.
- Kayıtlı olan 2 hücre: 36,275°K 22,525°D (1 kayıt) ve 36,525°K 27,525°D (2 kayıt).
- Dağılım: Yunanistan kıyıları açığında (Girit, Onikiadalar, Kiklad, Mora, Kuzey Ege, Sakız Boğazı) 20 hücre. Türkiye'nin Akdeniz kıyısı açığında 4 hücre: 36,275°K 29,025°D, 36,025°K 30,525°D, 36,025°K 32,275°D ve 36,275°K 34,275°D. Marmara'da 1 hücre: 40,775°K 28,025°D.
- Tam liste (°K/°D): 34,775/24,275; 35,025/23,525; 35,275/27,275; 35,775/27,025; 35,775/28,025; 36,025/22,775; 36,025/28,275; 36,025/30,525; 36,025/32,275; 36,275/22,275; 36,275/22,525 (1 kayıt); 36,275/23,275; 36,275/29,025; 36,275/34,275; 36,525/27,525 (2 kayıt); 37,025/24,275; 37,775/25,275; 38,025/26,275; 39,025/24,275; 39,775/23,525; 39,775/23,775; 40,025/24,275; 40,025/24,525; 40,275/24,525; 40,775/28,025.

**Ne anlama geliyor**
- **Yeni tanım 25 km'ye çok yakın.** Derinlik ölçütü çoğunlukla kayıtsız, derin hücreleri eliyor: boş hücrelerin %13'ü, kayıtlı hücrelerin %1'i. Kayıtlı kıyı hücrelerinin oranı %51,6'dan %54,7'ye yükseldi. "Derinlik sonucu iyileştirdi" denemez. Eşik, aralık ve medyanlar değişmedi.
- **İlk tanımın kayması yalnız hücre azalmasından değildi.** 194 kayıtlı hücreden rastgele 113 hücre seçilince (10.000 kez, tohum 0) 5. yüzdeliğin ortancası 14,73 °C çıkıyor (%95: 14,47–15,10). 14,45 °C ya da altı yalnız %2,0. İlk tanım sıcak hücreleri seçerek eliyordu: kayıtlı ve kış ≥ 15 °C olan 178 hücrenin 81'i, kış < 15 °C olan 16 hücrenin hiçbiri. Yukarıdaki "hücre sayısı azaldığı için alt uç belirsizleşti" açıklaması bu yüzden eksikti.
- **AUC (ana değer):** blokların 300 rastgele bölümlemesinde lojistik ortanca **0,684** (%95: 0,619–0,731), 100 bölümlemede rastgele orman ortanca **0,696** (0,629–0,741). Hattın tek bölümlemesi (`GroupKFold`) lojistikte 0,575 veriyor; bu rastgele bölümlemelerin %95 aralığının dışında. (#82'den sonra: 0,693 (0,630–0,740), 0,716 (0,650–0,755), tek bölümleme 0,605; yine aralığın dışında.)
- **Ölçü değişikliği, açıkça:** ana AUC'yi tek bölümlemeden rastgele bölümlemelerin ortancasına geçirme kararı, yeni tanımın **0,575'i görüldükten sonra** verildi. Gerekçe bölümlemeye duyarlılık: 25 km tanımındaki 0,711 de dağılımın üst ucundaydı (ortanca 0,672). Sonuç beğenilmediği için değil, tek bölümleme hangi tanımda olursa olsun güvenilir olmadığı için. Kod: `04_analiz.model_auc_random` (tohum 0); değerler `sonuclar.json` `auc_*_rastgele_bolum`. Tek bölümlemeli `auc_lojistik` / `auc_rastgele_orman` karşılaştırma için duruyor.
- Bu ölçüyle üç tanımın lojistik AUC'si birbirine yakın: ortanca 0,672–0,684. #15 ve H-5 için not: tek bölümlemeli AUC tek başına raporlanmamalı.
