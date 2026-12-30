# Kalite raporu — 100 kayıtlık elle kontrol (#9, H-2)

Bu dosya `scripts/06_elle_kontrol.py rapor` ile `data/elle_kontrol.csv`'den üretilir; elle düzenlenmez.

## Yöntem
- Örneklem tohum 0 ile seçildi: `data/temiz_kayitlar.csv`'den 75 kayıt ve 03_temizle.py'nin
  kopya adımlarında (tekrar eden kayıt; GBIF/OBIS'te zaten olan literatür kaydı) silinen
  kayıtlardan 25 kayıt. İki grup karıştırılıp tek sırada kontrol edildi.
- Her kayıtta Yürütücü kaynak sayfasına (GBIF/OBIS ya da yayın) ve haritaya baktı: konum denizde
  ya da kıyıda ve kaynakla uyumlu mu; tarih kaynakta aynı mı. Silinen kayıtta ayrıca: tutulan
  kayıtla gerçekten aynı gözlem mi (aynı kişi, gün, yer).
- Kaynaklar indirmeden sonra yeniden yayımlandığı için (ör. ORMEF, GBIF'te 2026-11-21) eski
  bağlantıların bir kısmı açılmıyor. Yürütücü kararıyla (2026-12-24) 11. kayıttan başlayarak her
  kayıt için kontrol kartı hazırlandı (`06_elle_kontrol.py kart`): indirdiğimiz kopyadaki bilgiler
  (tarih, veri seti, gözlemci, konum) ve kaynağın bugünkü halinde aynı yıl, ±0,001° içinde bulunan
  kayıtlar. Ölçüt: güncel kaynakta aynı tarih, yer ve ayrıntılarla kayıt varsa **dogru**; bir şey
  açıkça uyuşmuyorsa **hatali**; eşleşme belirsizse **emin_degil**. 1–10 numaralı kayıtlarda
  ölçüt "bağlantıdaki sayfa görüldü" idi; açılmayanlar emin_degil yazıldı.
- Silinen kayıtlarda iki oran ayrı verilir (Yürütücü kararı, 2026-12-25; ölçüt sonuçlardan önce
  "silinen ve tutulan aynı gözlem mi?" idi ve değiştirilmedi): **yanlış eşleme** = hatali kararlar;
  **gözlem kaybı** = bunlardan, ayrı gözlemin temiz veride başka bir kayıtla da bulunmadığı
  (`gozlem_kaybi` = evet) olanlar.
- Karar: **dogru** / **hatali** / **emin_degil**. Oranlar yalnız dogru + hatali kayıtlar üzerinden;
  "emin değil" kayıtlar ayrı sayılır. Güven aralığı: %95 Wilson.

## Sonuç
| Oran | Örneklem | Karar verilen | Emin değil | Hatalı | Oran | %95 güven aralığı |
|---|---|---|---|---|---|---|
| Temiz kayıtlarda hatalı kalan | 75 | 55 | 20 | 1 | 1.8% | %0.3 – %9.6 |
| Silinenlerde yanlış eşleme (silinen, tutulanla aynı gözlem değil) | 25 | 15 | 10 | 4 | 26.7% | %10.9 – %52.0 |
| Silinenlerde gözlem kaybı (ayrı gözlem veriden tamamen çıkmış) | 25 | 15 | 10 | 3 | 20.0% | %7.0 – %45.2 |

**H-2:** Temizlerde hatalı oranı 1/55 (%1.8), yani nokta tahmini ≤ %5: sonuçlardan önce yazılan ölçüte göre **H-2 sağlandı**, iki koşulla: (1) oranlar kopya kuralı düzeltilmeden (#78) ÖNCEKİ veriyi ölçer; (2) 20 temiz kayıt doğrulanamadı (emin_degil; çoğu ORMEF derlemesinden) ve orana girmedi. Ayrıca %95 güven aralığının üst ucu %9.6 > %5: bu örneklem büyüklüğüyle oranın %5'in altında olduğu istatistiksel olarak gösterilemiyor.

**#82'den sonra (2026-12-26):** Örneklem eski (iki ORMEF sürümlü) tablodan seçilmişti ve değiştirilmedi; 75 temiz kaydın 39'u yeni tabloda var (düşen 36 kaydın hepsi ORMEF'in eski sürümünden; 22'sinin eşi OBIS'te var), kalanlarda 35 doğru, 1 hatalı, 3 emin değil: hatalı oranı 1/36 (%2,8).

## Hatalı kayıtlar
- **56** (temiz; `OBIS:3a70e3c3-333e-49eb-ab10-64157e7c880f`) — #79: Yürütücü: tarih uyuşmuyor: bizde 2015-10, kaynakta 2015-09
- **65** (silinen; `OBIS:7449f2c0-5d0c-47cd-a68d-60bcab39b211`; gözlem kaybı: hayir) — #78: Yürütücü: silinenin koordinatı (35.4012, 25.0345) 4 balıklı kayıtla birebir aynı; onun eşi 2020-07-12, tutulan ise 2020-07-16 (1 balık) — yanlış eşe bağlanmış, ayrı gözlem; ikinci kontrol: 4 balıklı 2020-07-12 kaydı (OBIS:832df644…) temiz veride 4 m ötede duruyor; yanlış eşleme, gözlem kaybı yok
- **74** (silinen; `GBIF:3859749042`; gözlem kaybı: evet) — #78: Yürütücü: fotoğraflar farklı sahneler (çakıl üstünde tek balık / kaya altında en az iki balık); 38 dakika arayla iki ayrı gözlem; ikinci kontrol: temiz veride yalnız 13:16 gözlemi var, 12:38 gözlemi kaybolmuş
- **80** (silinen; `OBIS:ff924013-09d9-40da-98bc-6c4801d48e01`; gözlem kaybı: evet) — #78: Yürütücü: iki derlemede de 'Mani' ve 'Hliavorto' ayrı kayıtlar; silinen Mani kaydı yanlış eşe bağlanmış (güçlü işaret, kesin doğrulama değil); ikinci kontrol: temiz veride Mani noktasında (36.867, 22.2471) kayıt kalmamış — kaydın veriden çıktığını gösterir, Hliavorto'dan ayrı gözlem olduğunu kanıtlamaz
- **89** (silinen; `GBIF:5839950134`; gözlem kaybı: evet) — #78: Yürütücü: farklı gözlemciler, ~6 saat ara; fotoğraflar farklı (loş ışıkta kumda kaya yanında / aydınlıkta düz yüzey önünde); ayrı gözlemler; ikinci kontrol: 19:21 gözlemi (GBIF ve OBIS kopyası) temiz veride yok, yalnız 13:35 gözlemi kalmış

## Doğrulanamayan kayıtlar (emin_degil; hata sayılmadı)
Temiz (20):
- **1** (`OBIS:3698ecb3-4934-4eb8-8eaf-0ea6c6409478`): Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var
- **3** (`OBIS:d9a81ae0-3fa2-41e0-aca0-5ac3f3a8fca1`): Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var
- **4** (`OBIS:60a7bf5e-04cd-44dc-b384-cf15566977c0`): Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var
- **8** (`GBIF:6249851240`): Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var
- **9** (`GBIF:6249850721`): Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var
- **20** (`GBIF:6249850499`): Yürütücü; ikinci kontrol: konum (İstro koyu) ve yıl doğru, ama güncel kaynakta gün (2019-05-30) yok
- **21** (`GBIF:6249855979`): Yürütücü: 2019-08-07 kaydı güncel kaynakta yok; ~120 m ötede Ağustos 2019'un başka günlerine (ör. 6 ve 8 Ağustos) ait kayıtlar var, hangisinin karşılık geldiği belli değil
- **25** (`GBIF:6249853847`): Yürütücü: aynı günde, yakın çevrede kayıt bulunamadı; Yürütücü (sonradan): aynı noktada 2021-09-02 tarihli kayıt var (34 balık, 30 m) — yıl farkı olası açıklama
- **35** (`GBIF:6249845329`): Yürütücü: aynı günde, yakın çevrede kayıt bulunamadı
- **46** (`GBIF:6249850856`): Yürütücü: aynı noktada kayıt yok; en yakın kayıt 2021-08 tarihli ve ~550 m ötede, bizimki olduğu belli değil
- **52** (`GBIF:6249853870`): Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı
- **53** (`GBIF:6249849108`): Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı
- **54** (`GBIF:6249852044`): Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı
- **55** (`GBIF:6249851205`): Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı
- **61** (`GBIF:6249849301`): Yürütücü: güncel kaynakta, yakınında aynı gün ve ayda kayıt bulunamadı
- **71** (`GBIF:6249846400`): Yürütücü: güncel kaynakta, yakınında aynı gün ve ayda kayıt bulunamadı
- **73** (`GBIF:6249853833`): Yürütücü: 2019-05-07 yok; 5 m ötede 2020-05-07 tarihli kayıt var (9 balık, 7 m) — yıl farkı olası
- **77** (`GBIF:6249848271`): Yürütücü: güncel kaynakta, yakınında aynı gün ve ayda kayıt bulunamadı
- **97** (`GBIF:6249846477`): Yürütücü: noktada kayıt yok; 1,3 km ötedeki 2020 kayıtlarının bizimki olduğu doğrulanamıyor
- **98** (`GBIF:6249850599`): Yürütücü: yakınında aynı gün ve ayda kayıt bulunamadı

Silinen (10):
- **2** (`OBIS:69a93dd5-3272-42d7-bd2d-88d6a82a36bd`): Yürütücü: sayfalarda hangi kaydın hangisi olduğu belli değil; bulunan kayıtlarda Zenobia konum sorunu var
- **5** (`LIT-040`): Yürütücü: GBIF kaydı makaleyi anmıyor
- **6** (`OBIS:78d37edc-df4a-4cee-8ee4-f4b53d52db57`): Yürütücü: bağlantılar açılmadı
- **10** (`OBIS:102a2c73-9e6d-4c90-a456-fdb579fb523b`): Yürütücü: bağlantılar açılmadı; koordinatta 2020 tarihli 5 balıklı iki kayıt (Yunan denizleri, ORMEF), 2020-01-26'da ~250 m ötede 1 balıklı ORMEF kaydı; eşleşme varsayımla, ölçüt (gözlemci/veri seti) uygulanamadı
- **28** (`GBIF:5195132830`): Yürütücü: iki kayıtta nokta aynı, derinlik 13 m, 1 balık; büyük olasılıkla aynı gözlem, ama silinende yalnız yıl, tutulanda yalnız ay var; kopyadaki 11 Ağustos günü doğrulanamıyor
- **29** (`OBIS:3a316898-7e97-478a-9dd6-e8297f1b797e`): Yürütücü: dört kaydın hepsinde 1 balık; yalnız '2020' yazan silinenin 7 Nisan gözlemi olduğunu gösteren bir şey yok; derinlikler farklı (2 ve 2,5 m, tutulanda 3 m)
- **33** (`OBIS:7649331c-082f-48ef-afc7-e8011c46af00`): Yürütücü: silinende 1 balık ve gözlemci Digenis; ORMEF kayıtlarında 2 balık, gözlemci yok; ORMEF'teki 5,7 m'lik kayıt derinlikle uyuşuyor ama balık sayısı uyuşmuyor
- **51** (`OBIS:2604cb21-f1b1-49a1-99d3-d874d7d88342`): Yürütücü: silinen ve tutulan aynı noktada, ikisi de 1 m ve 1 balık, büyük olasılıkla aynı; ama yalnız yıl var, gözlemci yok, aynı noktada 2019'a ait 5 kayıt var
- **66** (`OBIS:3ad7b279-6cd9-469e-9311-5daa81057538`): Yürütücü: silinen 50 m ötedeki 'Ionian Sea' kaydına denk geliyor; ORMEF onu tutulandan ayrı listeliyor, aynı gözlem mi belli değil
- **68** (`OBIS:fd98b2a4-e94e-407c-a5ae-ebe4b7e83152`): Yürütücü: aynı gün iki farklı kayıt (16 balık/10 m ve sayısız/22,5 m); silinen ve tutulanın hangisi olduğu belli değil; ikinci kontrol: indirdiğimiz kopyada balık sayısı ve derinlik sütunu yok; kopyadaki kimlikler (OBIS fd98b2a4…, GBIF 6249850891) eski ve güncel kimliklerle bağlantısız; kopyada o gün o noktada 1 GBIF + 4 birbirinin aynısı OBIS kaydı var (güncel kaynakta 2+2), kimlikle eşleme yapılamıyor

## Bulgular ve sınırlılıklar
1. **Temiz veri:** 55 kararlı temiz kayıttan 1'i hatalı (56: tarih bizde 2015-10, güncel kaynakta
   2015-09; #79: indirme sabit tutulduğu için kayıt değiştirilmedi, sınırlılık olarak yazıldı). Konumu denizde ya da kıyıda olmayan kayıt bulunmadı (100 noktanın hepsi).
2. **Kopya ayıklama kuralı ayrı gözlemleri birleştirebiliyor (#78).** Aynı yıl, ~500 m ve uyumlu
   tarih ölçütü; aynı gün farklı saatlerde (74: 38 dk; 89: ~6 saat, farklı gözlemci) yapılmış
   gözlemleri ve aynı derlemede farklı yer adıyla listelenen kayıtları (80) tek gözlem sayıyor.
   Yalnız yıl yazan bir kayıt birden çok günlü kayda uyduğunda ilk tutulana bağlanıyor (65).
   **Kontrolden sonra düzeltildi (2026-12-25):** aynı gün farklı gözlemcinin kaydı artık korunuyor
   (89 ve benzerleri); 74 ile 80 elle geri alındı (`data/raw/ayri_gozlem.csv`). Temiz kayıt 2.511 → 2.530;
   hız, cephe, eşik ve AUC değişmedi. 65'te gözlem kaybı yok, yalnız eşleşme yanlış; bırakıldı.
   Gözlemcisi bilinmeyen kayıtlarda benzer birleşmeler kalmış olabilir. Aşağıdaki oranlar ve tablo
   düzeltmeden ÖNCEKİ veriyi ölçer; düzeltilmiş kural için yeni bir örneklem alınmadı.
3. **Kaynaklar indirmeden sonra yeniden yayımlandı.** ORMEF GBIF'te 2026-11-21'de yeni kimliklerle
   yayımlandı; OBIS kimlikleri de değişti. Eski bağlantıların yaklaşık yarısı açılmıyor ve
   doğrulanamayan kayıtların büyük bölümü bu yüzden (ORMEF, çoğunda gün belli). 25 ve 73'te aynı noktada
   gün ve ayı aynı, yılı farklı kayıtlar var: yeni sürümde tarihlerin düzeltilmiş olması **olası
   bir açıklama**, kanıt değil; iki örnek bir desen kanıtlamaz.
4. **İndirdiğimiz kopyada ayrıntı eksik.** Ham dosyalarda balık sayısı, derinlik, yer adı ve kaynak
   kimliği (occurrenceID) yok; bu yüzden bazı eşleşmeler (ör. 68: kopyada o gün o noktada 1 GBIF +
   4 birbirinin aynısı OBIS kaydı) çözülemedi.
5. **Kaynaktaki yer adı ile koordinat çelişkileri** (85: "South Aegean Sea" ama Antalya Körfezi;
   100: "Dbayeh" ~10 km uzak; 95: aynı noktadaki bir ORMEF kaydında "Kalymnos", ~155 km; 2:
   "Zenobia batığı" ama koordinat ~30 km doğuda) bizim veri hatamız değil, kaynağın; kayıtlar
   koordinata göre kullanılıyor.
6. **Örneklem büyüklüğü:** 30 kayıt doğrulanamadığı için kararlı kayıt sayısı 70'e düştü; oranların
   güven aralıkları geniş (temizlerde üst uç %9,6, silinenlerde %45–52).

## Kontrol tablosu
| No | Grup | Kayıt (kaynak) | Tarih | Konum (harita) | Tutulan kopya | Karar | Not |
|---|---|---|---|---|---|---|---|
| 1 | temiz | [OBIS:3698ecb3-4934-4eb8-8eaf-0ea6c6409478](https://obis.org/occurrence/3698ecb3-4934-4eb8-8eaf-0ea6c6409478) | 2014-07 | [31.2123, 29.8236](https://www.google.com/maps/search/?api=1&query=31.2123,29.8236) |  | emin_degil | Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var |
| 2 | silinen | [OBIS:69a93dd5-3272-42d7-bd2d-88d6a82a36bd](https://obis.org/occurrence/69a93dd5-3272-42d7-bd2d-88d6a82a36bd) | 2015-09 | [34.8980, 33.9840](https://www.google.com/maps/search/?api=1&query=34.898,33.984) | [OBIS:03b79e92-3e51-4e9f-98e1-d0eced09e483](https://obis.org/occurrence/03b79e92-3e51-4e9f-98e1-d0eced09e483)<br>2015-09 | emin_degil | Yürütücü: sayfalarda hangi kaydın hangisi olduğu belli değil; bulunan kayıtlarda Zenobia konum sorunu var |
| 3 | temiz | [OBIS:d9a81ae0-3fa2-41e0-aca0-5ac3f3a8fca1](https://obis.org/occurrence/d9a81ae0-3fa2-41e0-aca0-5ac3f3a8fca1) | 2020-07-19 | [36.3478, 25.3946](https://www.google.com/maps/search/?api=1&query=36.347812,25.394642) |  | emin_degil | Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var |
| 4 | temiz | [OBIS:60a7bf5e-04cd-44dc-b384-cf15566977c0](https://obis.org/occurrence/60a7bf5e-04cd-44dc-b384-cf15566977c0) | 2020-10-27 | [34.9928, 24.7431](https://www.google.com/maps/search/?api=1&query=34.992776,24.743087) |  | emin_degil | Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var |
| 5 | silinen | LIT-040<br>Bilge, Filiz & Yapıcı 2017, J. Black Sea/Medit. Environ. 23(3) — s.4 Tablo 2 (Kaş, Antalya) | 2015-09-08 | [36.1900, 29.6400](https://www.google.com/maps/search/?api=1&query=36.19,29.64) | [GBIF:6249845252](https://www.gbif.org/occurrence/6249845252)<br>2015 | emin_degil | Yürütücü: GBIF kaydı makaleyi anmıyor |
| 6 | silinen | [OBIS:78d37edc-df4a-4cee-8ee4-f4b53d52db57](https://obis.org/occurrence/78d37edc-df4a-4cee-8ee4-f4b53d52db57) | 2021-08-13 | [35.3428, 33.3473](https://www.google.com/maps/search/?api=1&query=35.3428,33.3473) | [GBIF:6249848747](https://www.gbif.org/occurrence/6249848747)<br>2021-08-13 | emin_degil | Yürütücü: bağlantılar açılmadı |
| 7 | temiz | [GBIF:6249844339](https://www.gbif.org/occurrence/6249844339) | 2016 | [34.5500, 33.0170](https://www.google.com/maps/search/?api=1&query=34.55,33.017) |  | dogru |  |
| 8 | temiz | [GBIF:6249851240](https://www.gbif.org/occurrence/6249851240) | 2021-10-12 | [34.9607, 33.8310](https://www.google.com/maps/search/?api=1&query=34.9607,33.831) |  | emin_degil | Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var |
| 9 | temiz | [GBIF:6249850721](https://www.gbif.org/occurrence/6249850721) | 2018-06-29 | [36.1787, 29.6410](https://www.google.com/maps/search/?api=1&query=36.1787,29.641) |  | emin_degil | Yürütücü: bağlantı açılmadı (kaynak yeniden yayımlanmış); aynı tarih ve koordinatta başka kimlikli kayıt var |
| 10 | silinen | [OBIS:102a2c73-9e6d-4c90-a456-fdb579fb523b](https://obis.org/occurrence/102a2c73-9e6d-4c90-a456-fdb579fb523b) | 2020 | [36.4595, 25.3696](https://www.google.com/maps/search/?api=1&query=36.45951,25.36957) | [OBIS:c80d2975-2bd8-49ed-a718-8b21885139c1](https://obis.org/occurrence/c80d2975-2bd8-49ed-a718-8b21885139c1)<br>2020-01-26 | emin_degil | Yürütücü: bağlantılar açılmadı; koordinatta 2020 tarihli 5 balıklı iki kayıt (Yunan denizleri, ORMEF), 2020-01-26'da ~250 m ötede 1 balıklı ORMEF kaydı; eşleşme varsayımla, ölçüt (gözlemci/veri seti) uygulanamadı |
| 11 | temiz | [GBIF:6400214545](https://www.gbif.org/occurrence/6400214545) | 2026-06-02 | [35.3526, 33.1620](https://www.google.com/maps/search/?api=1&query=35.352572,33.161961) |  | dogru |  |
| 12 | silinen | [OBIS:8fcf9726-a50f-4f9e-b10a-69cd5a31cd2b](https://obis.org/occurrence/8fcf9726-a50f-4f9e-b10a-69cd5a31cd2b) | 2019 | [35.4160, 24.9877](https://www.google.com/maps/search/?api=1&query=35.416,24.9877) | [GBIF:6249854028](https://www.gbif.org/occurrence/6249854028)<br>2019 | dogru |  |
| 13 | silinen | [OBIS:c7e8fd25-0d33-47a1-88cb-40dd94e7a48f](https://obis.org/occurrence/c7e8fd25-0d33-47a1-88cb-40dd94e7a48f) | 2014 | [36.1928, 29.6351](https://www.google.com/maps/search/?api=1&query=36.1928,29.6351) | [GBIF:6249855471](https://www.gbif.org/occurrence/6249855471)<br>2014 | dogru |  |
| 14 | temiz | LIT-028<br>Tanrıverdi, Gökoğlu & Korun 2022, Acta Nat. Sci. 3(1) — s.2 Gereç ve Yöntem (Antalya Körfezi (Antalya kent kıyısı)) | 2019-05-15 | [36.8818, 30.6938](https://www.google.com/maps/search/?api=1&query=36.8818,30.6938) |  | dogru | Yürütücü; ikinci kontrol: makale s.2 koordinat 36°52'54.49"K 30°41'37.67"D ve 15 Mayıs 2019 |
| 15 | temiz | [GBIF:6249847890](https://www.gbif.org/occurrence/6249847890) | 2016 | [36.4428, 35.8297](https://www.google.com/maps/search/?api=1&query=36.4428,35.8297) |  | dogru |  |
| 16 | temiz | [GBIF:5195135243](https://www.gbif.org/occurrence/5195135243) | 2019 | [36.5271, 22.4737](https://www.google.com/maps/search/?api=1&query=36.52712,22.47369) |  | dogru | Yürütücü; ikinci kontrol: Kokkala kıyısı, aynı yıl ve konumda kayıt var (yer adı yok) |
| 17 | temiz | [GBIF:6249848147](https://www.gbif.org/occurrence/6249848147) | 2014 | [36.1507, 29.6533](https://www.google.com/maps/search/?api=1&query=36.1507,29.6533) |  | dogru | Yürütücü; ikinci kontrol: Çoban Burnu (Kaş) kıyısı, yıl aynı |
| 18 | temiz | [GBIF:6566884753](https://www.gbif.org/occurrence/6566884753) | 2026-09-26 | [36.4128, 27.4022](https://www.google.com/maps/search/?api=1&query=36.412804,27.402204) |  | dogru |  |
| 19 | temiz | [GBIF:6249852108](https://www.gbif.org/occurrence/6249852108) | 2018 | [34.8894, 33.6508](https://www.google.com/maps/search/?api=1&query=34.8894,33.6508) |  | dogru | Yürütücü; ikinci kontrol: Larnaka açığı, kayıt güncel kaynakta duruyor |
| 20 | temiz | [GBIF:6249850499](https://www.gbif.org/occurrence/6249850499) | 2019-05-30 | [35.1279, 25.7444](https://www.google.com/maps/search/?api=1&query=35.1279,25.7444) |  | emin_degil | Yürütücü; ikinci kontrol: konum (İstro koyu) ve yıl doğru, ama güncel kaynakta gün (2019-05-30) yok |
| 21 | temiz | [GBIF:6249855979](https://www.gbif.org/occurrence/6249855979) | 2019-08-07 | [34.9861, 34.0772](https://www.google.com/maps/search/?api=1&query=34.9861,34.0772) |  | emin_degil | Yürütücü: 2019-08-07 kaydı güncel kaynakta yok; ~120 m ötede Ağustos 2019'un başka günlerine (ör. 6 ve 8 Ağustos) ait kayıtlar var, hangisinin karşılık geldiği belli değil |
| 22 | temiz | [GBIF:6249856035](https://www.gbif.org/occurrence/6249856035) | 2021-09-11 | [35.3589, 33.1777](https://www.google.com/maps/search/?api=1&query=35.3589,33.1777) |  | dogru |  |
| 23 | temiz | [GBIF:6170415371](https://www.gbif.org/occurrence/6170415371) | 2025-07-12 | [34.9547, 25.1590](https://www.google.com/maps/search/?api=1&query=34.954696,25.159036) |  | dogru |  |
| 24 | temiz | [OBIS:d6306e32-bb4e-4eca-8872-fb11d19ac220](https://obis.org/occurrence/d6306e32-bb4e-4eca-8872-fb11d19ac220) | 2020-08-01 | [37.0986, 25.3450](https://www.google.com/maps/search/?api=1&query=37.098564,25.344997) |  | dogru |  |
| 25 | temiz | [GBIF:6249853847](https://www.gbif.org/occurrence/6249853847) | 2019-09-02 | [35.3516, 33.2755](https://www.google.com/maps/search/?api=1&query=35.3516,33.2755) |  | emin_degil | Yürütücü: aynı günde, yakın çevrede kayıt bulunamadı; Yürütücü (sonradan): aynı noktada 2021-09-02 tarihli kayıt var (34 balık, 30 m) — yıl farkı olası açıklama |
| 26 | temiz | [OBIS:0cde65ee-015a-4183-bb98-e0344e2cf203](https://obis.org/occurrence/0cde65ee-015a-4183-bb98-e0344e2cf203) | 2021-06-05 | [35.0332, 26.2251](https://www.google.com/maps/search/?api=1&query=35.033241,26.225068) |  | dogru |  |
| 27 | temiz | [OBIS:0baffd61-c5b5-4265-a824-79675ca2a06c](https://obis.org/occurrence/0baffd61-c5b5-4265-a824-79675ca2a06c) | 2020-11-09 | [36.6149, 27.1403](https://www.google.com/maps/search/?api=1&query=36.614907,27.14032) |  | dogru |  |
| 28 | silinen | [GBIF:5195132830](https://www.gbif.org/occurrence/5195132830) | 2020 | [36.1470, 29.6040](https://www.google.com/maps/search/?api=1&query=36.14697,29.60396) | [GBIF:6249849535](https://www.gbif.org/occurrence/6249849535)<br>2020-08-11 | emin_degil | Yürütücü: iki kayıtta nokta aynı, derinlik 13 m, 1 balık; büyük olasılıkla aynı gözlem, ama silinende yalnız yıl, tutulanda yalnız ay var; kopyadaki 11 Ağustos günü doğrulanamıyor |
| 29 | silinen | [OBIS:3a316898-7e97-478a-9dd6-e8297f1b797e](https://obis.org/occurrence/3a316898-7e97-478a-9dd6-e8297f1b797e) | 2020 | [36.4561, 28.2178](https://www.google.com/maps/search/?api=1&query=36.4561,28.2178) | [OBIS:c407c983-f9d2-4cc1-aa17-f9925e61471b](https://obis.org/occurrence/c407c983-f9d2-4cc1-aa17-f9925e61471b)<br>2020-04-07 | emin_degil | Yürütücü: dört kaydın hepsinde 1 balık; yalnız '2020' yazan silinenin 7 Nisan gözlemi olduğunu gösteren bir şey yok; derinlikler farklı (2 ve 2,5 m, tutulanda 3 m) |
| 30 | silinen | [OBIS:57323959-de32-4582-8c9f-8337b7004352](https://obis.org/occurrence/57323959-de32-4582-8c9f-8337b7004352) | 2021-08-04 | [35.3620, 33.1991](https://www.google.com/maps/search/?api=1&query=35.362,33.1991) | [GBIF:6249850955](https://www.gbif.org/occurrence/6249850955)<br>2021-08-04 | dogru |  |
| 31 | temiz | [OBIS:3f645edd-1f8f-4138-a5b7-fa8b715c967e](https://obis.org/occurrence/3f645edd-1f8f-4138-a5b7-fa8b715c967e) | 2019-09-07 | [34.9122, 33.6505](https://www.google.com/maps/search/?api=1&query=34.912244,33.650497) |  | dogru |  |
| 32 | silinen | [OBIS:14923665-d610-4c80-934d-451b338aa9e0](https://obis.org/occurrence/14923665-d610-4c80-934d-451b338aa9e0) | 2026-05-17 | [32.7582, 34.9512](https://www.google.com/maps/search/?api=1&query=32.75823785,34.95123677) | [GBIF:6321246878](https://www.gbif.org/occurrence/6321246878)<br>2026-05-17 | dogru |  |
| 33 | silinen | [OBIS:7649331c-082f-48ef-afc7-e8011c46af00](https://obis.org/occurrence/7649331c-082f-48ef-afc7-e8011c46af00) | 2020-08-05 | [35.5592, 27.2045](https://www.google.com/maps/search/?api=1&query=35.55919,27.20451) | [GBIF:6249854620](https://www.gbif.org/occurrence/6249854620)<br>2020-08-05 | emin_degil | Yürütücü: silinende 1 balık ve gözlemci Digenis; ORMEF kayıtlarında 2 balık, gözlemci yok; ORMEF'teki 5,7 m'lik kayıt derinlikle uyuşuyor ama balık sayısı uyuşmuyor |
| 34 | temiz | [GBIF:5908773856](https://www.gbif.org/occurrence/5908773856) | 2024-05-23 | [35.1004, 26.2656](https://www.google.com/maps/search/?api=1&query=35.100386,26.265648) |  | dogru |  |
| 35 | temiz | [GBIF:6249845329](https://www.gbif.org/occurrence/6249845329) | 2020-02-23 | [32.1922, 34.7504](https://www.google.com/maps/search/?api=1&query=32.1922,34.7504) |  | emin_degil | Yürütücü: aynı günde, yakın çevrede kayıt bulunamadı |
| 36 | temiz | [GBIF:6249851414](https://www.gbif.org/occurrence/6249851414) | 2021-08-15 | [36.4323, 27.3934](https://www.google.com/maps/search/?api=1&query=36.4323,27.3934) |  | dogru |  |
| 37 | temiz | [OBIS:18bf3492-bcf6-4ccb-b9f0-fb73f153c2a7](https://obis.org/occurrence/18bf3492-bcf6-4ccb-b9f0-fb73f153c2a7) | 2020-06-01 | [36.4083, 28.2301](https://www.google.com/maps/search/?api=1&query=36.408285,28.230089) |  | dogru |  |
| 38 | temiz | [GBIF:6249846525](https://www.gbif.org/occurrence/6249846525) | 2019 | [35.2323, 25.7402](https://www.google.com/maps/search/?api=1&query=35.2323,25.7402) |  | dogru |  |
| 39 | temiz | [GBIF:5002991669](https://www.gbif.org/occurrence/5002991669) | 2024-11-13 | [32.8396, 34.9703](https://www.google.com/maps/search/?api=1&query=32.839604,34.970276) |  | dogru |  |
| 40 | temiz | [OBIS:14a8c0ef-8025-49b0-90f2-edc15c7efc79](https://obis.org/occurrence/14a8c0ef-8025-49b0-90f2-edc15c7efc79) | 2021-06-04 | [35.3424, 25.7771](https://www.google.com/maps/search/?api=1&query=35.342415,25.777121) |  | dogru |  |
| 41 | temiz | [OBIS:38b14a2d-4d04-4254-a8ff-edbd4072dcd7](https://obis.org/occurrence/38b14a2d-4d04-4254-a8ff-edbd4072dcd7) | 2019-06-01 | [34.9857, 34.0784](https://www.google.com/maps/search/?api=1&query=34.985696,34.078354) |  | dogru |  |
| 42 | temiz | [GBIF:5074667921](https://www.gbif.org/occurrence/5074667921) | 2023-05-01 | [35.1666, 24.4203](https://www.google.com/maps/search/?api=1&query=35.16659,24.420296) |  | dogru |  |
| 43 | temiz | [OBIS:edcab32f-5ad4-447c-a405-962a3f95dbd7](https://obis.org/occurrence/edcab32f-5ad4-447c-a405-962a3f95dbd7) | 2021-06-05 | [34.9992, 26.0906](https://www.google.com/maps/search/?api=1&query=34.999155,26.090575) |  | dogru |  |
| 44 | temiz | [GBIF:6249853530](https://www.gbif.org/occurrence/6249853530) | 2019 | [35.2665, 23.5471](https://www.google.com/maps/search/?api=1&query=35.2665,23.5471) |  | dogru | Yürütücü: aynı noktada ikinci bir kayıt duruyor; gözden kaçmış tekrar olabilir; ikinci kontrol: ikinci kayıt temizlikte bunun kopyası diye silinmiş, temiz veride tek kayıt var |
| 45 | temiz | [GBIF:5157049765](https://www.gbif.org/occurrence/5157049765) | 2025-01-12 | [32.6774, 34.9267](https://www.google.com/maps/search/?api=1&query=32.677417,34.926731) |  | dogru |  |
| 46 | temiz | [GBIF:6249850856](https://www.gbif.org/occurrence/6249850856) | 2021 | [35.1705, 24.4120](https://www.google.com/maps/search/?api=1&query=35.1705,24.412) |  | emin_degil | Yürütücü: aynı noktada kayıt yok; en yakın kayıt 2021-08 tarihli ve ~550 m ötede, bizimki olduğu belli değil |
| 47 | temiz | [GBIF:6249847618](https://www.gbif.org/occurrence/6249847618) | 2017-06 | [35.6047, 27.1603](https://www.google.com/maps/search/?api=1&query=35.6047,27.1603) |  | dogru | Yürütücü: aynı noktada ikinci bir kayıt duruyor; gözden kaçmış tekrar olabilir; ikinci kontrol: ikinci kayıt temizlikte bunun kopyası diye silinmiş, temiz veride tek kayıt var |
| 48 | temiz | [OBIS:69fdcb43-bceb-4841-b8ea-ed2729793075](https://obis.org/occurrence/69fdcb43-bceb-4841-b8ea-ed2729793075) | 2020-06-29 | [36.3199, 28.2066](https://www.google.com/maps/search/?api=1&query=36.319925,28.206618) |  | dogru | Yürütücü: aynı noktada ikinci bir kayıt duruyor; gözden kaçmış tekrar olabilir; ikinci kontrol: ikinci kayıt temizlikte bunun kopyası diye silinmiş, temiz veride tek kayıt var |
| 49 | temiz | [GBIF:5002404476](https://www.gbif.org/occurrence/5002404476) | 2020-02-16 | [32.0481, 34.7340](https://www.google.com/maps/search/?api=1&query=32.048128,34.734039) |  | dogru |  |
| 50 | temiz | [GBIF:5087376271](https://www.gbif.org/occurrence/5087376271) | 2022-08-16 | [35.4745, 27.1965](https://www.google.com/maps/search/?api=1&query=35.474506,27.196458) |  | dogru |  |
| 51 | silinen | [OBIS:2604cb21-f1b1-49a1-99d3-d874d7d88342](https://obis.org/occurrence/2604cb21-f1b1-49a1-99d3-d874d7d88342) | 2019 | [36.3329, 28.2096](https://www.google.com/maps/search/?api=1&query=36.3329,28.20961) | [GBIF:6249850977](https://www.gbif.org/occurrence/6249850977)<br>2019 | emin_degil | Yürütücü: silinen ve tutulan aynı noktada, ikisi de 1 m ve 1 balık, büyük olasılıkla aynı; ama yalnız yıl var, gözlemci yok, aynı noktada 2019'a ait 5 kayıt var |
| 52 | temiz | [GBIF:6249853870](https://www.gbif.org/occurrence/6249853870) | 2021-06-24 | [32.0820, 34.7451](https://www.google.com/maps/search/?api=1&query=32.082,34.7451) |  | emin_degil | Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı |
| 53 | temiz | [GBIF:6249849108](https://www.gbif.org/occurrence/6249849108) | 2018-05-14 | [38.8931, 22.5827](https://www.google.com/maps/search/?api=1&query=38.8931,22.5827) |  | emin_degil | Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı |
| 54 | temiz | [GBIF:6249852044](https://www.gbif.org/occurrence/6249852044) | 2021-10-01 | [32.0190, 34.6760](https://www.google.com/maps/search/?api=1&query=32.019,34.676) |  | emin_degil | Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı |
| 55 | temiz | [GBIF:6249851205](https://www.gbif.org/occurrence/6249851205) | 2019-09-26 | [33.2613, 35.1842](https://www.google.com/maps/search/?api=1&query=33.2613,35.1842) |  | emin_degil | Yürütücü: güncel kaynakta aynı günde, yakınında kayıt bulunamadı |
| 56 | temiz | [OBIS:3a70e3c3-333e-49eb-ab10-64157e7c880f](https://obis.org/occurrence/3a70e3c3-333e-49eb-ab10-64157e7c880f) | 2015-10 | [34.9780, 33.7230](https://www.google.com/maps/search/?api=1&query=34.978,33.723) |  | hatali | Yürütücü: tarih uyuşmuyor: bizde 2015-10, kaynakta 2015-09 |
| 57 | temiz | [GBIF:6249844527](https://www.gbif.org/occurrence/6249844527) | 2019 | [34.9651, 33.6929](https://www.google.com/maps/search/?api=1&query=34.9651,33.6929) |  | dogru |  |
| 58 | temiz | [GBIF:6451975717](https://www.gbif.org/occurrence/6451975717) | 2026-07-10 | [35.6084, 35.7588](https://www.google.com/maps/search/?api=1&query=35.608369,35.758833) |  | dogru |  |
| 59 | temiz | [GBIF:6249847643](https://www.gbif.org/occurrence/6249847643) | 2016 | [34.4950, 35.7690](https://www.google.com/maps/search/?api=1&query=34.495,35.769) |  | dogru |  |
| 60 | temiz | [GBIF:5760811431](https://www.gbif.org/occurrence/5760811431) | 2025-08-21 | [37.7675, 23.1592](https://www.google.com/maps/search/?api=1&query=37.767496,23.159175) |  | dogru | Yürütücü: nokta Korfos yakınında (Saronik Körfezi), denizde |
| 61 | temiz | [GBIF:6249849301](https://www.gbif.org/occurrence/6249849301) | 2019-08-07 | [36.4399, 28.2016](https://www.google.com/maps/search/?api=1&query=36.4399,28.2016) |  | emin_degil | Yürütücü: güncel kaynakta, yakınında aynı gün ve ayda kayıt bulunamadı |
| 62 | temiz | [GBIF:4018323367](https://www.gbif.org/occurrence/4018323367) | 2020-10-29 | [32.0695, 34.7590](https://www.google.com/maps/search/?api=1&query=32.069509,34.759002) |  | dogru |  |
| 63 | temiz | [GBIF:6249844870](https://www.gbif.org/occurrence/6249844870) | 2021 | [36.9917, 26.9138](https://www.google.com/maps/search/?api=1&query=36.9917,26.9138) |  | dogru |  |
| 64 | temiz | [OBIS:9928d95e-d26b-4b6f-b4e1-d64993c7dd76](https://obis.org/occurrence/9928d95e-d26b-4b6f-b4e1-d64993c7dd76) | 2019-11-29 | [32.7502, 22.6876](https://www.google.com/maps/search/?api=1&query=32.750159,22.687616) |  | dogru |  |
| 65 | silinen | [OBIS:7449f2c0-5d0c-47cd-a68d-60bcab39b211](https://obis.org/occurrence/7449f2c0-5d0c-47cd-a68d-60bcab39b211) | 2020 | [35.4012, 25.0345](https://www.google.com/maps/search/?api=1&query=35.4012,25.0345) | [OBIS:00ce94f6-1fa7-44a4-968f-18797e94dcd2](https://obis.org/occurrence/00ce94f6-1fa7-44a4-968f-18797e94dcd2)<br>2020-07-16 | hatali | Yürütücü: silinenin koordinatı (35.4012, 25.0345) 4 balıklı kayıtla birebir aynı; onun eşi 2020-07-12, tutulan ise 2020-07-16 (1 balık) — yanlış eşe bağlanmış, ayrı gözlem; ikinci kontrol: 4 balıklı 2020-07-12 kaydı (OBIS:832df644…) temiz veride 4 m ötede duruyor; yanlış eşleme, gözlem kaybı yok |
| 66 | silinen | [OBIS:3ad7b279-6cd9-469e-9311-5daa81057538](https://obis.org/occurrence/3ad7b279-6cd9-469e-9311-5daa81057538) | 2019 | [36.5171, 22.9868](https://www.google.com/maps/search/?api=1&query=36.5171,22.9868) | [GBIF:6249848085](https://www.gbif.org/occurrence/6249848085)<br>2019 | emin_degil | Yürütücü: silinen 50 m ötedeki 'Ionian Sea' kaydına denk geliyor; ORMEF onu tutulandan ayrı listeliyor, aynı gözlem mi belli değil |
| 67 | temiz | [GBIF:5292023305](https://www.gbif.org/occurrence/5292023305) | 2025-08-10 | [34.9121, 32.3246](https://www.google.com/maps/search/?api=1&query=34.91213,32.324558) |  | dogru |  |
| 68 | silinen | [OBIS:fd98b2a4-e94e-407c-a5ae-ebe4b7e83152](https://obis.org/occurrence/fd98b2a4-e94e-407c-a5ae-ebe4b7e83152) | 2021-10-24 | [35.0748, 32.3341](https://www.google.com/maps/search/?api=1&query=35.074807,32.334069) | [GBIF:6249850891](https://www.gbif.org/occurrence/6249850891)<br>2021-10-24 | emin_degil | Yürütücü: aynı gün iki farklı kayıt (16 balık/10 m ve sayısız/22,5 m); silinen ve tutulanın hangisi olduğu belli değil; ikinci kontrol: indirdiğimiz kopyada balık sayısı ve derinlik sütunu yok; kopyadaki kimlikler (OBIS fd98b2a4…, GBIF 6249850891) eski ve güncel kimliklerle bağlantısız; kopyada o gün o noktada 1 GBIF + 4 birbirinin aynısı OBIS kaydı var (güncel kaynakta 2+2), kimlikle eşleme yapılamıyor |
| 69 | temiz | [GBIF:5232883793](https://www.gbif.org/occurrence/5232883793) | 2025-06-27 | [32.8383, 34.9738](https://www.google.com/maps/search/?api=1&query=32.838276,34.973836) |  | dogru |  |
| 70 | silinen | [OBIS:1323600f-a89a-4e07-bc8f-e1f040419242](https://obis.org/occurrence/1323600f-a89a-4e07-bc8f-e1f040419242) | 2016 | [34.8850, 33.6510](https://www.google.com/maps/search/?api=1&query=34.885,33.651) | [GBIF:6249855390](https://www.gbif.org/occurrence/6249855390)<br>2016 | dogru | Yürütücü: silinen 34.885'te, Alexandria kaydıyla birebir aynı (Zenobia kaydı 34.886) |
| 71 | temiz | [GBIF:6249846400](https://www.gbif.org/occurrence/6249846400) | 2021-04-28 | [32.8470, 34.9074](https://www.google.com/maps/search/?api=1&query=32.847,34.9074) |  | emin_degil | Yürütücü: güncel kaynakta, yakınında aynı gün ve ayda kayıt bulunamadı |
| 72 | temiz | [GBIF:6470753744](https://www.gbif.org/occurrence/6470753744) | 2026-07-16 | [36.4791, 22.4007](https://www.google.com/maps/search/?api=1&query=36.479088,22.400696) |  | dogru |  |
| 73 | temiz | [GBIF:6249853833](https://www.gbif.org/occurrence/6249853833) | 2019-05-07 | [34.9912, 25.5326](https://www.google.com/maps/search/?api=1&query=34.9912,25.5326) |  | emin_degil | Yürütücü: 2019-05-07 yok; 5 m ötede 2020-05-07 tarihli kayıt var (9 balık, 7 m) — yıl farkı olası |
| 74 | silinen | [GBIF:3859749042](https://www.gbif.org/occurrence/3859749042) | 2022-06-18 | [36.4553, 22.4492](https://www.google.com/maps/search/?api=1&query=36.455316,22.449234) | [GBIF:3859626080](https://www.gbif.org/occurrence/3859626080)<br>2022-06-18 | hatali | Yürütücü: fotoğraflar farklı sahneler (çakıl üstünde tek balık / kaya altında en az iki balık); 38 dakika arayla iki ayrı gözlem; ikinci kontrol: temiz veride yalnız 13:16 gözlemi var, 12:38 gözlemi kaybolmuş |
| 75 | silinen | [OBIS:01e738e4-1178-442f-9935-3c32b0ad8818](https://obis.org/occurrence/01e738e4-1178-442f-9935-3c32b0ad8818) | 2013-11-20 | [34.4975, 35.7262](https://www.google.com/maps/search/?api=1&query=34.4975,35.7262) | [GBIF:3400911578](https://www.gbif.org/occurrence/3400911578)<br>2013-11-20 | dogru |  |
| 76 | temiz | [GBIF:6249854272](https://www.gbif.org/occurrence/6249854272) | 2019 | [36.1621, 29.6243](https://www.google.com/maps/search/?api=1&query=36.1621,29.6243) |  | dogru |  |
| 77 | temiz | [GBIF:6249848271](https://www.gbif.org/occurrence/6249848271) | 2021-10-02 | [31.9200, 34.6254](https://www.google.com/maps/search/?api=1&query=31.92,34.6254) |  | emin_degil | Yürütücü: güncel kaynakta, yakınında aynı gün ve ayda kayıt bulunamadı |
| 78 | silinen | [OBIS:5424d7e8-7956-49cc-8b60-e176c09c4bdf](https://obis.org/occurrence/5424d7e8-7956-49cc-8b60-e176c09c4bdf) | 2017 | [35.0085, 26.1469](https://www.google.com/maps/search/?api=1&query=35.00855,26.14688) | [GBIF:6249852533](https://www.gbif.org/occurrence/6249852533)<br>2017 | dogru |  |
| 79 | temiz | [GBIF:1935598304](https://www.gbif.org/occurrence/1935598304) | 2018-10-30 | [35.1674, 24.4184](https://www.google.com/maps/search/?api=1&query=35.167388,24.418389) |  | dogru |  |
| 80 | silinen | [OBIS:ff924013-09d9-40da-98bc-6c4801d48e01](https://obis.org/occurrence/ff924013-09d9-40da-98bc-6c4801d48e01) | 2018 | [36.8670, 22.2471](https://www.google.com/maps/search/?api=1&query=36.867,22.2471) | [GBIF:6249851301](https://www.gbif.org/occurrence/6249851301)<br>2018 | hatali | Yürütücü: iki derlemede de 'Mani' ve 'Hliavorto' ayrı kayıtlar; silinen Mani kaydı yanlış eşe bağlanmış (güçlü işaret, kesin doğrulama değil); ikinci kontrol: temiz veride Mani noktasında (36.867, 22.2471) kayıt kalmamış — kaydın veriden çıktığını gösterir, Hliavorto'dan ayrı gözlem olduğunu kanıtlamaz |
| 81 | temiz | [GBIF:6249852191](https://www.gbif.org/occurrence/6249852191) | 2017-06 | [36.8903, 27.3317](https://www.google.com/maps/search/?api=1&query=36.8903,27.3317) |  | dogru |  |
| 82 | temiz | [OBIS:641c79e5-f7f6-47c9-87d4-d0c5d1bedd52](https://obis.org/occurrence/641c79e5-f7f6-47c9-87d4-d0c5d1bedd52) | 2019-10-01 | [34.9956, 25.5737](https://www.google.com/maps/search/?api=1&query=34.995555,25.573738) |  | dogru |  |
| 83 | silinen | [GBIF:5195138590](https://www.gbif.org/occurrence/5195138590) | 2020 | [37.2785, 26.7457](https://www.google.com/maps/search/?api=1&query=37.27852,26.74572) | [GBIF:6249845580](https://www.gbif.org/occurrence/6249845580)<br>2020 | dogru |  |
| 84 | temiz | [GBIF:6249847587](https://www.gbif.org/occurrence/6249847587) | 2015-08 | [34.7030, 33.3170](https://www.google.com/maps/search/?api=1&query=34.703,33.317) |  | dogru |  |
| 85 | temiz | [GBIF:6249846756](https://www.gbif.org/occurrence/6249846756) | 2017 | [36.5745, 30.6245](https://www.google.com/maps/search/?api=1&query=36.5745,30.6245) |  | dogru | Yürütücü: kayıt kaynakla aynı, nokta denizde; kaynağın yer adı ('South Aegean Sea') koordinatla çelişiyor, hangisinin yanlış olduğu bilinmiyor |
| 86 | temiz | [GBIF:5830851938](https://www.gbif.org/occurrence/5830851938) | 2025-09-14 | [35.1671, 24.4116](https://www.google.com/maps/search/?api=1&query=35.167123,24.411552) |  | dogru |  |
| 87 | temiz | [GBIF:6451689468](https://www.gbif.org/occurrence/6451689468) | 2026-07-18 | [36.2629, 29.3967](https://www.google.com/maps/search/?api=1&query=36.262947,29.39672) |  | dogru |  |
| 88 | temiz | [GBIF:4908256026](https://www.gbif.org/occurrence/4908256026) | 2024-07-01 | [36.6834, 22.3778](https://www.google.com/maps/search/?api=1&query=36.683379,22.377792) |  | dogru |  |
| 89 | silinen | [GBIF:5839950134](https://www.gbif.org/occurrence/5839950134) | 2025-09-29 | [36.1823, 29.6430](https://www.google.com/maps/search/?api=1&query=36.182283,29.643038) | [GBIF:5867896528](https://www.gbif.org/occurrence/5867896528)<br>2025-09-29 | hatali | Yürütücü: farklı gözlemciler, ~6 saat ara; fotoğraflar farklı (loş ışıkta kumda kaya yanında / aydınlıkta düz yüzey önünde); ayrı gözlemler; ikinci kontrol: 19:21 gözlemi (GBIF ve OBIS kopyası) temiz veride yok, yalnız 13:35 gözlemi kalmış |
| 90 | temiz | [GBIF:5002398510](https://www.gbif.org/occurrence/5002398510) | 2020-04-30 | [31.7659, 34.5887](https://www.google.com/maps/search/?api=1&query=31.765909,34.588653) |  | dogru |  |
| 91 | silinen | [OBIS:57f5788d-9993-4848-a1bd-369953a659fe](https://obis.org/occurrence/57f5788d-9993-4848-a1bd-369953a659fe) | 2014-10 | [34.8180, 33.6340](https://www.google.com/maps/search/?api=1&query=34.818,33.634) | [GBIF:6249861307](https://www.gbif.org/occurrence/6249861307)<br>2014-10 | dogru |  |
| 92 | temiz | [GBIF:5232886709](https://www.gbif.org/occurrence/5232886709) | 2025-06-07 | [32.8343, 34.9691](https://www.google.com/maps/search/?api=1&query=32.834273,34.969126) |  | dogru |  |
| 93 | temiz | [OBIS:c12c1cdc-ff7d-41dd-a2f6-1ffcf63458a2](https://obis.org/occurrence/c12c1cdc-ff7d-41dd-a2f6-1ffcf63458a2) | 2021-06-09 | [35.5482, 23.7245](https://www.google.com/maps/search/?api=1&query=35.548228,23.724454) |  | dogru |  |
| 94 | silinen | [OBIS:ce16faaa-f51b-41a3-8c5f-1cb5280ef7c4](https://obis.org/occurrence/ce16faaa-f51b-41a3-8c5f-1cb5280ef7c4) | 2022-08-04 | [40.0691, 23.3229](https://www.google.com/maps/search/?api=1&query=40.0690967223,23.3228809386) | [GBIF:3888750914](https://www.gbif.org/occurrence/3888750914)<br>2022-08-04 | dogru |  |
| 95 | temiz | [GBIF:6249852467](https://www.gbif.org/occurrence/6249852467) | 2020 | [36.3383, 25.4312](https://www.google.com/maps/search/?api=1&query=36.33834,25.43118) |  | dogru | Yürütücü: nokta Santorini'nin güneyinde (Vlichada); aynı noktadaki bir ORMEF kaydının yer adı 'Kalymnos' (~155 km uzak) |
| 96 | silinen | [OBIS:827f0731-7dcf-42ce-af46-50b37027aeb9](https://obis.org/occurrence/827f0731-7dcf-42ce-af46-50b37027aeb9) | 2020 | [40.6098, 26.0603](https://www.google.com/maps/search/?api=1&query=40.6098,26.0603) | [GBIF:6249855363](https://www.gbif.org/occurrence/6249855363)<br>2020 | dogru |  |
| 97 | temiz | [GBIF:6249846477](https://www.gbif.org/occurrence/6249846477) | 2020 | [35.9052, 27.8329](https://www.google.com/maps/search/?api=1&query=35.9052,27.8329) |  | emin_degil | Yürütücü: noktada kayıt yok; 1,3 km ötedeki 2020 kayıtlarının bizimki olduğu doğrulanamıyor |
| 98 | temiz | [GBIF:6249850599](https://www.gbif.org/occurrence/6249850599) | 2019-09-01 | [34.7264, 33.3362](https://www.google.com/maps/search/?api=1&query=34.7264,33.3362) |  | emin_degil | Yürütücü: yakınında aynı gün ve ayda kayıt bulunamadı |
| 99 | temiz | [GBIF:6249854158](https://www.gbif.org/occurrence/6249854158) | 2020 | [36.7762, 24.5575](https://www.google.com/maps/search/?api=1&query=36.77624,24.55746) |  | dogru | Yürütücü: nokta Kimolos'ta |
| 100 | temiz | [GBIF:6249847921](https://www.gbif.org/occurrence/6249847921) | 2016 | [34.0240, 35.5560](https://www.google.com/maps/search/?api=1&query=34.024,35.556) |  | dogru | Yürütücü: kayıt kaynakla aynı, nokta denizde; kaynağın yer adı ('Dbayeh') koordinatla çelişiyor, hangisinin yanlış olduğu bilinmiyor |
