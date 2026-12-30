# Tür dağılım modeli, senaryolar ve H2 testi (H6: #17, #18, #19; H7: #20, #22, #21)

## 1. Hedef-grup arka planı (#17)

> "Tanım" bölümü **sonuçlara bakılmadan** yazıldı ve ayrı bir commit olarak atıldı.
> Kayıtlar bu commit'ten sonra indirildi. Sonuçlar aşağıda, sonradan eklendi.

### Neden
- Aslan balığı kayıtları, insanların çok dalış yaptığı, çok fotoğraf çektiği ve çok yayın yazdığı yerlerde yoğun. Rastgele seçilen arka plan, modele "türün yaşadığı yer" yerine "insanların baktığı yer" farkını öğretebilir.
- **Hedef-grup arka planı:** arka plan, aynı kişilerin aynı yöntemle kaydettiği **başka** türlerin konumlarından seçilir. Böylece arka plan da kayıtla aynı gözlem çabasını taşır; model kalan farkı (sıcaklık) öğrenmeye zorlanır.

### Tanım
**Hangi veri setleri.** Yalnız aslan balığının temiz kayıtlarını veren veri setleri (`data/temiz_kayitlar.csv`, literatür dışı). Liste elle yazılmaz; betik bu dosyadan çıkarır. Bugün bunlar: OBIS'te ORMEF v1.1 (1.177 kayıt), GBIF'te iNaturalist (446), Yunan denizlerinin yabancı türleri veri seti (256), İsrail Doğa ve Parklar İdaresi (INPA, 125), Observation.org, Seawatchers, BioObs, Diveboard ve küçük birkaç set.
- Gerekçe: "aynı kişiler, aynı yöntem" en doğrudan böyle sağlanır. Aslan balığını kaydeden dalgıç, fotoğrafçı, balıkçı ve yayın derleyicisi, aynı veri setine başka türleri de aynı yolla giriyor.
- ORMEF ve Yunan veri seti yalnız **yabancı** türleri içerir. Bu yüzden listede hem yabancı hem yerli türler var: yabancı türler bu iki derlemenin çabasını, yerli türler vatandaş bilimi (iNaturalist, Observation.org, dalış platformları) çabasını taşır.

**Hangi türler (19 tür, aslan balığı yok).** Seçim ölçütleri: (1) aslan balığıyla aynı ortamda yaşıyor (kayalık, resif, 0–50 m kıyı); (2) dalgıç ve şnorkelcinin kolayca görüp fotoğrafla tanıyabildiği belirgin bir tür; (3) Doğu Akdeniz'de yaygın. Trolle ya da derin sularda yakalanan türler (ör. *Upeneus*, *Saurida*) alınmadı: onlar başka bir yöntemin çabasını taşır.
- *Yabancı (Kızıldeniz kökenli) kıyı balıkları, 9:* *Siganus luridus*, *Siganus rivulatus*, *Fistularia commersonii*, *Lagocephalus sceleratus*, *Torquigener flavimaculosus*, *Sargocentron rubrum*, *Pempheris rhomboidea*, *Parupeneus forsskali*, *Stephanolepis diaspros*.
- *Yerli kayalık balıkları, 10:* *Epinephelus marginatus*, *Sparisoma cretense*, *Thalassoma pavo*, *Coris julis*, *Chromis chromis*, *Serranus scriba*, *Diplodus vulgaris*, *Sciaena umbra*, *Muraena helena*, *Scorpaena maderensis*.

**Hangi yıllar: 2016–2025.** Modelin "var" etiketi bu on yıldan (`04_analiz.py`, `RECENT`); arka planın çabası da aynı dönemi göstermeli.

**Nasıl indirilir.** GBIF occurrence search ve OBIS v3 açık API'leri, giriş gerekmeden. Alan aslan balığı indirmesiyle aynı (22–37°D, 30–41°K), koordinatlı kayıtlar. GBIF'te veri seti süzgeci sorguda, OBIS'te indirmeden sonra uygulanır. İndirme dondurulur: ham dosya varsa yeniden indirilmez (`--yeniden` ile yenilenir). Gözlemci adı dosyaya yazılmaz; kopya ayıklamada kullanılmak üzere yalnız adın kısa bir özeti (SHA-1, ilk 10 karakter) tutulur.

**Eleme (aslan balığıyla aynı kurallar, `03_temizle.py`'deki fonksiyonlarla).**
1. Yokluk (absent) kaydı ve yılı eksik kayıt atılır.
2. `location_steps`: koordinat eksik ya da (0,0); alan dışı; enlem = boylam; konum belirsizliği > 10 km.
3. `land_step`: karada ve denize ~10 km'den uzak.
4. `duplicates`: aynı yıl, ~500 m, uyumlu tarih (aynı gün farklı gözlemci ayrı gözlemdir). **Tür tür** uygulanır: aynı yerde aynı gün iki farklı tür iki ayrı kayıttır.
5. Hücreye bağlama: `04_analiz.py`'deki `assign_cells` (en yakın hücre merkezi, < 0,3°).
6. Yalnız **kıyı hücreleri** kalır: `coastal_cells`, ana tanım (karaya ≤ 25 km ve toplama alanında en az bir 0–50 m ETOPO noktası; 351 hücre; `docs/analiz-kiyi-tanimi.md`).

Aslan balığına özgü adımlar (literatür eşleştirmesi, ilk kayıt işareti, elle inceleme) burada yok: hedef grupta literatür kaynağı ve elle kontrol yok.

**Arka plan.**
- *Hücre düzeyi (ana):* hedef-grup kaydı en az bir olan kıyı hücresi arka plan hücresidir. Hücre başına **gözlem çabası** = o hücredeki temiz hedef-grup kaydı sayısı. 351 kıyı hücresinin hepsi tabloda (çabası 0 olanlar da).
- *Nokta düzeyi (MaxEnt için):* temiz hedef-grup kayıtlarından 10.000 nokta, tohum 0. Kayıt 10.000'den fazlaysa yerine koymadan, azsa yerine koyarak çekilir; ikisinde de bir hücrenin payı çabasıyla orantılı olur.
- Model kurma ve AUC bu işte yok (#18). Tanım sonuca göre ayarlanmasın diye.

### Önceden yazılan riskler
- **Kıyı tanımı, kayıtların görüldüğü derinliğe dayanıyor.** 50 m sınırı "türün en derin yaşadığı yer" değil, "kayıtların çoğunun bulunduğu derinlik" (dalgıç gözlemi). Arka plan da aynı dalgıç sularından geliyor. Bu ikisi birlikte modelin gözlem çabasını öğrenme riskini azaltır, ama ortadan kaldırmaz: hedef grup ile aslan balığının çabası birebir aynı değil.
- **Derin sular az araştırılmış.** Kıyı tanımının dışında kalan derin sularda kayıt olmaması "tür yok" demek değil. Bu sular arka plana girmez; model onlar hakkında bir şey söylemez.
- **Yabancı türler de yayılıyor.** Listedeki yabancı türlerin çoğu aslan balığıyla aynı yoldan (Süveyş) gelip kuzeye yayılıyor. Onların kayıtları da sıcak güneydoğuda yoğun olabilir. O zaman arka plan, kaydın sıcaklık sinyalinin bir kısmını "çaba" sayıp silebilir; model sıcaklığın etkisini olduğundan zayıf gösterebilir.
- **Çaba her yerde ölçülmüyor.** Hedef-grup kaydı hiç olmayan kıyı hücresinde çaba bilinmiyor; bu hücreler arka plana girmez.

---

### Sonuçlar (tanım commit'i `8caf0f3`'ten sonra ölçüldü)
Tanım bu sonuçlardan sonra **değiştirilmedi**. Betik: `scripts/arka_plan.py`; iki kez çalıştırıldı, `data/arka_plan.csv` ikisinde de aynı (aynı MD5).

**Kayıtlar (2016–2025, erişim 2026-12-28).** Ham: GBIF 9.625 (iNaturalist 7.705, Yunan yabancı türler seti 1.300, Observation.org 292, INPA 168, BioObs 71, diğerleri 89), OBIS 3.192 (hepsi ORMEF). Eleme (`data/arka_plan_ozeti.csv`):

| Adım | Elenen | Kalan |
|---|---|---|
| Ham kayıt | — | 12.817 |
| Konum belirsizliği > 10 km | 639 | 12.178 |
| Karada, denize > ~10 km uzak | 6 | 12.172 |
| Tekrar eden kayıt (tür tür) | 3.019 | 9.153 |
| Kıyı hücresi dışında | 866 | **8.287** |

Öteki adımlar (yokluk, yıl eksik, koordinat, alan) hiçbir kayıt elemedi. Kopyaların çoğu, aynı gözlemin hem ORMEF'te hem GBIF'teki bir sette bulunmasından.

- **Arka plan: 8.287 kayıt, 351 kıyı hücresinin 240'ı.** Kayıtların %58'i yabancı 9 türden. En çok kayıt: *Siganus rivulatus* 1.222, *S. luridus* 1.037, *Thalassoma pavo* 758. En az: *Sciaena umbra* 2, *Epinephelus marginatus* 110.
- **10.000 nokta** yerine koyarak çekildi (kayıt 10.000'den az); 240 hücrenin 230'una düştü. Düşmeyen 10 hücrenin çabası 1–3 kayıt.
- **Çaba çok dengesiz.** Kaydı olan hücrelerde ortanca 14 kayıt; 25 hücrede tek kayıt. En yoğun hücreler: Kaş–Meis (36,025°K 29,525°D) 286, Kıbrıs güneydoğusu (35,025 / 34,025) 275, Girit kuzeyi (35,275 / 25,775) 256.

**Bölgelere göre** (kaba bölge, `bolge` sütunu; sınırlar yaklaşık):

| Bölge | Kıyı hücresi | Hedef-grup kaydı **olmayan** | Hedef-grup kaydı | Aslan balığı kaydı |
|---|---|---|---|---|
| Yunanistan (Ege, Kiklad, Mora) | 101 | 15 | 2.500 | 300 |
| Kuzey Ege / Çanakkale | 47 | 14 | 437 | 15 |
| Türkiye batı / Doğu Ege adaları | 46 | 7 | 1.814 | 319 |
| Türkiye güney | 31 | 13 | 554 | 120 |
| Girit | 20 | 0 | 1.434 | 284 |
| Marmara | 20 | 16 | 39 | 0 |
| Mısır (Nil deltası, Sina) | 20 | 14 | 17 | 9 |
| Kıbrıs | 17 | 4 | 724 | 313 |
| Mısır batı | 16 | 12 | 15 | 8 |
| Libya | 14 | 10 | 10 | 9 |
| Lübnan / Suriye | 11 | 5 | 85 | 127 |
| İsrail / Gazze | 8 | 1 | 658 | 119 |
| **Toplam** | **351** | **111** | **8.287** | **1.623** |

**Hedef-grup kaydı hiç olmayan 111 kıyı hücresi.** En büyük boşluk Afrika kıyısı: Libya, Mısır batı ve Nil deltası–Sina'da 50 hücrenin 36'sı boş, kaydı olan hücrelerde de toplam 42 kayıt var. Sonra Marmara (20'de 16), Kuzey Ege (47'de 14), Türkiye güneyi (31'de 13; çoğu Mersin–İskenderun arası) ve Lübnan–Suriye (11'de 5). Bu kıyılarda çaba "yok" değil, **bu veri setlerine girmiyor**.

**Aslan balığı kaydı olup hedef-grup kaydı olmayan 15 hücre (59 aslan balığı kaydı).** 2016–2025'te aslan balığı kaydı olan 172 kıyı hücresinin 15'i. En büyüğü Lübnan–Suriye: 4 hücrede 42 kayıt (Trablus açığı 34,525°K 35,775°D tek başına 28). Ötekiler Libya (3 hücre, 5 kayıt), Mısır batı (3, 6), Türkiye güney (3, 3) ve Ege (2, 3). Bu 59 kaydın 50si ORMEF'in yayınlardan derlediği kayıtlar: aslan balığı yayına girmiş, aynı yerdeki başka türler girmemiş. Hücre düzeyindeki arka planda bu hücreler yok; model onların sıcaklığını "çaba" olarak görmez.

**Marmara.** 20 kıyı hücresinin 16'sında hedef-grup kaydı yok; 39 kaydın 35'i tek hücrede. Aslan balığı kaydı yok. Yani Marmara'da "kayıt yok" ile "kimse bakmadı" ayrılamıyor. #18'deki Marmara'lı / Marmara'sız karşılaştırmada Marmara hücrelerinin çoğu hücre düzeyi arka plana zaten girmeyecek.

**Çaba ile aslan balığı kaydının ilişkisi.** Hücre başına hedef-grup kaydı ile aslan balığı kaydı arasında Spearman sıra korelasyonu 0,70 (351 hücre). Bu bir model sonucu değil; ama aslan balığı kayıtlarının büyük kısmının çabanın yoğun olduğu yerde olduğunu, düzeltmenin neden gerektiğini gösteriyor.

### Riskler (sonuçlardan sonra)
- Önceden yazılan dört risk geçerli. Ek olarak:
- **Boşluklar sıcaklıkla ilişkili olabilir.** Boş hücreler hem en sıcak güneyde (Libya, Mısır) hem en soğuk kuzeyde (Marmara, Kuzey Ege) toplanıyor. Hücre düzeyi arka plan bu iki ucu az temsil eder; model sıcaklık aralığının uçlarında daha belirsiz olur.
- **Tek bir veri seti baskın.** Kayıtların %60'ı iNaturalist'ten (7.705 / 12.817 ham). Çaba haritası büyük ölçüde iNaturalist kullanıcılarının (turistik dalış yerleri) haritası.
- **ORMEF yalnız yabancı türleri içerir.** Arka plandaki ORMEF çabası yabancı türlerin yayıldığı yerleri gösterir; bu da sıcaklıkla bağlantılı (önceden yazılan "yabancı türler de yayılıyor" riski).

## 2. Model karşılaştırması (#18)

> "Tasarım" bölümü **hiçbir AUC'ye bakılmadan** yazıldı ve ayrı bir commit olarak atıldı.
> Değişkenler arasındaki korelasyon (model sonucu değil) tasarımdan önce hesaplandı. Sonuçlar aşağıda, sonradan eklendi.

### Tasarım

**Birim: kıyı hücresi** (ana tanım, 351 hücre). Dönem 2016–2025: sıcaklıklar bu on yılın hücre ortalaması; "var" = hücrede bu yıllarda en az bir aslan balığı kaydı (`04_analiz.py`, `filter_records` sonrası; 172 hücre).

**Değişkenler.** Adaylar önem sırasıyla: kış minimumu (`kis_min`; H1'in ölçütü, #15'te ana karşılaştırmada en iyi), Ağustos ortalaması (`agustos_ort`; yaz sıcaklığı), toplama alanındaki 0–50 m ETOPO noktası sayısının logaritması (`log(1 + sig_nokta_50m)`; sığ yaşam alanı miktarı, kayıtların bağlandığı alanla aynı alan), yıllık ortalama, 16 °C üstü ay sayısı, kendi karesinin sığ payı (`sig_pay_50m`), medyan derinlik (`derinlik_m`). Kural: bir aday, listede kendisinden önce gelip kalan **her** değişkenle 351 kıyı hücresinde |Spearman| < 0,7 ise kalır.
- Sonuç (korelasyonlar): kış minimumu kalır. Ağustos ortalaması kalır (0,68). Sığ nokta sayısı kalır (sıcaklıklarla ≤ 0,25). Yıllık ortalama (kışla 0,93), 16 °C üstü ay (0,96), sığ pay (sığ nokta sayısıyla 0,91) ve medyan derinlik (−0,76) çıkar.
- **Model değişkenleri: `kis_min`, `agustos_ort`, `log(1 + sig_nokta_50m)`.** Enlem ve boylam değişken değil.
- Medyan derinlik zaten dik kıyıda yanıltıcı (`docs/analiz-kiyi-tanimi.md`); sığ nokta sayısı türün yaşadığı derinliğin miktarını ölçüyor.

**Hedef-grup düzeltmesiyle (ana) veri.**
- *Model hücreleri:* aslan balığı ya da hedef-grup kaydı olan kıyı hücreleri (255). İkisi de olmayan 96 hücrede çaba bilinmiyor; modele girmez.
- *Lojistik regresyon ve rastgele orman:* var = 1 (172 hücre); hedef-grup kaydı olup aslan balığı kaydı olmayan hücre = 0 (83). Yani "0", "birileri baktı, başka balıkları kaydetti, aslan balığını kaydetmedi" demek (hedef-grup yokluğu).
- *MaxEnt:* güvenilir ve hafif bir Python MaxEnt paketi kurulmadı; yerine **MaxEnt eşdeğeri: ağırlıklı, L1 cezalı lojistik regresyon** (Fithian ve Hastie 2013; R'daki `maxnet`'in kullandığı yol). Var: eğitim bölümündeki var hücreleri (hücre başına bir nokta). Arka plan: #17'nin 10.000 noktası (`data/arka_plan.csv`); her nokta kendi hücresinin değişkenlerini alır, yani bir hücre çabası kadar temsil edilir. Ağırlık var = 1, arka plan = 100 (`maxnet` varsayılanı). Öznitelikler: doğrusal, karesel ve her değişkende eğitim verisinin %10–90 yüzdeliklerinde 9 menteşe (hinge). Ceza sabit (C = 1, ölçeklenmiş değişkenlerle).
- **Aslan balığı kaydı olup hedef-grup kaydı olmayan 15 hücre:** var = 1 olarak modelde kalır (kaydın kendisi çabanın kanıtı). MaxEnt'in arka planında yoktur (orada çaba sıfır görünür). Bu bir sınırlılık olarak raporlanır.

**Eski yöntem (yanlılık düzeltmesi yok), yan yana.** `04_analiz.py`'nin yolu: 351 kıyı hücresinin hepsi; var = 1, öteki bütün kıyı hücreleri = 0. MaxEnt'in arka planı: her kıyı hücresinden bir nokta (eşit ağırlık). Aynı değişkenler, aynı ayarlar.

**Değerlendirme.**
- 2°'lik mekânsal bloklar (`spatial_blocks`); bloklar her tekrarda rastgele 5 bölüme dağıtılır (`random_block_folds`), **200 tekrar, tohum 0**. Her tekrarda üç model **aynı bölümlerle** kurulur ve **aynı test hücrelerinde** ölçülür.
- Test hücreleri: ana yöntemde test bloklarındaki model hücreleri (var vs hedef-grup yokluğu). Eski yöntemde test bloklarındaki bütün kıyı hücreleri. Eski yöntem ayrıca ana yöntemin test hücrelerinde de ölçülür; böylece iki yöntem aynı hücrelerde karşılaştırılır.
- AUC: her tekrarda 5 bölümün ortalaması (test ya da eğitimde tek sınıf kalan bölüm atlanır). Rapor: 200 tekrarın **ortancası ve %95 aralığı** (2,5–97,5 yüzdelik).
- TSS (duyarlılık + özgüllük − 1): eşik **yalnız eğitim bölümünde**, eğitim hücrelerinde TSS'yi en büyük yapan değer seçilir; test bölümüne o eşik uygulanır. Rapor aynı biçimde.
- **Ayar seçimi yok:** bütün ayarlar önceden sabit (orman: 300 ağaç, yaprakta en az 5 hücre, `04_analiz.py`'deki gibi; lojistik: ölçeklenmiş, sklearn varsayılanı; MaxEnt eşdeğeri: yukarıda). Sonuca bakıp ayar değiştirilmez.
- **Marmara'lı ve Marmara'sız:** Marmara hücreleri (`olcutler.py`, `MARMARA`) hem eğitimden hem testten çıkarılarak aynı değerlendirme tekrar yapılır.

**H-5 kararı (tek sayı).** Ana yöntem (hedef-grup düzeltmesi), Marmara'lı veri: üç modelden AUC ortancası en yüksek olanın ortancası **≥ 0,75** ise H-5 tuttu. En iyi model aynı sayıyla seçildiği için bu sayı hafifçe iyimserdir; aralık ve Marmara'sız sonuç yanında verilir. Tutmazsa tasarım değiştirilip yeniden denenmez; B planı seçenekleri yazılır, karar Yürütücüye bırakılır.

### Yürütücünün açıklaması: AUC ve mekânsal blok
**AUC neyi ölçüyor?** Modelin, balığın kaydedildiği kıyıları kaydedilmediği kıyılardan ne kadar iyi ayırt ettiğini. 0,5 yazı tura atmak gibi, 1 ise kusursuz.

**0,762 ne demek?** Biri balığın kaydedildiği, biri kaydedilmediği rastgele iki kıyı seçelim. Model, kaydedilene yaklaşık %76 ihtimalle daha yüksek puan verir.

**Neden haritanın hiç görmediği bir parçasında sınadık?** Yan yana kıyıların sıcaklığı ve kayıtları birbirine benzer. Model yandaki kıyıyı önceden görmüşse sınav kolaylaşır ve puanı olduğundan yüksek çıkar. Bu yüzden haritayı büyük karelere böldük, bir kısmıyla eğitip diğerlerinde sınadık. Bunu 200 farklı bölmeyle yaptık, 0,762 bunların ortanca (ortadaki) değeri.

**Neden çok güvenmemeliyiz?**
- Hedef ilk denemede tutmadı (0,733); ikincide eşik çevresinde (0,762), tutup tutmadığı bölümlemeye bağlı: #43'te bağımsız kodla başka 20 bölümleme 0,751 verdi (Yürütücü kararı 2).
- Marmara çıkarılınca 0,742'ye, yani hedefin altına düşüyor.
- Yalnız "oraya ne kadar bakılmış" bilgisi bile 0,718 alıyor, model ondan biraz daha iyi.
- Kayıt olmaması balığın orada olmadığını göstermez.

*Tuğba Tuana Kaygısız, 2026-12-28*

### Sonuçlar (tasarım commit'i `bb79336`'dan sonra ölçüldü)
Tasarım bu sonuçlardan sonra **değiştirilmedi**. Betik: `scripts/model.py` (~13 dakika, 4 paralel iş). İlk çalıştırmada MaxEnt eşdeğerinin çözücüsüne tohum verilmemişti (test yakaladı); `random_state=0` eklenip yeniden çalıştırıldı, aşağıdaki sayılar ikinci çalıştırmadan. Fark yalnız MaxEnt satırlarında ve ≤ 0,005 AUC. Sayılar: `data/model_sonuclari.json`; tekrar başına değerler `data/model_tekrarlar.csv`. 200 rastgele blok bölümlemesi, tohum 0; ortanca (%95 aralık).

**Ana yöntem (hedef-grup düzeltmesi), Marmara'lı: 255 hücre (172 var, 83 hedef-grup yokluğu)**

| Model | AUC | TSS |
|---|---|---|
| MaxEnt eşdeğeri | 0,582 (0,470–0,674) | 0,215 (0,067–0,340) |
| **Rastgele orman** | **0,733 (0,663–0,782)** | 0,322 (0,177–0,426) |
| Lojistik regresyon | 0,691 (0,586–0,759) | 0,304 (0,155–0,432) |

**Ana yöntem, Marmara'sız: 251 hücre (172 var, 79 yokluk)**

| Model | AUC | TSS |
|---|---|---|
| MaxEnt eşdeğeri | 0,544 (0,422–0,621) | 0,129 (−0,001–0,238) |
| Rastgele orman | 0,710 (0,615–0,768) | 0,281 (0,122–0,395) |
| Lojistik regresyon | 0,665 (0,564–0,747) | 0,255 (0,112–0,378) |

**Eski yöntem (düzeltme yok), yan yana.** "Aynı test" = ana yöntemin test hücrelerinde; "kendi testi" = bütün kıyı hücreleri (351 / Marmara'sız 331).

| Model | Marmara'lı, aynı test | Marmara'lı, kendi testi | Marmara'sız, aynı test | Marmara'sız, kendi testi |
|---|---|---|---|---|
| MaxEnt eşdeğeri | 0,727 (0,666–0,789) | 0,733 (0,674–0,776) | 0,703 (0,636–0,764) | 0,697 (0,629–0,746) |
| Rastgele orman | 0,723 (0,640–0,778) | 0,729 (0,660–0,782) | 0,697 (0,616–0,751) | 0,699 (0,622–0,746) |
| Lojistik regresyon | 0,700 (0,607–0,761) | 0,677 (0,623–0,736) | 0,676 (0,570–0,752) | 0,641 (0,571–0,703) |

TSS'ler `data/model_sonuclari.json`'da (eski yöntemde 0,19–0,32 arası).

**H-5: tutmadı.** Ana yöntemde en iyi model rastgele orman; AUC ortancası **0,733** (%95: 0,663–0,782), eşik 0,75. Bölümlemelerin %30'unda 0,75'i geçiyor; ortanca geçmiyor. Marmara'sız 0,710.

**Ne anlama geliyor**
- **Yanlılık düzeltmesi orman ve lojistikte AUC'yi pek değiştirmedi.** Aynı test hücrelerinde orman 0,723 → 0,733, lojistik 0,700 → 0,691. Farklar aralıkların çok içinde.
- **MaxEnt eşdeğeri düzeltmeyle belirgin kötüleşti** (aynı testte 0,727 → 0,582). *(Düzeltildi, sonradan; aşağıdaki duyarlılık A.)* İlk yazılan açıklama ("arka plan var noktalarına çok benzediği için") eksikti. Düşüşün büyük kısmı **birim dengesizliğinden**: var noktaları hücre başına bir kez sayılıyor, arka plan ise kayıt sayısı kadar. Çok kaydı olan sıcak hücreler arka planda ağır basıyor, varda tek nokta kalıyor; MaxEnt bu hücreleri "uygun değil" diye öğreniyor. İki taraf aynı birime getirilince AUC 0,67–0,74'e çıkıyor.
- **Marmara AUC'yi biraz şişiriyor:** onu çıkarınca bütün modellerde 0,02–0,04 düşüyor. Marmara soğuk ve kayıtsız; ayırması kolay.
- **TSS düşük** (en iyi 0,32): eğitimden seçilen eşikle test hücrelerinin ancak bir kısmı doğru sınıflanıyor. Ormanda eğitimdeki eşik iyimser olabilir (orman eğitim verisini iyi ezberler).
- Ana yöntemde yalnız 83 yokluk hücresi var; aralıklar bu yüzden geniş.
- *(Sonradan, duyarlılık B)* **İklim modeli, çabayı bilmekten pek daha iyi ayırt etmiyor.** Yalnız gözlem çabasıyla (hedef-grup kaydı) kurulan model aynı test hücrelerinde 0,718 alıyor; en iyi iklim modeli 0,733.

### Sonradan yapılan duyarlılıklar (A, B; H-5'in ilk sonucunu değiştirmez)
> Ana oturumdaki kontrolde (60 bölümleme) görüldü; burada aynı 200 bölümlemeyle yeniden ölçüldü. `python scripts/model.py --duyarlilik` (~20 saniye); sayılar `data/model_sonuclari.json` → `duyarlilik`, tekrarlar `data/model_ek_tekrarlar.csv`. H-5'in ilk sonucu (0,733, **tutmadı**) aynen kalır.

| Koşu (ana yöntem, aynı test hücreleri) | AUC | TSS |
|---|---|---|
| MaxEnt eşdeğeri, ilk tasarım (var hücre başına, arka plan 10.000 nokta) | 0,582 (0,470–0,674) | 0,215 (0,067–0,340) |
| A1: var hücre başına, arka plan da hedef-grup hücresi başına bir | 0,737 (0,655–0,790) | 0,315 (0,192–0,429) |
| A2: var kayıt başına, arka plan 10.000 nokta | 0,674 (0,561–0,748) | 0,310 (0,179–0,442) |
| B: yalnız çaba (log(1 + hedef-grup kaydı), lojistik) | 0,718 (0,670–0,758) | 0,391 (0,312–0,457) |
| B, Marmara'sız | 0,719 (0,656–0,758) | 0,403 (0,320–0,473) |
| *Karşılaştırma:* rastgele orman, ilk tasarım | 0,733 (0,663–0,782) | 0,322 (0,177–0,426) |

- **A:** MaxEnt'in düşüşü çoğunlukla birim dengesizliğinden. A1 en yüksek çıkıyor, ama A1'de arka plan artık çabayla ağırlıklı değil: hedef-grup düzeltmesinin asıl fikri (arka plan çaba kadar temsil edilir) kayboluyor. A2 iki tarafı da kayıt birimine getiriyor; bu standart hedef-grup yolu.
- **B:** Çaba yüksek olan hücrede aslan balığı kaydı da var (var hücrelerinde ortanca 22,5, yokluk hücrelerinde 5 hedef-grup kaydı). İklim modelleri bunun üstüne çok az ekliyor (orman +0,015 ortanca). TSS'de yalnız çaba daha bile iyi. Yani bugünkü AUC'nin büyük kısmı "nereye bakıldığı" bilgisiyle elde edilebiliyor.

### B planı (karar: **bekleniyor**, Yürütücü)
Taslağın B planı: "Model karmaşıklığı değil değişken seti gözden geçirilir; hedefe ulaşılamazsa sıcaklık eşiği bulgusu (Faz 4) ana sonuç olarak raporlanır." Seçenekler:
1. **H-5'i "tutmadı" diye raporla; Faz 4'ün sıcaklık eşiği ana sonuç olsun.** Model (rastgele orman, ana yöntem) senaryolarda (#20) betimleyici kullanılsın, "AUC 0,73" sınırlılığıyla.
   *Artı:* ön kayda sadık, ek iş yok, sonuç dürüst. *Eksi:* senaryo haritalarının güvenilirliği sınırlı kalır.
2. **Değişken setini yeni bir ön kayıtla bir kez gözden geçir** (ör. tuzluluk, klorofil ya da kıyı tipi), sonuç bu sonucun yanında ayrı raporlansın.
   *Artı:* taslağın B planı tam olarak bu. *Eksi:* yeni veri indirmesi ve 1–2 oturum; ikinci deneme "hedefi tutturana kadar denemek" kuşkusu doğurur, bu yüzden tek deneme ve önceden yazılı olmalı; hafta 7'yi sıkıştırır.
3. **Yanlılık düzeltmesinin MaxEnt'i neden kötüleştirdiğini duyarlılık olarak incele.** *(Sonradan yapıldı, duyarlılık A: sebep büyük ölçüde var ve arka planın farklı birimde sayılması; hedef-grup türlerinin seçimi değil.)*
   *Artı:* H2 (yanlılık) tartışmasına doğrudan katkı. *Eksi:* H-5 kararını değiştiremez.

Önerilen sıra: 1 (ana karar), istenirse 3 duyarlılık olarak. 2 yalnız Yürütücü ek süre ayırırsa.

**Karar (Yürütücü, 2026-12-28): seçenek 2** — "Yeni değişken dene". Yeni ön kayıtla yalnız **bir** deneme (§3). İlk sonuç (0,733, tutmadı) aynen kalır.

### Sınırlılıklar
- MaxEnt'in kendisi değil, eşdeğeri kullanıldı (ağırlıklı L1 lojistik; ceza sabit, ayar seçimi yok). Gerçek MaxEnt yazılımı farklı ceza seçer; sonuç biraz değişebilir.
- Aslan balığı kaydı olup hedef-grup kaydı olmayan 15 hücre MaxEnt'in arka planında yok.
- Değerlendirmedeki "0" hücreleri gerçek yokluk değil; "başka türler kaydedildi, aslan balığı kaydedilmedi" demek.
- *(Sonradan, #42)* **"%95 aralık" bir güven aralığı değil.** 200 bölümlemenin hepsi aynı 255 hücreyi kullanır; aralık yalnız "hangi bloklar birlikte test edildi" oynaklığını gösterir. Başka kıyılardan ya da başka yıllardan gelecek veride oynaklık daha büyük olur. Eşleştirilmiş farklarda da öyle: "lojistikte bölümlemelerin %98'inde iyileşti" aynı hücrelerde tutarlılık demek, yeni veride de iyileşeceğinin kanıtı değil.

## 3. İkinci deneme: yeni değişkenler (#18, B planı seçenek 2)

> Bu ön kayıt, yeni değişkenlerle **hiçbir AUC'ye bakılmadan** yazıldı ve ayrı bir commit olarak atılıp itildi. Yalnız **bir** deneme yapılır; sonuç ne olursa olsun üçüncü deneme yok. İlk denemenin sonucu (§2: 0,733, tutmadı) aynen kalır ve yan yana verilir.
> Önceden bilinenler: ilk denemenin bütün sonuçları ve §2'deki duyarlılıklar (A, B). Yeni değişkenler arasındaki korelasyon (model sonucu değil) değişkenler indirildikten sonra, model çalışmadan önce hesaplanır.

### Yeni değişkenler (en fazla 2)
1. **Yüzey tuzluluğu** (`tuzluluk`, PSU).
   - *Gerekçe:* Doğu Akdeniz'de tuzluluk güneydoğudan (Levant, en tuzlu) kuzeybatıya azalır. Kuzey Ege'ye ve Marmara'ya Karadeniz'in az tuzlu suyu girer; Nil'in ağzı da yerel olarak tuzluluğu düşürür. Kızıldeniz kökenli bir tür için tuzluluk, sıcaklıktan ayrı bir fizyolojik sınır olabilir.
   - *Kaynak:* NOAA NCEI World Ocean Atlas 2023 (WOA23), 2015–2022 on yılı (`B5C2`), yıllık ortalama (`s_an`), 0,25°, en üst derinlik düzeyi (0 m). Dosya `woa23_B5C2_s00_04.nc`, NCEI'nin açık dosya sunucusundan (giriş yok). Dosya 811 MB olduğu için repoya girmez; yalnız çalışma alanının (22–37°D, 30–41°K) yüzey kesiti `data/raw/tuzluluk.csv`'de saklanır.
   - *Dönem:* 2015–2022 (modelin 2016–2025 döneminin en yakın WOA on yılı).
2. **Klorofil-a** (`log_klorofil`, log10 mg m⁻³).
   - *Gerekçe:* Verimlilik ve su berraklığının göstergesi. Aslan balığı gözle avlanan bir resif yırtıcısı; Nil deltası gibi bulanık, besince zengin kıyılar ile berrak, besince fakir Levant ve Ege kıyıları ayrışır. Av bolluğu da verimlilikle ilişkili.
   - *Kaynak:* ESA Ocean Colour CCI v6.0, aylık, ~4 km (1/24°), NOAA PIFSC OceanWatch ERDDAP `esa-cci-chla-monthly-v6-0` (giriş yok; `02_sicaklik.py` ile aynı sunucu). Değer `chlor_a`.
   - *Dönem:* 2016-01 – 2025-12 (modelle aynı).
   - Pikselde önce her ayın log10'u, sonra 120 ayın (eksikler atlanarak) ortalaması alınır.

**Girmeyenler:** gözlem çabasının vekili olabilecek değişkenler (dalış merkezi, nüfus, limana ya da kente uzaklık) ve enlem, boylam, Levant'a uzaklık. Kd490 (bulanıklık) klorofille aynı uydu ölçümünden geldiği için alınmadı.

### Hücreye bağlama ve eksik hücreler
- **Bağlama:** her veri noktası (WOA ızgara noktası ya da klorofil pikseli) kayıtlar ve ETOPO ile **aynı kuralla** hücreye bağlanır: en yakın SST'li hücre merkezi, 0,3°'den yakınsa (`04_analiz.py`, `nearest_cell`). Hücre değeri = toplama alanındaki geçerli noktaların ortancası.
- **Eksik hücre:** toplama alanında geçerli nokta yoksa (WOA'nın kara maskesi ya da kıyıda bulut/kara karışması), değer **en yakın değerli kıyı ya da deniz hücresinin** değeridir (hücre merkezleri arasında). Kaç hücrenin böyle doldurulduğu ve en büyük uzaklık raporlanır. Bu kural sonuca bakılmadan sabit.

### Değişken seçimi
Aynı kural: aday listesi önem sırasıyla **kış minimumu, Ağustos ortalaması, log(1 + sığ nokta), tuzluluk, klorofil**. Bir aday, kendisinden önce gelip kalan **her** değişkenle 351 kıyı hücresinde |Spearman| < 0,7 ise kalır. İlk üç değişken ilk denemedekiyle aynı (zaten kalıyor). Tuzluluk kış sıcaklığıyla çok benzerse çıkar; bu durumda deneme klorofille yapılır. İkisi de çıkarsa deneme yapılamaz ve öyle raporlanır.

### Değerlendirme (ilk denemeyle aynı)
- 2°'lik bloklar, 5 bölüm, **200 rastgele bölümleme, tohum 0**; bölümlemeler ilk denemeyle **birebir aynı** (aynı tohum, aynı bloklar). Test hücreleri aynı (ana yöntem, 255 / Marmara'sız 251 hücre). Orman ve lojistik ayarları aynı; TSS eşiği eğitimden; ayar seçimi yok.
- **MaxEnt eşdeğerinde var kayıt başına** alınır (duyarlılık A2; arka planla aynı birim, standart hedef-grup yolu). Bu seçim, A2'nin ilk değişkenlerle 0,674 verdiği **görülerek** yapıldı. Daha yüksek çıkan A1 (0,737; arka plan hücre başına) **seçilmedi**: A1'de arka plan çabayla ağırlıklı değil, hedef-grup düzeltmesi kayboluyor.
- Yalnız ana yöntem (hedef-grup düzeltmesi), Marmara'lı ve Marmara'sız. Eski yöntem bu denemede yok.
- **Yan yana verilecekler:** ilk sonuç; ikinci sonuç; her modelde ikinci − ilk farkı **aynı bölümlemelerde eşleştirilmiş** (ortanca ve %95 aralık; ilk denemenin MaxEnt'i için hem ilk tasarımla hem A2 ile); yalnız çaba satırı (duyarlılık B); Marmara'sız hâl.

### Karar sayısı (değişmedi)
İkinci denemede, Marmara'lı ana veride, üç modelden AUC ortancası en yüksek olanın ortancası **≥ 0,75** ise "ikinci, önceden yazılmış denemede tuttu" yazılır; ilk deneme gizlenmez. Tutmazsa taslaktaki yol geçerli: **sıcaklık eşiği bulgusu (Faz 4) ana sonuç olur**.

### Sonuçlar (ön kayıt commit'i `ed3196d`'dan sonra ölçüldü, bir kez)
Ön kayıt bu sonuçlardan sonra **değiştirilmedi**. Komutlar: `python scripts/ek_degiskenler.py`, sonra `python scripts/model.py --ikinci` (~3,5 dakika). Sayılar `data/model_sonuclari.json` → `ikinci_deneme`; tekrarlar `data/model_ek_tekrarlar.csv` (`deneme = ikinci`).

**Değişkenlerin hazırlanması**
- *Tuzluluk:* 351 kıyı hücresinin 139'unda (%40) toplama alanında WOA noktası yok (WOA'nın 0,25°'lik ızgarası kıyıya kadar gelmiyor). Bu hücreler en yakın değerli hücreden dolduruldu, en uzak 55 km. Kıyı hücrelerinde değer aralığı 15,8 (Marmara) – 40,1 PSU.
- *Klorofil:* yalnız 1 hücre dolduruldu (22 km). Pikselde ortanca 120 ayın 120'si geçerli.
- *Seçim kuralı:* beş aday da kaldı. Tuzluluk–kış minimumu 0,68 (sınır 0,7'ye çok yakın), tuzluluk–Ağustos 0,23, klorofil–sığ nokta 0,52, klorofil–kış −0,50.
- **İkinci denemenin değişkenleri:** `kis_min`, `agustos_ort`, `log(1 + sig_nokta_50m)`, `tuzluluk`, `log_klorofil`.

**İki deneme yan yana** (ana yöntem, aynı 200 bölümleme ve aynı test hücreleri; AUC ortancası ve %95 aralık)

| Model | İlk deneme | İkinci deneme | Fark (ikinci − ilk, eşleştirilmiş) | İkincinin daha iyi olduğu bölümleme |
|---|---|---|---|---|
| MaxEnt eşdeğeri | 0,582 (0,470–0,674) | 0,610 (0,482–0,688) | +0,025 (−0,108 – +0,127) | %70 |
| *— ilk değişkenlerle A2'ye (var kayıt başına) karşı* | 0,674 (0,561–0,748) | 0,610 | −0,060 (−0,166 – +0,015) | %6 |
| **Rastgele orman** | 0,733 (0,663–0,782) | **0,762 (0,701–0,810)** | +0,029 (−0,016 – +0,071) | %92 |
| Lojistik regresyon | 0,691 (0,586–0,759) | 0,732 (0,650–0,787) | +0,038 (+0,001 – +0,087) | %98 |
| *Yalnız çaba (duyarlılık B)* | 0,718 (0,670–0,758) | — | orman, ikinci − yalnız çaba: +0,041 (−0,032 – +0,110) | %91 |

**Marmara'sız**

| Model | İlk deneme | İkinci deneme | Fark (eşleştirilmiş) |
|---|---|---|---|
| MaxEnt eşdeğeri | 0,544 (0,422–0,621) | 0,629 (0,509–0,713) | +0,087 (−0,013 – +0,192) |
| Rastgele orman | 0,710 (0,615–0,768) | 0,742 (0,645–0,788) | +0,029 (−0,018 – +0,079) |
| Lojistik regresyon | 0,665 (0,564–0,747) | 0,721 (0,602–0,784) | +0,044 (+0,010 – +0,101) |
| *Yalnız çaba* | 0,719 (0,656–0,758) | — | orman, ikinci − yalnız çaba: +0,021 (−0,095 – +0,107) |

TSS (ikinci deneme, Marmara'lı): MaxEnt 0,285, orman 0,390, lojistik 0,341. Ayrıntı JSON'da.

**H-5: ikinci, önceden yazılmış denemede tuttu.** En iyi model rastgele orman; AUC ortancası **0,762** (%95: 0,701–0,810) ≥ 0,75. İlk deneme **tutmamıştı** (0,733); iki sonuç birlikte raporlanır.

**Abartmadan ne anlama geliyor**
- **Hedef sınırda ve tek sayıya bağlı.** Orman 200 bölümlemenin %69'unda 0,75'i geçiyor; aralığın alt ucu 0,70. **Marmara'sız 0,742, yani eşiğin altında** (bölümlemelerin %38'inde geçiyor). Ön kayıttaki karar sayısı Marmara'lı olduğu için H-5 tuttu, ama Marmara'nın kolay ayrılan soğuk hücreleri bu sonucun bir kısmını taşıyor.
- **İki denemeden en iyisini seçme payı var.** İkinci deneme Yürütücü kararıyla ve önceden yazılmış olarak yapıldı. Yine de "ilk tutmadı, ikinci denendi" sırası, tek bir denemeden daha zayıf kanıttır.
- **Yeni değişkenler orman ve lojistiği az ama tutarlı biçimde iyileştirdi** (+0,03–0,04; lojistikte bölümlemelerin %98'inde). Hangi değişkenin katkı verdiği ayrıca ölçülmedi. Tuzluluk kıyı hücrelerinin %40'ında komşu hücreden gelen kaba bir değer, kış sıcaklığıyla da 0,68 benziyor.
- **Çabaya göre kazanç küçük.** Yalnız gözlem çabasını bilen model 0,718. En iyi iklim modeli bunun ortancada 0,041 üstünde, ama bölümlemelerin %9'unda altında. Marmara'sız fark +0,021 ve bölümlemelerin %31'inde altında. Yani model "nereye bakıldığını" bilmekten ancak biraz daha iyi ayırt ediyor.
- **MaxEnt eşdeğeri** ön kayıttaki biçimiyle (var kayıt başına) ilk değişkenlerle 0,674 almıştı; yeni değişkenlerle 0,610'a düştü. Kayıt başına varda çok kaydı olan birkaç hücre ağır basıyor; yeni değişkenler bunu düzeltmedi.

**Taslağa göre durum.** H-5 ikinci denemede tuttu. Taslağın "tutmazsa sıcaklık eşiği ana sonuç" yolu bu yüzden zorunlu değil. Ama yukarıdaki üç çekince (sınırda değer, Marmara'sız tutmaması, çabaya göre küçük kazanç) raporda sonuçla birlikte verilmeli.

## 4. Yokluk ziyaretleriyle betimleyici karşılaştırma (#19)

> **Doğrulama ya da test değildir.** 9 ziyaret 3 yerde ve **3 ayrı hücrede**; bu kadar az nokta modelin doğruluğunu ölçmeye yetmez. P değeri ve AUC hesaplanmadı. Sonuç yalnız betimleyicidir.

**Yol.** Model: ikinci denemenin rastgele ormanı (§3; ana yöntem, Marmara'lı, 5 değişken; ayarlar aynı, yeniden değerlendirme yok). Bir hücrenin **uygunluğu**, o hücrenin bloğu eğitim dışındayken ormanın verdiği tahmindir; aynı 200 rastgele blok bölümlemesinde (tohum 0) ortancası alınır. Ziyaret hücreleri ve 2016–2025'te aslan balığı kaydı olan 172 kıyı hücresi **aynı yolla** hesaplandı. Böylece hiçbir hücre, kendisini görmüş bir modelden tahmin almaz. Betik `scripts/yokluk.py` (~1,5 dakika); çıktılar `data/yokluk_uygunluk.csv`, `data/uygunluk_hucre.csv`, `sekiller/7_yokluk.png`.

| Yer (ClimateFish adı) | Tarih | Hücre (°K, °D) | Uygunluk | Kayıtlı hücreler arasında yüzdelik | Hücrede aslan balığı kaydı (ilk yıl) | Ziyaretten sonra kayıt |
|---|---|---|---|---|---|---|
| Halkidiki, Kakia Skala | 2011-11-20 | 40,025 / 23,775 | 0,224 | 1,7 | 4 (2021) | 4 |
| Halkidiki, Xenia | 2011-11-28 | aynı | 0,224 | 1,7 | aynı | aynı |
| Halkidiki, Dokos | 2011-12-02 | aynı | 0,224 | 1,7 | aynı | aynı |
| Kea / Makronisos A | 2015-11-10 | 37,775 / 24,275 | 0,473 | 5,8 | 1 (2020) | 1 |
| Kea / Makronisos B | 2015-11-11 | aynı | 0,473 | 5,8 | aynı | aynı |
| Kea / Makronisos C | 2015-11-11 | aynı | 0,473 | 5,8 | aynı | aynı |
| Kıbrıs, W Cavo Greco | 2021-06-05 | 35,025 / 34,025 | 0,921 | 86,0 | 195 (2014) | 36 |
| Kıbrıs, E Cavo Greco | 2021-06-05 | aynı | 0,921 | 86,0 | aynı | aynı |
| Kıbrıs, Konnos Beach | 2021-06-10 | aynı | 0,921 | 86,0 | aynı | aynı |

Kayıtlı 172 hücrenin uygunluğu: 5. yüzdelik 0,469, çeyrekler 0,700 / 0,804 / 0,884, 95. yüzdelik 0,946 (`sekiller/7_yokluk.png`).

**Ne söylenebilir**
- Halkidiki (2011) ve Kea / Makronisos (2015) hücreleri, kayıtlı hücrelerin en düşük %2'si ve %6'sı arasında: model buraları kayıtlı hücrelerin hemen hepsinden daha az uygun görüyor.
- Kıbrıs, Cavo Greco hücresi kayıtlı hücrelerin üst %14'ünde. Burada türün 2014'ten beri 195 kaydı var. 2021 ziyaretlerinde tür sayılmamış, ama bu ziyaretler yalnız 1–3 m derinlikte.

**Ne söylenemez**
- **Zaman uyuşmuyor.** Halkidiki (2011) ve Kea (2015) ziyaretleri modelin 2016–2025 döneminden önce. İki hücrede de aslan balığı sonradan kaydedildi (Halkidiki 2021, Kea 2020). Tür o yıllarda oraya henüz varmamış olabilir. Yani bu "yokluk", "uygun değil" değil "henüz gelmemiş" olabilir. Modelin düşük uygunluğu da aynı geç gelişi yansıtıyor olabilir.
- **Model hücreleri doğru ya da yanlış sınıfladı denemez.** 3 hücre bir doğrulama değildir. İki düşük hücrede tür sonradan görüldüğü için "model haklı çıktı" da denemez.
- **Derin sulardaki kayıtsızlık yokluk sayılmaz.**

**Derinlik (kaynaktan).** GBIF'teki ClimateFish kayıtlarının `depth` ± `depthAccuracy` alanları (GBIF occurrence API, erişim 2026-12-28). Yunan yerlerinde (Halkidiki, Kea/Makronisos) her ziyarette dört bant sayılmış: 1–3, 5–10, 11–20 ve 21–30 m. Kıbrıs'ta yalnız 1–3 m. Kaynak: ClimateFish: A database to track the abundance of selected coastal fish species as candidate indicators of climate change. Flanders Marine Institute, 2022. Sampling event dataset, https://doi.org/10.15468/wphfqt (CC BY 4.0). 30 m'den derin sular sayılmadı; oralar için bu ziyaretler bir şey söylemez.

## 5. Isınma senaryoları: +0,5 ve +1,0 °C (#20, #22; H-6)

> Bu tasarım **hiçbir senaryo sonucuna bakılmadan** yazıldı, ayrı bir commit olarak atıldı ve sonuçlar hesaplanmadan önce GitHub'a itildi. Sonuç ne çıkarsa çıksın tasarım değiştirilmez; sonuçlar aşağıya sonradan eklenir.
> Önceden bilinenler: §2–§4'ün bütün sonuçları, ve bugünkü iklimde kıyı hücrelerinin blok dışı uygunluğu (`data/uygunluk_hucre.csv`, §4). Isınmış iklimde hiçbir tahmin yapılmadı.

### Model (yeni deneme değil)
- **İkinci denemenin rastgele ormanı** (§3): ana yöntem (hedef-grup düzeltmesi), Marmara'lı veri, 5 değişken (`kis_min`, `agustos_ort`, `log(1 + sig_nokta_50m)`, `tuzluluk`, `log_klorofil`), 300 ağaç, yaprakta en az 5 hücre, tohum 0. Yeni değişken, yeni ayar, yeni model **yok**. Model her zaman **bugünkü** iklimle eğitilir; yalnız tahmin edilen hücrelerin değişkenleri ısıtılır.
- **Tek model değil, blok dışı tahmin** (§4 ile aynı yol). Tüm veriyle kurulan tek orman, eğitimde gördüğü hücreleri ezberler: kayıtlı hücrelere yüksek, kayıtsız ama bakılmış hücrelere düşük puan verir ve bu hücrelerin ısınmayla "uygun hale gelmesi" yapay olarak zorlaşır. Bu yüzden her kıyı hücresi, **kendi bloğunu görmemiş** modelden tahmin alır: §2–§4'teki 200 rastgele blok bölümlemesi (2°'lik bloklar, 5 bölüm, tohum 0, aynı dizi). Her bölümlemede her bölüm için bir orman kurulur; o bölümdeki 351 kıyı hücresinin hepsi (çabası bilinmeyen 96 hücre dahil) bugün, +0,5 ve +1,0 °C iklimiyle tahmin edilir. Eğitimde iki sınıf yoksa bölüm atlanır (§4'te hiç atlanmadı).
- **Harita değeri:** hücrenin 200 bölümlemedeki tahminlerinin ortancası (bugün için `uygunluk_hucre.csv` ile aynı sayı olmalı; değilse hata sayılır).

### "Uygun" eşiği
- Her bölümleme ve bölümde eşik, **yalnız eğitim hücrelerinde TSS'yi en büyük yapan değer** (`tss_esigi`; §2'deki TSS'nin ölçüldüğü eşik). Eşik bugünkü iklimle eğitimden seçilir ve senaryolarda **değişmez**.
- Bir hücre o bölümlemede "uygun" = tahmini ≥ o bölümün eşiği. Hücre **uygun** = 200 bölümlemenin en az yarısında uygun. **Yeni uygun** = senaryoda uygun, bugün uygun değil. Ters yön (**uygunluğunu kaybeden**) de raporlanır.
- *Gerekçe:* 0,5 gibi sabit bir sayı ormanın puan ölçeğinde bir anlam taşımıyor (eğitimde var/yokluk oranı 172/83); TSS eşiği hem duyarlılığı hem özgüllüğü gözetir ve modelin değerlendirmede kullanılan eşiğiyle aynı. *Çekince:* eşik eğitim hücrelerindeki tahminden seçiliyor ve orman eğitimini iyi ezberliyor; eşik bu yüzden iyimser (yüksek) olabilir, "uygun" alanı küçültür. Bu da alt sınır yönünde.

### Isınma nasıl uygulanır
- `data/raw/sst.csv`'deki **aylık** seriye, 2016–2025'in her ayına ve her hücreye **+0,5** ya da **+1,0 °C** eklenir (taslak Faz 5'in "delta" yolu). Türetilen değişkenler bu ısınmış aylık seriden `05_degiskenler.py`'nin aynı işlevleriyle (`kis_minimumu`, `agustos_ortalamasi`) **yeniden hesaplanır**, sonra `model.py`'deki gibi 2016–2025 ortalaması alınır. Düz bir kaymada kış minimumu ve Ağustos ortalaması tam Δ kadar artar; bu bir testle denetlenir. 16 °C üstü ay sayısı gibi değişkenler modelde yok (§2'de elendi), hesaplanmaz.
- **Sabit tutulanlar:** sığ alan (`log(1 + sig_nokta_50m)`), tuzluluk, klorofil ve gözlem çabası (hedef-grup kayıtları; modelin eğitim tablosu değişmez). *Sınırlılık:* ısınmayla tuzluluk ve verimlilik de değişir (tuzluluk kış sıcaklığıyla ρ 0,68); onları sabit tutmak senaryoyu "yalnız sıcaklık değişirse" sorusuna indirger.

### Eğitim aralığının dışı
- Orman, eğitimde gördüğü en yüksek değerin üstünde tahminini **değiştirmez** (düz uzatır). En sıcak hücreler ısındıkça "değişmez" görünür.
- **Raporlanacak:** her senaryoda ısınmış `kis_min` ya da `agustos_ort`'u, 255 model hücresinin bugünkü en büyük değerini aşan Türkiye kıyı hücresi sayısı (ve bütün kıyı hücrelerinde).
- **Yan sonuç (karşılaştırma, ana sonuç değil):** ikinci denemenin **lojistik regresyonu** (§3, aynı 5 değişken, aynı ayarlar) aynı yolla (aynı bölümlemeler, aynı eşik kuralı, aynı km hesabı). Lojistik aralık dışında da eğilimini sürdürür; iki model ayrışırsa bu yazılır. Hangisinin "doğru" olduğu söylenmez.

### Türkiye kıyı hücreleri ve kıyı uzunluğu
- **Kıyı hücresi:** depodaki ana tanım (#89; `04_analiz.coastal_cells`): karaya ≤ 25 km ve toplama alanında en az bir 0–50 m ETOPO noktası; 351 hücre.
- **Türkiye kara pikseli:** kara maskesi (`data/kara_maskesi.npz`, 0,05°). Maskenin ana kara parçasında 35,92°K'nin kuzeyi ve 26,05°D'nin doğusu (Suriye sınırı ve Meriç ağzı), ayrıca maskede ayrı parça olarak görünen Türk kara parçaları: Gökçeada, Gelibolu Yarımadası'nın güneyi, Cunda (Alibey), Karaburun ucu, Datça'nın iki parçası ve İstanbul'un 41°K'ye değen iki parçası (her biri içindeki bir noktayla tanımlanır). Yunan adaları (Midilli, Sakız, Sisam, İstanköy, Rodos vb.) Türkiye sayılmaz. Bozcaada ve Marmara adaları maskede görünmüyor (0,05°'den küçük); onların kıyısı ölçülmez.
- **Türkiye kıyı hücresi:** en yakın kara pikseli (`coast_distance_km`'deki aynı arama) Türkiye kara pikseli olan kıyı hücresi. Adalarla anakara arasındaki boğazlarda (ör. Ayvalık–Midilli) hücre hangi kıyıya yakınsa o ülkeye gider.
- **Kıyı uzunluğu (km):** maskede bir Türkiye kara pikseliyle bir deniz pikseli arasındaki her kenar bir kıyı parçasıdır; uzunluğu kenarın kendisi (doğu–batı komşulukta 0,05° enlem = 5,55 km; kuzey–güney komşulukta 0,05° boylam × cos(enlem) × 111 km). Her parça, ortasına en yakın **Türkiye kıyı hücresine** bağlanır (`nearest_cell`'deki 0,3° sınırıyla; uzak kalanlar sayılır, raporlanır). Hücrenin kıyı uzunluğu = bağlanan parçaların toplamı.
- *Izgara çözünürlüğü:* kıyı uzunluğu ölçen ızgaraya bağlıdır (ince ızgara daha uzun kıyı ölçer; merdiven biçimli kenar eğik kıyıyı uzatır). Bu yüzden km sayıları **bu 0,05°'lik maskeye göre** verilir ve resmi kıyı uzunluklarıyla karşılaştırılmaz. Etkiyi göstermek için toplam Türkiye kıyısı ayrıca maske 0,10°'ye kabalaştırılarak (2 × 2 pikselin çoğunluğu) ölçülür. Çözünürlükten daha az etkilenen **Türkiye kıyısının yüzdesi** de her sonuçla birlikte verilir.
- **Uygun alan (km²):** uygun Türkiye kıyı hücrelerinin 0,25°'lik karesindeki deniz piksellerinin alanı (piksel alanı = 5,55 km × 5,55 km × cos(enlem)).

### Belirsizlik: mekânsal blok bootstrap
- **Yeniden örneklenen:** model hücrelerinin (255) 2°'lik blokları (29 blok), **geri koyarak**; bir blok iki kez çekilirse hücreleri eğitimde iki kez yer alır. Her bootstrap tekrarında yeni bir rastgele blok bölümlemesi çekilir; her bölüm için orman (ve lojistik) bootstrap örneğinin o bölüm dışındaki hücreleriyle kurulur, eşik aynı kuralla bu eğitimden seçilir; o bölümdeki 351 kıyı hücresi üç iklimde tahmin edilir. Böylece GA hem "hangi kıyılardan veri geldi" hem "hangi bloklar birlikte sınandı" oynaklığını taşır.
- **200 tekrar, tohum 0** (`np.random.default_rng(0)`; sıra: önce blok çekimi, sonra bölümleme). Bir bölümün eğitiminde iki sınıf yoksa o tekrar atılır ve sayısı raporlanır.
- Her tekrarda: uygun kıyı km (bugün, +0,5, +1,0), yeni uygun km ve kaybedilen km, uygun alan. **%95 GA = 200 tekrarın 2,5–97,5 yüzdeliği.** Nokta tahmini yukarıdaki çoğunluk haritasından; GA ayrı hesaplandığı için nokta tahmini GA'nın ortasında olmayabilir, öyle olursa yazılır.
- *Çekince:* GA yalnız bu hücrelerden ve bu modelden gelen oynaklığı gösterir; iklim projeksiyonunun, tuzluluğun ve denge varsayımının belirsizliğini içermez.

### Yan sonuçlar
1. **Yalnız kış eşiği:** model olmadan, ısınmış 2016–2025 kış minimumu ortalaması **≥ 17,21 °C** olan Türkiye kıyı hücreleri (Faz 4, `olcut_karsilastirma.json`; bu eşik dayanma sınırı değil). Aynı km ve km² hesabı; eşiğin aralığı (16,80 ve 17,94 °C) ile de verilir. Bootstrap yok (model yok).
2. **Marmara'lı / Marmara'sız:** her km ve km² sonucu (ana, lojistik, eşik) ayrıca Marmara hücreleri (`olcutler.MARMARA`) çıkarılarak verilir. Model aynı (Marmara'lı veriyle eğitilmiş); yalnız sayım Marmara'sız yapılır.

### Sonuçların okunuşu (önceden yazıldı)
- Sonuçlar **alt sınır**dır: tür hâlâ yayılıyor (denge varsayımı); model "henüz ulaşılmamış" kıyıyı "uygun değil" diye öğrenmiş olabilir. TSS eşiğinin iyimserliği de aynı yönde.
- Model zayıf: AUC 0,762 (eşik çevresinde), Marmara'sız 0,742, yalnız çaba 0,718. Senaryo haritası "nereye bakıldığı" bilgisini de taşıyor olabilir.
- Sonuç küçük, sıfır ya da belirsiz çıkarsa olduğu gibi yazılır.
- Çıktılar: `scripts/senaryo.py`; `data/senaryo_hucre.csv`, `data/senaryo_tekrarlar.csv`, `data/senaryo_sonuclari.json`; `sekiller/8_senaryo_05.png`, `sekiller/9_senaryo_10.png`.

### Sonuçlar (tasarım commit'i `b178c5b` itildikten sonra ölçüldü)
Tasarım bu sonuçlardan sonra **değiştirilmedi**. Komut: `python scripts/senaryo.py` (~4 dakika, 4 paralel iş). Sayılar `data/senaryo_sonuclari.json`; hücreler `data/senaryo_hucre.csv`; tekrarlar `data/senaryo_tekrarlar.csv`; haritalar `sekiller/8_senaryo_05.png`, `sekiller/9_senaryo_10.png`. Denetimler: yeniden hesaplanan bugünkü değişkenler `model.py`'ninkiyle aynı; ısınmış kış minimumu ve Ağustos ortalaması tam +Δ; bugünkü orman uygunluğu `uygunluk_hucre.csv` ile aynı (§4). Bootstrap'te atılan tekrar yok (200/200).

**Türkiye kıyısı (bu maskeyle).** 83 kıyı hücresi (15'i Marmara). Kıyı 0,05°'lik maskede **3.522 km** (Marmara 581, Marmara'sız 2.941); maske 0,10°'ye kabalaşınca 3.159 km (%10 kısa): km sayıları ızgaraya bağlı, yüzdeler daha sağlam. 138 km kıyı (lagün ve körfez içleri) 0,3° içinde Türkiye kıyı hücresi olmadığı için sayılmadı. Hücrelerin deniz alanı 42.391 km².

**Ana sonuç: rastgele orman** (Türkiye; parantez %95 GA, mekânsal blok bootstrap)

| | Bugün | +0,5 °C | +1,0 °C |
|---|---|---|---|
| Uygun kıyı (km) | 1.832 (1.351–2.430) | 1.979 (1.228–2.526) | 2.108 (1.209–2.526) |
| Türkiye kıyısının yüzdesi | %52 (38–69) | %56 (35–72) | %60 (34–72) |
| Uygun hücre | 45 | 48 | 49 |
| Uygun alan (km²) | 23.207 (16.894–29.567) | 24.838 (15.218–30.137) | 25.320 (13.605–30.496) |
| **Yeni uygun kıyı (km)** | — | **147 (0–391)**, 3 hücre | **276 (0–475)**, 4 hücre |
| Yeni uygun alan (km²) | — | 1.631 (0–3.805) | 2.113 (0–4.428) |
| Uygunluğunu kaybeden (km) | — | 0 (0–526) | 0 (0–662) |

- **Yeni uygun hale gelen yerler:** hepsi İzmir'in kuzeyinde, 38,5–39,0°K, 26,3–26,8°D: Karaburun'un batısı (Sakız Boğazı), Foça, Dikili–Çandarlı; +1,0 °C'de Mordoğan–İzmir Körfezi girişi de eklenir. Bu 4 hücrenin **2'sinde aslan balığı 2016–2025'te zaten kayıtlı**: model buraları bugün eşiğin altında görüyor, yani "yeni uygun" kısmen modelin bugünü eksik tahmin etmesi.
- **Marmara:** 15 hücrenin hiçbiri ne bugün ne senaryolarda uygun. Marmara'sız sayımda km'ler aynı; Marmara'sız Türkiye kıyısının bugün %62'si, +0,5'te %67'si, +1,0'da %72'si uygun.
- **Belirsiz:** yeni uygun kıyının GA'sı iki senaryoda da **0'dan başlıyor**; senaryo km'lerinin GA'ları bugününkiyle büyük ölçüde örtüşüyor. Yani "ısınmayla uygun kıyı artar" bu veriyle **gösterilemiyor**; nokta tahmini küçük bir artış (+147 / +276 km), ama sıfır da GA içinde.
- **Net değişim (sonradan eklendi):** "yeni uygun" km tanımı gereği eksiye düşemez; kaybedilen kıyıyı da sayan net fark (senaryo − bugün, aynı bootstrap tekrarında; `senaryo_tekrarlar.csv`) +0,5 °C'de ortanca +77 km (−405 – +358), +1,0 °C'de +102 km (−424 – +385). Uygun kıyı tekrarların %68'inde ve %72'sinde artıyor. Artışın belirsiz olduğu burada daha açık görülüyor.

**Eğitim aralığının dışı.** 255 model hücresinin bugünkü en büyüğü: kış minimumu 17,87 °C, Ağustos 30,15 °C. Türkiye'nin 83 hücresinden **+0,5'te 25'i** (kış 18, Ağustos 9), **+1,0'da 41'i** (yarısı; kış 41, Ağustos 25) bu aralığın dışında; bütün kıyıda 58 ve 143 / 351. Bu hücrelerde orman tahminini sıcaklıkla değiştiremez; sonuç bu yüzden de alt sınır yönünde. Bu hücreler Türkiye'nin en sıcak kıyıları (Akdeniz ve Güneybatı Ege, 36,0–36,8°K); çoğu bugün de uygun (+0,5'te 25'in 17'si, +1,0'da 41'in 33'ü).

**Yan sonuç 1: lojistik regresyon** (aynı yol): bugün 2.491 km (1.275–2.626), 59 hücre (%71); +0,5 ve +1,0'da 2.574 km, 60 hücre; **yeni uygun 83 km, 1 hücre** (GA 0–325 ve 0–531); kayıp 0. Lojistik aralık dışında eğilimini sürdürse de yeni uygun kıyı ormandan **az**: lojistik Marmara dışındaki kıyının çoğunu (%85) zaten bugün uygun buluyor, artacak yer kalmıyor. İki model ayrışıyor; "bugün ne kadar uygun" sorusunun cevabı modele çok bağlı (1.832 / 2.491 km).

**Yan sonuç 2: yalnız kış eşiği** (model yok; 2016–2025 kış minimumu ortalaması ≥ eşik)

| Eşik | Bugün | +0,5 °C | +1,0 °C | Yeni (+0,5 / +1,0) |
|---|---|---|---|---|
| **17,21 °C** | 1.054 km (30 hücre) | 1.556 (41) | 1.889 (48) | **502 / 835 km** |
| 16,80 °C (aralığın alt ucu) | 1.556 (41) | 1.696 (44) | 2.054 (51) | 141 / 498 |
| 17,94 °C (üst ucu) | 0 | 484 (14) | 1.556 (41) | 484 / 1.556 |

Marmara'da hiçbir hücre eşiğe ulaşmıyor; Marmara'sız sayım aynı. Eşik sıcaklığı tek başına modelden **çok daha büyük** bir genişleme veriyor ve sonuç eşiğin nereye konduğuna çok duyarlı (bugün 0–1.556 km). 17,21 °C bir dayanma sınırı değil (Faz 4); bu satır karşılaştırma içindir.

**Abartmadan ne anlama geliyor**
- Ana model (orman) Türkiye kıyısının bugün yaklaşık yarısını uygun buluyor; +0,5 ve +1,0 °C'de nokta tahmini 147 ve 276 km'lik (kıyının %4 ve %8'i) bir eklenme, hep İzmir'in kuzeyindeki Ege kıyısında. Ama GA sıfırı içeriyor: bu artış **belirsiz**.
- Bu sayılar **alt sınır**: (1) tür hâlâ yayılıyor, model "henüz ulaşılmamış" kıyıyı "uygun değil" diye öğrenmiş olabilir (denge varsayımı; yeni uygun 4 hücrenin 2'sinde tür zaten var); (2) Türkiye hücrelerinin yarısı +1,0'da eğitim aralığının dışında, orman orada tahminini değiştirmiyor; (3) TSS eşiği eğitimden ve iyimser.
- **Model zayıf:** AUC 0,762 (H-5 eşik çevresinde), Marmara'sız 0,742, yalnız gözlem çabası 0,718. Haritadaki uygunluk "nereye bakıldığı" bilgisini de taşıyor olabilir. Lojistik ile ormanın bugünkü km'si 660 km farklı.
- Tuzluluk, klorofil ve sığ alan sabit tutuldu; delta yöntemi bir iklim projeksiyonu değil. GA yalnız veri ve model oynaklığını içerir.
- Kıyı km'leri 0,05°'lik kara maskesine göre; resmi kıyı uzunluklarıyla karşılaştırılmamalı (yüzdeler daha sağlam).

## 6. H2 testi: literatür hücreleri (#21)

> Bu tasarım **H2 testinin hiçbir sonucuna bakılmadan** yazıldı, ayrı bir commit olarak atıldı ve sonuçlar hesaplanmadan önce GitHub'a itildi. Sonuç ne çıkarsa çıksın tasarım değiştirilmez; sonuçlar aşağıya sonradan eklenir.
> Önceden bilinenler: §2–§5'in bütün sonuçları (literatür kayıtları **dahil** kurulmuş modellerle), #42'nin sayımı (Y1) ve aşağıdaki hücre sayıları (model sonucu değil). Literatürsüz modelle hiçbir tahmin yapılmadı.

**H2 (taslak):** Türkiye kıyılarındaki düşük kayıt yoğunluğu türün azlığından değil, örnekleme çabasının azlığından kaynaklanır. **Soru:** veri tabanlarının bilmediği Türkiye literatür kayıtlarının düştüğü kıyı hücrelerini, yalnız GBIF ve OBIS'ten öğrenmiş model öteki Türkiye kıyı hücrelerinden daha uygun buluyor mu? (Taslak Faz 5, "H2 testi (tek tanım)" 1–4.)

### Model (yeni deneme değil)
- **Yalnız GBIF ve OBIS kayıtları.** `temiz_kayitlar.csv`'deki bütün `LITERATUR` kayıtları (35; 2016–2025'te 23) `var`'ın hesabından çıkar. Veri tabanında eşi olan literatür kayıtlarının (`veritabaninda_esi = True`) zaten GBIF/OBIS'te karşılığı var; çıkarmak o hücrelerde bir şey kaybettirmez. Kayıt süzgeci (`filter_records`), hücreye bağlama ve dönem (2016–2025) `arka_plan.py` ile aynı; yalnız kaynak süzülür. Hedef-grup çabası (`hedef_grup_kayit`) ve arka plan değişmez (hepsi GBIF/OBIS).
- Bunun sonucu: literatür kaydından başka kaydı olmayan hücrede `var = 0` olur (hedef-grup kaydı varsa "bakıldı, kaydedilmedi"); hedef-grup kaydı da yoksa hücre model hücresi olmaktan çıkar. Model hücresi ve var sayıları sonuçta yazılır.
- **Düzeltilmiş model (ana):** ikinci denemenin rastgele ormanı (§3): hedef-grup yokluğu, 5 değişken (`kis_min`, `agustos_ort`, `log(1 + sig_nokta_50m)`, `tuzluluk`, `log_klorofil`), 300 ağaç, yaprakta en az 5 hücre, tohum 0, Marmara'lı eğitim. Değişken, ayar ve model **yok**; yalnız `var` literatürsüz.
- **Düzeltilmemiş model (yan yana):** `model.py`'deki **eski** yöntem: 351 kıyı hücresinin hepsi; `var = 1`, öteki bütün kıyı hücreleri `0` (rastgele arka plan). Aynı orman, aynı 5 değişken, aynı literatürsüz `var`.
- **H-5 yeniden değerlendirilmez;** literatürsüz modelin AUC'si hesaplanmaz. Bu bir model denemesi değil, H2 için bir ölçüm.

### Puan: blok dışı tahmin (§4, §5 ile aynı yol)
- Her kıyı hücresinin puanı, **kendi bloğunu görmemiş** modelin tahminidir: 2°'lik bloklar, 5 bölüm, §2–§5'teki **200 rastgele bölümleme** (tohum 0, aynı dizi). Her bölümde model o bölüm dışındaki eğitim hücreleriyle kurulur, o bölümdeki 351 hücrenin hepsi tahmin edilir; eğitimde iki sınıf yoksa bölüm atlanır (sayısı yazılır). Puan = 200 tahminin **ortancası**. Düzeltilmemiş modelde eğitim hücreleri o bölüm dışındaki bütün kıyı hücreleridir.
- **Denetim:** aynı kod literatür **dahil** çalıştırıldığında düzeltilmiş modelin puanı `data/uygunluk_hucre.csv` ile aynı çıkmalı; değilse hata sayılır.

### Hücreler
- **Türkiye kıyı hücresi:** §5'teki tanım (`senaryo.turkiye_kiyi_hucreleri`): 83 hücre, 15'i Marmara (`olcutler.MARMARA`).
- **Literatür hücresi:** 2016–2025'te, `filter_records`'tan geçen, `kaynak = LITERATUR` ve `veritabaninda_esi = False` olan en az bir kaydın düştüğü Türkiye kıyı hücresi. Sayım (model sonucu değil): bu tanımdaki 19 kaydın 18'i kıyı hücrelerine düşüyor, **10 hücre, hepsi Türkiye'de**, hiçbiri Marmara'da (Kıbrıs'taki 2 hücrenin kaydı 2016'dan önce).
  - **Bağımsız literatür hücresi:** bunlardan 2016–2025'te **hiç GBIF/OBIS aslan balığı kaydı olmayanlar: 5 hücre** (36,025/33,525; 37,275/27,275; 37,275/27,525; 38,025/26,525; 39,275/26,525). Öteki 5 hücrede tür veri tabanlarında zaten kayıtlı; oradaki literatür kaydı "veri tabanlarının bilmediği yer" kanıtı değil.
- **Karşılaştırma grubu:** öteki Türkiye kıyı hücreleri = literatür hücresi olmayan 73 hücre (Marmara'sız 58). Çabası bilinmeyen ve aslan balığı kaydı olan hücreler dahil; iki literatür kümesinde de grup aynı.
- *Taslakla fark:* taslak, literatür kaydını kayıt düzeyinde tanımlıyor ("veri tabanlarında bulunmayan"), hücre düzeyindeki örtüşmeyi söylemiyor. Bu tasarım iki kümeyi de veriyor; **ana küme bağımsız olanlar** (aşağıda).

### Test
- **Tek yönlü Mann–Whitney U** (`scipy.stats.mannwhitneyu`, `alternative="greater"`, öteki ayarlar scipy varsayılanı), hücre düzeyinde: literatür hücrelerinin puanı karşılaştırma grubununkinden büyük mü. **Ölçüt p < 0,05.**
- **Etki büyüklüğü:** AUC = U / (n₁·n₂) (rastgele bir literatür hücresinin rastgele bir karşılaştırma hücresinden yüksek puan alma olasılığı; 0,5 = fark yok) ve **ortanca farkı** (literatür − karşılaştırma). Ayrıca her literatür hücresinin puanı ve karşılaştırma grubundaki yüzdelik sırası tabloda.
- **Sekiz satır:** 2 model (düzeltilmiş / düzeltilmemiş) × 2 literatür kümesi (bağımsız 5 / tümü 10) × Marmara'lı / Marmara'sız karşılaştırma. Model her satırda aynı (Marmara'lı eğitim, §5 gibi); Marmara'sızda yalnız Marmara hücreleri karşılaştırmadan çıkar.
- **ANA satır (önceden):** düzeltilmiş model, **bağımsız literatür hücreleri (5)**, **Marmara'sız** karşılaştırma (58).
  - *Neden bağımsız:* taslağın istediği "bağımsız kanıt"; GBIF/OBIS kaydı olan hücreyi yüksek bulmak modelin her zamanki işi.
  - *Neden Marmara'sız:* Marmara'nın 15 soğuk hücresi karşılaştırma grubunun puanını aşağı çeker; Marmara'lı karşılaştırma "sıcak kıyı soğuk kıyıdan uygun" farkını H2 diye sayıp sonucu şişirebilir. Marmara'lı sonuç yan sonuç.

### Karar ve okuma (önceden yazıldı)
- **H2 desteklendi:** ANA satırda p < 0,05. **Desteklenmedi:** ANA satırda p ≥ 0,05 (taslağın ölçütü). Bu tek cümle ANA satırdan kurulur; öteki yedi satır yorumu sınırlar, kararı değiştirmez.
- **Sonuç baştan "betimleyici"dir** (taslak madde 4): bağımsız küme 5, tümü 10 hücre. 5 hücreyle test çok güçsüz: "desteklenmedi" H2'nin yanlış olduğu anlamına gelmez; AUC > 0,5 ise "yön H2 ile uyumlu, ölçüt karşılanmadı" diye yazılır.
- **Okuma kuralları:** (1) Yan satırlardan biri ANA'dan ayrışırsa (biri p < 0,05, öteki değil) bu yazılır ve sonucun neye dayandığı söylenir (ör. "yalnız Marmara'lı karşılaştırmada"). (2) **Düzeltilmiş ve düzeltilmemiş model yan yana:** H2'nin "yanlılık düzeltildiğinde" kısmı için iki modelin etki büyüklüğü karşılaştırılır; aralarındaki farka ayrıca test yapılmaz. Düzeltilmemiş model de literatür hücrelerini yüksek buluyorsa sonuç düzeltmeye bağlanamaz.
- **Sınırlılıklar:**
  - *Mekânsal bağımlılık:* literatür hücreleri birbirine komşu (5 bağımsız hücrenin 4'ü Ege'de, 37,3–39,3°K); Mann–Whitney hücreleri bağımsız sayar, p bu yüzden iyimser olabilir.
  - *Puanın kaynağı:* model zayıf (AUC 0,762; yalnız çaba 0,718). Puan kısmen "nereye bakıldığını" taşıyabilir; çabası bilinmeyen hücrelerde puan yalnız iklim ve habitattan gelir.
  - *Literatürün yeri:* Türkçe literatür kayıtları da rastgele değil (araştırmacıların gittiği kıyılar); literatür hücreleri bu yüzden de karşılaştırma grubundan farklı olabilir.
  - Bağımsız 5 hücrenin 3'ünde hedef-grup kaydı var: literatür çıkınca model bu hücreleri eğitimde (öteki bölümlerde) `var = 0` olarak görür. Kendi blok tahminleri bundan etkilenmez, ama komşu hücrelerin tahmini etkilenebilir; bu, testi H2'nin aleyhine (tutucu) iter.
- Çıktılar: `scripts/h2_testi.py`; `data/h2_hucre.csv` (Türkiye kıyı hücreleri, iki modelin puanı), `data/h2_sonuclari.json` (sekiz satır ve sayılar).

### Sonuçlar (tasarım commit'i `65ea894` itildikten sonra ölçüldü, bir kez)
Tasarım bu sonuçlardan sonra **değiştirilmedi**. Komut: `python scripts/h2_testi.py` (~4 dakika, 4 paralel iş). Sayılar `data/h2_sonuclari.json`; hücreler `data/h2_hucre.csv`. Denetimler: literatür dahil kayıt sayımı `arka_plan_hucre.csv` ile aynı; literatür dahil düzeltilmiş puan `uygunluk_hucre.csv` ile aynı (§4). Hiçbir bölüm atlanmadı (her hücre 200/200 tahmin).

**Literatür çıkınca model.** 2016–2025'te 23 literatür kaydı `var`'dan çıktı (19'unun veri tabanında eşi yok; 18'i kıyı hücrelerinde). `var` hücresi 172 → **167**; model hücresi 255 → **253** (iki bağımsız hücrede hedef-grup kaydı da yok, modelden çıktılar; ama puanları yine hesaplandı).

**Hücreler:** 10 literatür hücresi (hepsi Türkiye, hiçbiri Marmara), **5'i bağımsız** (2016–2025'te, yani model döneminde GBIF/OBIS kaydı yok; #43: ikisinde dönem dışında kayıt var, 36,025/33,525'te 2015, 37,275/27,525'te 2026. Bunlar da çıkarılınca 3 hücre, p = 0,34; sonuç değişmiyor). Karşılaştırma: 73 öteki Türkiye kıyı hücresi, Marmara'sız 58.

| Model | Literatür kümesi | Karşılaştırma | n | AUC | Ortanca (literatür / öteki) | p (tek yönlü) |
|---|---|---|---|---|---|---|
| **Düzeltilmiş** | **bağımsız** | **Marmara'sız** | **5 / 58** | **0,54** | **0,807 / 0,731** | **0,40** ← ANA |
| Düzeltilmiş | bağımsız | Marmara'lı | 5 / 73 | 0,63 | 0,807 / 0,685 | 0,17 |
| Düzeltilmiş | tümü | Marmara'sız | 10 / 58 | 0,62 | 0,822 / 0,731 | 0,12 |
| Düzeltilmiş | tümü | Marmara'lı | 10 / 73 | 0,70 | 0,822 / 0,685 | 0,022 |
| Düzeltilmemiş | bağımsız | Marmara'sız | 5 / 58 | 0,62 | 0,624 / 0,547 | 0,19 |
| Düzeltilmemiş | bağımsız | Marmara'lı | 5 / 73 | 0,70 | 0,624 / 0,474 | 0,070 |
| Düzeltilmemiş | tümü | Marmara'sız | 10 / 58 | 0,67 | 0,611 / 0,547 | 0,049 |
| Düzeltilmemiş | tümü | Marmara'lı | 10 / 73 | 0,73 | 0,611 / 0,474 | 0,0085 |

AUC 0,5 = fark yok. İki modelin puanları farklı ölçekte (düzeltilmemiş model bütün kıyıyı "kayıtsız = 0" diye öğrendiği için puanları düşük); karşılaştırılacak olan AUC'dir, ortancalar değil.

**Bağımsız 5 hücre** (düzeltilmiş puan; Marmara'sız 58 hücre arasında yüzdelik sırası): Güneybatı Ege 37,275/27,275 **0,88 (%86)**; Güneybatı Ege 37,275/27,525 0,84 (%72); Orta Ege 38,025/26,525 0,81 (%71); Akdeniz, Mersin batısı 36,025/33,525 0,60 (%22); Kuzey Ege, Ayvalık açığı 39,275/26,525 0,48 (%17).

**Karar (önceden yazılan kurala göre): H2 desteklenmedi.** Ana satırda p = 0,40 (ölçüt p < 0,05). Etki çok küçük: AUC 0,54, yani yalnız GBIF/OBIS'ten öğrenmiş düzeltilmiş model, veri tabanlarının bilmediği 5 Türkiye hücresini öteki Türkiye kıyı hücrelerinden ancak çok az daha uygun buluyor. Yön H2 ile uyumlu (AUC > 0,5), ama ölçüt karşılanmadı. Sonuç **betimleyicidir** (5 hücre).

**Okuma kuralları**
- *Yan satırlar ayrışıyor:* düzeltilmiş modelde yalnız **tümü + Marmara'lı** satırı p < 0,05 (0,022). Yani "anlamlı" sonuç (a) veri tabanlarında zaten kaydı olan 5 hücreye ve (b) Marmara'nın soğuk hücrelerinin karşılaştırma grubunu aşağı çekmesine dayanıyor; tasarımın önceden uyardığı iki etki.
- *Taslaktaki tanım farklı sonuç verirdi:* taslak Faz 5'in 2. ve 3. maddesi harfiyen uygulanırsa (veri tabanında eşi olmayan literatür kayıtlarının düştüğü **bütün** hücreler, **bütün** öteki Türkiye kıyı hücrelerine karşı) sonuç "tümü + Marmara'lı" satırıdır: p = 0,022, yani H2 "desteklendi" çıkardı. Ana satır bu tanımdan daraltıldı: yarısında tür GBIF/OBIS'te zaten kayıtlı hücreler bağımsız kanıt değil, Marmara da karşılaştırmayı aşağı çekiyor. Daraltma ve gerekçesi sonuçtan önce itildi (`65ea894`). H2 anlatılırken iki sonuç birlikte verilmeli.
- *Düzeltilmiş ve düzeltilmemiş model yan yana:* düzeltilmemiş model dört karşılaştırmanın **hepsinde** düzeltilmişten daha yüksek AUC veriyor (ana satırda 0,62'ye 0,54). Hedef-grup düzeltmesi literatür hücrelerini öne çıkarmıyor; bu veriyle H2'nin "yanlılık düzeltildiğinde bu kıyılar yüksek uygunluk gösterir" kısmı da **gösterilemiyor**.
- *Ne söylenebilir:* bağımsız 5 hücrenin 3'ü (Güneybatı ve Orta Ege) Marmara'sız Türkiye kıyısının üst üçte birinde; ikisi (Mersin batısı, Ayvalık açığı) alt beşte birinde. Model bu kıyıların bir kısmını uygun görüyor, bir kısmını görmüyor.
- *Ne söylenemez:* "Türkiye'deki düşük kayıt yoğunluğu çaba azlığından değil" de denemez. 5 hücreyle test çok güçsüz; "desteklenmedi" H2'nin yanlış olduğunu göstermez, yalnız bu veriyle kanıtlanamadığını gösterir.

**Sınırlılıklar (tasarımdakiler geçerli):** literatür hücreleri birbirine komşu (Ege'de 37,3–39,3°K), p iyimser olabilir; model zayıf (AUC 0,762, yalnız çaba 0,718); Türkçe literatürün yeri de rastgele değil; bağımsız 3 hücre literatür çıkınca eğitimde `var = 0` oldu (tutucu yönde).
