# Veri Sözlüğü

Genel kurallar: UTF-8 · ayraç virgül · ondalık nokta · tarih `yyyy-mm-dd` (eksik kısımlar kısaltılır: `yyyy-mm`, `yyyy`) ·
koordinatlar WGS84 ondalık derece · çalışma alanı 30–41°K, 22–37°D.

## `data/temiz_kayitlar.csv` — temizlenmiş varlık kayıtları (2.077 satır: GBIF 865 · OBIS 1.177 · literatür 35; ORMEF yalnız OBIS sürümünden, #82)
Üreten: `scripts/03_temizle.py`. K2'den (#58) beri bazı kayıtlar silinmez, işaretlenir: `ilk_kayittan_once` (12 kayıt), `elle_inceleme` (6 karar; temiz veride 4 kayıt) ve `veritabaninda_esi` (13 literatür kaydı; #39). Analiz bu işaretleri kendisi süzer (Karar 3, K3).

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `kayit_id` | metin | Kaynaktaki kayıt kimliği, kaynak önekiyle: `GBIF:<key>` · `OBIS:<id>` · literatürde `LIT-<no>` (`literatur_kayitlari.csv`'deki `kayit_id`); benzersiz. Elle inceleme eşleştirmesi için | `GBIF:6249847605` |
| `kaynak` | metin | `GBIF` · `OBIS` · `LITERATUR` | `GBIF` |
| `veri_seti` | metin | Kaynaktaki veri seti kimliği (UUID); literatürde `literatur#<liste no>` | `8ce8e762-…` |
| `lat` | ondalık | 30–41 | `32.144` |
| `lon` | ondalık | 22–37 | `34.767` |
| `tarih` | metin | `yyyy`, `yyyy-mm` veya `yyyy-mm-dd` | `1991-07` |
| `yil` | tam sayı | 1991–2026 | `1991` |
| `kayit_turu` | metin | GBIF `basisOfRecord` (ör. `HUMAN_OBSERVATION`); literatürde `MATERIAL_CITATION` | `HUMAN_OBSERVATION` |
| `belirsizlik_m` | ondalık | Konum belirsizliği (m); boş olabilir; > 10.000 olan elenir | `244.0` |
| `durum` | metin | Yalnız `PRESENT` | `PRESENT` |
| `sorunlar` | metin | Kaynağın kalite bayrakları, `;` ile ayrılmış; boş olabilir. Literatürde `PTEROIS_VOLITANS_BILDIRIMI` (yayın *P. volitans* diyor) ve `KONUM_YER_ADINDAN` (koordinat yer adından) | `CONTINENT_DERIVED_FROM_COORDINATES` |
| `tarih_hassasiyeti` | metin | `gun` · `ay` · `yil` | `ay` |
| `veritabaninda_esi` | mantıksal | Yalnız literatür kayıtlarında `True` olabilir: aynı gözlem GBIF/OBIS'te de var (aynı yıl, uyumlu tarih, ≤ max(5 km, konum belirsizliği)), ama yayındaki tarih daha hassas olduğu için kopya adımında literatür kaydı tutuldu; ya da eşi kuralın eşiğinin ötesinde ve `literatur_kayitlari.csv` `veritabani_esi_elle` ile elle verildi. Eş kopya adımından **önce** aranır. **H-1** = `kaynak == LITERATUR` ve `veritabaninda_esi == False` olan kayıt sayısı (22). GBIF/OBIS kayıtlarında hep `False` (#39) | `False` |
| `ilk_kayit_bolgesi` | metin | Kaydın düştüğü ilk kayıt bölgesi (`03_temizle.py` `FIRST_RECORDS`, ilk eşleşen kutu): `Kıbrıs` · `Girit` · `Güneydoğu Ege (Onikiadalar, Muğla–Aydın kıyısı)` · `Türkiye güney kıyısı` · `Orta, batı ve kuzey Ege` · `Libya / Mısır batısı` · `Levant`; kutu dışıysa boş. Kutular ve kaynaklar: `docs/veri-kaynaklari.md` | `Girit` |
| `ilk_kayit_yili` | tam sayı | Bölgede yayımlanmış en erken gözlem yılı (sayfa numaralı kaynakla); bölge kaynaksızsa (`Libya / Mısır batısı`) ya da kutu dışıysa boş | `2015` |
| `ilk_kayittan_once` | mantıksal | `True` = `yil` < `ilk_kayit_yili` (tarih hatası olabilir). Kayıt silinmez; ana analizde kullanılıp kullanılmayacağı Karar 3 ile belirlenir | `False` |
| `elle_inceleme` | metin | `data/raw/elle_inceleme.csv`'deki karar: `hata` (cephe hesaplarından çıkar) · `konum_kaba` (kayıt gerçek, konum kaba); kararı verilmemiş kayıtta boş | `hata` |

## `data/yokluk_kayitlari.csv` — gerçek yokluk kayıtları (9 satır)
`temiz_kayitlar.csv` ile aynı alanlar + `tekrar_sayisi` (tam sayı, aynı noktadaki tekrar eden yokluk kaydı sayısı). `durum` = `ABSENT`. Kayıtlar, var kayıtlarıyla aynı konum adımlarından (koordinat, çalışma alanı, enlem = boylam, belirsizlik, kara) geçer.

## `data/yokluk_ozeti.csv` — yokluk kayıtlarının temizleme adımları (8 satır)
Üreten: `scripts/03_temizle.py`. Alanlar `temizleme_ozeti.csv` ile aynı (`adim`, `elenen`, `kalan`). İlk satır ham yokluk satırı sayısı (108), son satır tekrar sayımları birleştirildikten sonraki ziyaret sayısı (9).

## `data/yayilim_cephesi.csv` — yıllık yayılım cephesi (15 satır, 2012–2026)
Üreten: `scripts/04_analiz.py`. Hücre = 0,25° deniz hücresi; o yıla kadar en az bir kayıt düşen hücreler "işgal edilmiş" sayılır. Girdi: `hata` ve `ilk_kayittan_once` işaretli kayıtlar çıkarılmış temiz kayıtlar (Karar 1, 3). Satır, işgal edilmiş hücre sayısı 5'e ulaştığı yıldan başlar. Yöntemin gerekçesi: `docs/analiz-yontem-notu.md`.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `yil` | tam sayı | 2012–2026 | `2013` |
| `n` | tam sayı | O yıla kadarki toplam kayıt | `25` |
| `kuzey_cephe` | ondalık | **Eski ölçüm**, yalnız karşılaştırma için: işgal edilmiş hücrelerin enlem 95. yüzdeliği (°K). Hücre doldukça güneyde sabit kalır (K1) | `36.89` |
| `bati_cephe` | ondalık | İşgal edilmiş hücrelerin boylam 5. yüzdeliği (°D). **Batı cephesi 2019'da çalışma alanı sınırına (22°D) dayandı; bu sütundan hız ölçülmez** (Karar 2) | `27.525` |
| `hucre` | tam sayı | İşgal edilmiş hücre sayısı | `12` |
| `kuzey_oncu` | ondalık | **Ana ölçüm 1 (öncü):** işgal edilmiş hücrelerin en kuzeydeki 5'inin ortalama enlemi (°K) | `36.225` |
| `yerlesik_hucre` | tam sayı | O yıla kadar en az iki ayrı yılda kaydı olan hücre sayısı | `1` |
| `kuzey_yerlesik` | ondalık | **Ana ölçüm 2 (yerleşik):** bu hücrelerin en kuzeydeki 5'inin ortalama enlemi; 5'ten az hücre varsa boş | `39.975` |
| `ege_hucre`, `ege_yerlesik_hucre` | tam sayı | Aynı sayımlar yalnız Ege şeridinde (23–27,5°D) | `128` |
| `ege_kuzey_p95`, `ege_kuzey_oncu`, `ege_kuzey_yerlesik` | ondalık | Eski ölçüm ve iki ana ölçüm yalnız Ege şeridinde | `39.4375` |
| `tam_yil` | mantıksal | `False` = eksik yıl (en son kaydın yılı; veri o yıl içinde indirildi). Eksik yıl tabloda ve şekilde görünür, hıza girmez | `False` |

## `data/temizleme_ozeti.csv` — temizleme adımları, toplam ve kaynak bazında (56 satır = 14 adım × 4)
Önce `TOPLAM` satırları, sonra aynı adımlar `GBIF`, `OBIS`, `LITERATUR` için. Her adımda kaynakların `elenen`, `kalan` ve `isaretlenen` toplamı `TOPLAM` satırına eşittir. Adı "— işaretlendi (silinmedi)" ile biten adımlar kayıt silmez (`elenen` = 0); kaç kaydın işaretlendiği `isaretlenen`'dedir.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `kaynak` | metin | `TOPLAM` · `GBIF` · `OBIS` · `LITERATUR` | `LITERATUR` |
| `adim` | metin | Adımın açıklaması, uygulama sırasıyla | `Konum belirsizliği > 10 km` |
| `elenen` | tam sayı | Bu adımda çıkan kayıt | `58` |
| `kalan` | tam sayı | Adımdan sonra kalan kayıt | `5921` |
| `isaretlenen` | tam sayı | İşaretleyen adımda işaretlenen kayıt; öteki adımlarda 0 | `12` |

## `data/raw/` — ham veri (yalnız script'ler üretir)

| Dosya | Üreten | İçerik |
|---|---|---|
| `gbif.csv` | `01_indir.py` | GBIF resmi indirmesi (DOI 10.15468/dl.8yec2h), 3.162 satır, `key`'e göre sıralı. Alanlar aşağıda |
| `gbif_<anahtar>.zip` | `01_indir.py` | GBIF'in gönderdiği zip; repoya girmez |
| `obis.csv` | `01_indir.py` | OBIS kayıtları (dondurulmuş, 2026-10-31). Alanlar: `id`, `dataset_id` (OBIS veri seti), `decimalLatitude`, `decimalLongitude`, `eventDate`, `date_year` (yıl), `basisOfRecord`, `coordinateUncertaintyInMeters`, `occurrenceStatus`, `flags` (OBIS kalite işaretleri, `;` ile), `institutionCode`, `recordedBy` |
| `tuzluluk.csv` | `ek_degiskenler.py` | WOA23 (2015–2022, 0,25°) yüzey tuzluluğu, çalışma alanı kesiti: `lat`, `lon`, `tuzluluk` (PSU); 1.221 satır |
| `klorofil.csv` | `ek_degiskenler.py` | ESA OC-CCI v6.0 pikselleri: `lat`, `lon`, `log_klorofil` (2016–2025 aylık log10 ortalaması), `ay_sayisi` (geçerli ay, ≤ 120); 47.546 satır |
| `hedef_grup_gbif.csv`, `hedef_grup_obis.csv` | `arka_plan.py` | Hedef-grup kayıtları (19 kıyı balığı, 2016–2025, aslan balığının veri setleri; #17). 9.625 + 3.192 satır, `kayit_id`'ye göre sıralı; dondurulmuş. Alanlar: `kayit_id`, `tur`, `veri_seti`, `lat`, `lon`, `tarih_ham`, `yil`, `kayit_turu`, `belirsizlik_m`, `durum`, `gozlemci_ozet` (gözlemci adının SHA-1 özetinin ilk 10 karakteri; ad yazılmaz; bilinmiyorsa boş) |
| `literatur_kayitlari.csv` | elle (PDF'lerden, #5) | Yayınlardan çıkarılan görülme kayıtları. Alanlar aşağıda |
| `elle_inceleme.csv` | elle (Yürütücü kararı) | Elle incelenip karar verilen kayıtlar; `03_temizle.py` bunları silmez, `elle_inceleme` sütununda işaretler. Alanlar aşağıda |
| `sst.csv` | `02_sicaklik.py` | NOAA CoralTemp aylık SST: `yil`, `ay`, `lat`, `lon`, `sst` (°C), 12 ay, 1985-01 – 2026-11, 0,25° alt örneklem (kara boş) |
| `derinlik.csv` | `05_degiskenler.py` | Hücre başına derinlik (ETOPO 2022; sütunlar eksikse `05` ETOPO'dan yeniden üretir). Kare ölçüleri: `derinlik_m` (karedeki deniz noktalarının medyanı; tamamı kara olan karede boş), `sig_pay_30m/50m/100m` (karedeki bütün noktalar içinde 0–30/50/100 m deniz noktası oranı; ilk tanım, #89). Toplama alanı: `sig_nokta_30m/50m/100m` (yalnız SST'li deniz hücrelerinde; kıyı tanımı, #89) |

### `data/raw/gbif.csv` alanları
Kaynak: GBIF Simple CSV. `01_indir.py` iki sütunun adını değiştirir (`gbifID` → `key`, `issue` → `issues`), gerisi GBIF'teki adıyla durur.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `key` | tam sayı | GBIF kayıt numarası (`gbifID`); benzersiz | `6159737369` |
| `datasetKey` | metin | Veri seti kimliği (UUID) | `6c8d87be-…` |
| `decimalLatitude` | ondalık | 30–41 | `32.839739` |
| `decimalLongitude` | ondalık | 22–37 | `34.995803` |
| `eventDate` | metin | ISO 8601 tarih; saat ya da aralık içerebilir; boş olabilir | `2026-02-05T10:14:21` |
| `year`, `month` | tam sayı | Gözlem yılı ve ayı; boş olabilir | `2026`, `2` |
| `basisOfRecord` | metin | Kayıt türü | `HUMAN_OBSERVATION` |
| `coordinateUncertaintyInMeters` | ondalık | Konum belirsizliği (m); boş olabilir | `4.0` |
| `countryCode` | metin | ISO 3166-1 iki harf | `CY` |
| `occurrenceStatus` | metin | `PRESENT` · `ABSENT` | `PRESENT` |
| `issues` | metin | GBIF kalite bayrakları, `;` ile ayrılmış (`issue`) | `COORDINATE_ROUNDED;…` |
| `institutionCode` | metin | Kurum kısaltması | `iNaturalist` |
| `recordedBy` | metin | Gözlemci adı; boş olabilir | — |

### `data/raw/literatur_kayitlari.csv` alanları
Kaynak: `docs/literatur-listesi.md`'deki yayınların PDF'leri. **Script üretmez, elle çıkarılır** (`data/raw/` kuralının tek istisnası); her satır yayındaki yerine (`yayindaki_yer`) göre kontrol edilebilir. Bir satır = bir yayındaki bir gözlem (yer + tarih). Yayında olmayan bilgi boş bırakılır; uydurma koordinat ya da tarih yoktur.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `kayit_id` | metin | `LIT-` + üç hane; benzersiz | `LIT-001` |
| `liste_no` | tam sayı | `docs/literatur-listesi.md`'deki yayın numarası | `1` |
| `kaynak_kunye` | metin | Kısa künye (yazar, yıl, dergi, cilt) | `Turan vd. 2014, J. Black Sea/Medit. Environ. 20(2)` |
| `yayindaki_yer` | metin | Bilginin PDF'teki yeri: PDF sayfası (`s.`), bölüm, şekil/tablo | `s.2 Gereç ve Yöntem; Şekil 1` |
| `yer_adi` | metin | Yayında geçen yer adı | `İskenderun Körfezi (Kaleköy), Hatay` |
| `lat`, `lon` | ondalık | WGS84 ondalık derece; derece-dakika-saniye yayında öyleyse çevrildi | `36.28333`, `35.76667` |
| `tarih` | metin | `yyyy`, `yyyy-mm` veya `yyyy-mm-dd`; yayın yalnız tarih aralığı veriyorsa boş | `2014-04-13` |
| `belirsizlik_m` | tam sayı | Konum belirsizliği (m). Saniyeli koordinat 50 · ondalık 3+ hane 50–100 · dakikalı ya da 2 haneli 1.000 · yer adından 2.000–30.000 (adın kapsadığı alana göre). Yer adından konumlananlar OpenStreetMap (Nominatim) ile kontrol edildi (2026-11-06, #38; H3 kayıtları 2026-11-28, #8) | `1000` |
| `derinlik_min_m`, `derinlik_max_m` | ondalık | Yayındaki derinlik (m); tek değer verilmişse ikisi aynı; "< 15 m" gibi üst sınırda yalnız `max` dolu; yoksa boş | `25` |
| `birey_sayisi` | tam sayı | Gözlenen/yakalanan birey; yayında yoksa boş | `1` |
| `konumlama` | metin | `yayindaki_koordinat` · `yer_adindan` (nasıl yapıldığı `not`'ta) | `yer_adindan` |
| `bildirilen_tur` | metin | Yayının bildirdiği tür adı | `Pterois volitans` |
| `volitans_bildirimi` | mantıksal | `TRUE` = yayın *P. volitans* (ya da karışık) bildiriyor. Yürütücü kararıyla (2026-11-06) analize alınır; işaret duyarlılık analizi için durur | `FALSE` |
| `not` | metin | Konumlama yöntemi, av aracı, çelişkiler | `Kişisel bildirim (Önder Mogol) …` |
| `veritabani_esi_elle` | metin | Kuralın (aynı yıl, ≤ max(5 km, belirsizlik)) yakalayamadığı, elle bulunmuş GBIF/OBIS eşinin `kayit_id`'leri, `;` ile; çoğu satırda boş. Doluysa kayıt H-1'e sayılmaz, silinmez (#39) | `GBIF:6249856425` |

## Metrikler (`data/sonuclar.json`)

| Metrik | Formül | Neyi ölçer |
|---|---|---|
| `kuzey_oncu_hiz`, `kuzey_yerlesik_hiz` | `kuzey_oncu ~ yil` / `kuzey_yerlesik ~ yil` doğrusal regresyon eğimi × 111 km; `{km_yil, r2, yillar}` | Kuzeye yayılım hızı (öncü kenar / tutunulmuş alanın kenarı) |
| `ege_kuzey_oncu_hiz`, `ege_kuzey_yerlesik_hiz` | Aynısı yalnız Ege şeridinde | Ege'deki kuzey yayılımı |
| `eski_kuzey_p95_hiz` | Eski ölçümle (`kuzey_cephe`) aynı kural | Karşılaştırma |
| `*_son_enlem` | Ölçümün son tam yıldaki değeri (°K) | Cephenin bugünkü yeri |
| `h3_hiz_araliklari` | `scripts/yayilim.py`'nin özeti (H-3, #13): `tekrar` (1.000), `tohum` (0), `girdi_izi`, `durum`, `kaynak`; `kuzey_oncu` ve `kuzey_yerlesik` için `km_yil`, `yillar`, `aralik95_hucre` (hücreler yeniden örneklenir), `aralik95_veri_seti` (veri setleri yeniden örneklenir), `dusen_tekrar_hucre`, `dusen_tekrar_veri_seti` (hızın hesaplanamadığı tekrar). `04` bu anahtarı yalnız `girdi_izi` eşleşirse `data/yayilim_belirsizlik.json`'dan taşır; eşleşmezse `durum` = `bayat`/`eksik` ve sayı yazılmaz | Hızın belirsizliği (km/yıl, %95 yüzdelik aralık) |
| `h4_olcut_karsilastirmasi` | `scripts/olcutler.py`'nin özeti (H-4, H1; #15). Ana kıyı tanımı, 2013–2025: `karar` (`en_iyi`/`ayirt_edilemedi`), `secilen_olcut`, `ikinci_olcut`, `ilk_iki_delta_aic`, `delta_aic` (altı ölçüt, en iyiye göre), `blok_secilen_en_iyi_orani`, `kis_minus_yillik_delta_aic` ve `kis_minus_yillik_blok_ge2_orani`, `esik_kis_min_C` (olasılığın 0,5'i geçtiği kış minimumu) + `esik_blok_aralik95` + `esik_hucre_aralik95`, `esik_notu`, `h4_olcut_sayisi_hedefi`, `h4_esik_hedefi`, `h1_kis_yillik_ortalamadan_iyi`, `h1_izoterm_15_15_5`, `kiyi_tanimina_duyarli`; ayrıca `girdi_izi`, `durum`, `kaynak`, `tekrar`, `tohum`. `04` bu anahtarı yalnız `girdi_izi` eşleşirse `data/olcut_karsilastirma.json`'dan taşır; eşleşmezse `durum` = `bayat`/`eksik`, sayı yazılmaz. **Eşik 17,21 °C dayanma sınırı değildir**; `esik_C` (14,5 °C, 5. yüzdelik) ile karıştırılmamalı | Hangi sıcaklık ölçütünün yayılımla en iyi ilişkili olduğu ve eşiği |
| `h4_yil_yil_esik_sonradan` | **Sonradan eklendi** (yöntemde yoktu): her yıl ayrı kurulan kış minimumu modelinin `esik_C`, `blok_aralik95`, `bant_15_15_5`, `gecerli`; `levant_uzakligi` (uzaklık ve uzaklık + yıl eklenince `karar`, `en_iyi`, `kis_minus_yillik_delta_aic`). H-4 ile aynı iz kuralı (girdi değişirse `null`) | Havuzlanmış eşiğin yıla ve kaynağa uzaklığa duyarlılığı |
| `kirilma_yili` | Tek kırılmalı parçalı regresyon (#14): `yil` (kalan kareler toplamını en küçük yapan kırılma), `aralik95` (profil aralığı, bağımsızlık varsayar), `davies_p` (Davies 2002, t'li), `p_permutasyon` (yıllık ilerlemeler karıştırılarak, 10.000 kez), öncüde `permutasyon_gucu_durus` (gerçek duruşu yakalama oranı). H-3 ile aynı kural: girdi değişirse `null` | Cephe hızının değişmiş olabileceği en uygun yıl ve kanıtın gücü (kırılma anlamlı değil; "durduğu yıl" diye okunmaz). `aralik95` üst ucu arama aralığının sınırına (2023) dayanıyor |
| Hız aralığı kuralı | Başlangıç = ölçümün dayandığı hücre sayısının ilk kez 10'a ulaştığı yıl; bitiş = `son_tam_yil` (en son kaydın yılı − 1) | Aralığın sonuca bakılarak seçilmemesi |
| `hiz_araliklari` | 2011–2016 başlangıçlı, en az 6 yıllık bütün aralıklarda hız (km/yıl); son sütun eksik yılı da içerir | Hızın aralık seçimine duyarlılığı |
| `duyarlilik_*` | Aynı hesaplar yalnız `gun`/`ay` hassasiyetli kayıtlarla | Tarih belirsizliğinin etkisi |
| `bati_not` | Metin | Batı hızı ölçülmez (Karar 2) |
| `isgal_edilen_hucre_ilk`, `isgal_edilen_hucre_son` | Cephe tablosunun ilk ve son yılındaki kayıtlı hücre sayısı, "sayı (yıl)" metni | İstilanın kapladığı hücre sayısı |
| `ege_enlem_kis_sst` | Ege'de (23–27°D) son dönem (2016–2025) enlem başına ortalama kış SST'si, 36–41°K | Kuzeye doğru kış soğuması |
| `girdi_kayit_sayisi`, `hucreye_baglanamayan_kayit` | Temiz kayıt sayısı; hiçbir deniz hücresine 0,3°'den yakın olmayan kayıt | Sessiz düşme olmasın |
| `cikarilan_hata_kaydi`, `cikarilan_ilk_kayittan_once`, `konum_kaba_kayit_dahil`, `analiz_kayit_sayisi` | İşaret sayıları ve ana analize giren kayıt. Sayımlar **hücreye bağlanan** kayıtlar arasında yapılır: temiz dosyada `ilk_kayittan_once` = 12, ama biri hiçbir deniz hücresine bağlanamadığı için (`hucreye_baglanamayan_kayit`) `cikarilan_ilk_kayittan_once` = 11 | Karar 1 ve 3'ün uygulanışı |
| `ilk_kayittan_once_dahil` | Ana sonuçların `ilk_kayittan_once` kayıtları da katılarak hesaplanmış hâli (`hata` yine dışarıda) | Karar 3'ün etkisi |
| `sicakliksiz_kayit`, `sicakliksiz_kayit_yillari` | Yılı için sıcaklık verisi olmayan kayıt sayısı (yıllara göre) | Sessiz düşme olmasın |
| `kiyi_hucre_sayisi`, `deniz_hucre_sayisi` | Kıyı hücresi = merkezi en yakın kara pikseline (kara maskesi) ≤ 25 km **ve** `sig_nokta_50m` ≥ 1 olan deniz hücresi (#89; tanım `docs/analiz-kiyi-tanimi.md`) | Kıyı filtresi |
| `cephe_hucreleri_kis_sst` | Son tam yıldaki yerleşik cephenin 5 hücresinin 2016–2025 ortalama kış SST'si: en düşük, medyan, en yüksek | Cephenin oturduğu sıcaklık |
| `kis_isinma_C_10yil`, `yaz_isinma_C_10yil` | Bölge ortalaması SST'nin yıla regresyonu × 10. `kis` = Şubat–Mart minimumu, `yaz` = Ağustos; bölge ortalaması = bütün deniz hücrelerinin eşit ağırlıklı ortalaması | Isınma eğilimi (°C/10 yıl) |
| `kis_isinma_C_10yil_aralik95`, `yaz_isinma_C_10yil_aralik95` | Aynı eğimin %95 güven aralığı `[alt, üst]`, Newey–West standart hatasıyla (Bartlett, `isinma_nw_gecikme` yıl, n/(n−2) düzeltmesi, t dağılımı) | Eğilimin belirsizliği (ana sonuç) |
| `kis_isinma_C_10yil_duz_aralik95`, `yaz_isinma_C_10yil_duz_aralik95` | Aynı eğimin düz (en küçük kareler) regresyon %95 aralığı | Karşılaştırma |
| `kis_isinma_artik_bagimlilik`, `yaz_isinma_artik_bagimlilik` | Eğilimden sapmaların bir yıl gecikmeli özilişkisi (−1 ile 1; 0 = yıllar birbirinden bağımsız) | Ardışık bağımlılık |
| `isinma_yillari`, `isinma_nw_gecikme` | Eğilimin hesaplandığı yıllar; gecikme = 4·(n/100)^(2/9), aşağı yuvarlanır (n = yıl sayısı) | Hesabın ayarları |
| `kiyi_kayitli_hucre`, `kiyi_arkaplan_hucre` | Nişe giren kayıtlı kıyı hücresi ve arka plan kıyı hücresi sayısı | Termal niş, hücre düzeyi |
| `hucre_kis_sst_p05`, `_medyan`, `hucre_kis_sst_p05_aralik95` | Kayıtlı her kıyı hücresi bir kez: kayıt yıllarındaki kış minimum SST ortalaması; 5. yüzdelik, medyan ve hücreler yeniden örneklenerek (1.000 kez, tohum 0) %95 aralığı | Termal niş |
| `arkaplan_kis_sst_medyan`, `mannwhitney_p` | Bütün kıyı hücrelerinin 2016–2025 ortalaması; Mann–Whitney hücre düzeyinde | Kayıtlı hücreler arka plandan sıcak mı |
| `esik_C` | `hucre_kis_sst_p05`'in 0,5 °C'ye yuvarlanmışı | Kayıtlı kıyı hücrelerinin kış alt ucu; yayılımı sınırlayan sıcaklık **değil** (#43) |
| `eski_kayit_kis_sst_p05`, `eski_kayit_kis_sst_medyan`, `eski_mannwhitney_p`, `eski_esik_C` | Eski yöntem: her kayıt ayrı, bütün deniz | Karşılaştırma |
| `esik_ustu_alan_erken`, `_son` | Kış SST'si eşiğin üstünde olan deniz alanı yüzdesi | Uygun alanın büyümesi |
| `auc_lojistik`, `auc_rastgele_orman`, `model_hucre_sayisi`, `model_var_hucre` | Mekânsal gruplu (2° blok) çapraz doğrulamada ROC AUC, **yalnız kıyı hücreleri**; hattın **tek** `GroupKFold` bölümlemesi (bölümlemeye çok duyarlı, karşılaştırma için) | Basit modelin başarısı (ön çalışma) |
| `auc_lojistik_rastgele_bolum`, `auc_rastgele_orman_rastgele_bolum` | **Ana AUC (#89):** 2°'lik bloklar her tekrarda 5 bölüme rastgele dağıtılır (`04_analiz.model_auc_random`, tohum 0; lojistik 300, orman 100 tekrar). `ortanca`, `aralik95` (2,5 ve 97,5. yüzdelik), `tekrar`. Eğitimde ya da sınamada tek sınıf kalan bölüm atlanır | Basit modelin başarısı, bölümlemeye dayanıklı |
| `eski_auc_*`, `eski_model_*` | Aynısı bütün deniz hücreleriyle (eski yöntem, **bugünkü** kayıtlarla yeniden hesaplanır; `analiz-yontem-notu.md`'deki K3 öncesi 0,517 / 0,656 değerleriyle aynı şey değildir) | Karşılaştırma |

## `data/sicaklik_degiskenleri.csv` — hücre × yıl sıcaklık değişkenleri (115.290 satır = 2.745 hücre × 42 yıl, 1985–2026)

`scripts/05_degiskenler.py` üretir (#10, #11). Girdi `data/raw/sst.csv`, `data/raw/derinlik.csv`, `data/kara_maskesi.npz`.

| Sütun | Anlamı | Birim |
|---|---|---|
| `yil` | Yıl | yıl |
| `lat`, `lon` | 0,25° hücrenin merkezi (`sst.csv` ile aynı ızgara). Sıcaklık değerleri merkezdeki 5 km'lik pikseldendir | ondalık derece |
| `kis_min` | Kış minimumu: Şubat ve Mart aylık ortalamalarının küçüğü. İki aydan biri eksikse **boş** | °C |
| `kis_ay_sayisi` | Dolu kış ayı sayısı (0–2) | adet |
| `yillik_ort` | 12 aylık ortalamanın ortalaması (aylar eşit ağırlıklı). 12 ay tam değilse **boş** | °C |
| `agustos_ort` | Ağustos aylık ortalaması | °C |
| `ay_ustu_14c`, `ay_ustu_15c`, `ay_ustu_16c` | Aylık ortalaması 14 / 15 / 16 °C'nin **üstünde** (>) olan ay sayısı. 12 ay tam değilse **boş**. Eşik seçilmedi; karşılaştırma H5'te (#15) | adet (0–12) |
| `ay_sayisi` | O yıl dolu ay sayısı (kara 0; 2026'da 11) | adet |
| `derinlik_m` | Hücre karesindeki deniz noktalarının medyan derinliği (ETOPO 2022); yıldan yıla değişmez. Kara hücrelerinde boş. Dik kıyılarda kıyı hücresi de derin çıkar: kıyının sığ kısmını göstermez | metre (artı) |
| `sig_nokta_50m` | Hücrenin **toplama alanındaki** 0–50 m (−50 ≤ z < 0) ETOPO 2022 deniz noktası sayısı. Toplama alanı: kayıtlarla aynı kural (`04_analiz.nearest_cell`: en yakın hücre merkezi, < 0,3°). Hiçbir hücre merkezini içermeyen kapalı z < 0 bölgeleri (8 komşuluk; lagün, kara çukuru) sayılmaz. Kıyı tanımında kullanılır (#89). Kara hücrelerinde boş | adet |
| `sig_pay_50m` | İlk tanım (#89, ön kayıt; artık duyarlılık): hücre karesindeki bütün ETOPO noktaları (kara dahil) içinde 0–50 m deniz noktalarının oranı. Kara hücrelerinde boş | oran (0–1) |
| `kiyi` | 1 = kıyı hücresi: `04_analiz.coastal_cells` tanımı (deniz hücresi, merkezi karaya en fazla 25 km **ve** `sig_nokta_50m` ≥ 1; #89) | 0/1 |

**Boş değer (bütün satırlar / yalnız deniz hücreleri):** `kis_min`, `agustos_ort`, `derinlik_m`, `sig_nokta_50m`, `sig_pay_50m` %50,97 / %0; `yillik_ort` ve üç eşik sütunu %52,13 / %2,38 (deniz hücrelerindeki boşluk yalnız 2026: Aralık henüz yok); öbür sütunlar %0. Kara hücresi 1.399, deniz 1.346, kıyı 351 (yalnız 25 km ölçütüyle 376; #89).
**Tek tanım:** `04_analiz.py` kış minimumunu ve Ağustos ortalamasını bu dosyadan okur (`kis_min`, `agustos_ort`), kendisi hesaplamaz; `olcutler.py` altı ölçütün hepsini buradan okur. Hat sırası: `03` → `05` → `yayilim_bandi` → `04` → `yayilim` → `olcutler`; Şekil 6 `olcutler`'in dosyasından çizildiği için `olcutler` sayıları değiştirirse `04` bir kez daha çalıştırılır.

## `data/olcut_karsilastirma.json` — sıcaklık ölçütlerinin karşılaştırması (#15)
Üreten: `scripts/olcutler.py` (`04`'ten sonra, ~1,5 dk). Yöntem (sonuçlardan önce yazıldı) ve sonuçlar: `docs/analiz-olcutler.md`. Özeti `sonuclar.json`'a `h4_olcut_karsilastirmasi` ve `h4_yil_yil_esik_sonradan` olarak geçer.

| Anahtar | İçerik |
|---|---|
| `yontem`, `olcutler`, `yil_araligi`, `bootstrap_tekrar`, `tohum`, `girdi_izi` | Altı ölçüt; 2013–2025; 1.000 tekrar, tohum 0; girdinin izi (`olcutler.girdi_izi`: analize giren kayıtların hücre × yıl × tarih hassasiyeti, hücre koordinatları, 1991–2025 sıcaklık ölçütleri, dört kıyı kümesi, yöntemin sabitleri; satır sonu sabit) |
| `tanimlar` | Dört kıyı tanımı (`ana`, `yalniz_25km`, `ilk_tanim_yuzde5`, `marmarasiz`). Her biri: `hucre`, `satir`, `ulasti_satir`, `modeller` (ölçüt başına `aic`, `delta_aic`, `b1` (eğim, °C ya da ay başına), `esik`, `gecerli`, `yakinsadi`, `uc_olasilik`), `siralama`, `karar`, `en_iyi`, `ilk_iki_delta_aic`, `h1_kis_vs_yillik`, `bootstrap_blok_2_derece` ve `bootstrap_hucre` (en iyi çıkma oranları, ΔAIC ≥ 2 oranı, kış − yıllık farkı, eşik aralıkları ve tanımsız oranı, geçersiz tekrar oranı), `hedefler` (H-4 ve H1 sonuçları) |
| `duyarlilik_1991_2025`, `duyarlilik_gun_ay_hassasiyeti`, `duyarlilik_yil_eklenmis` | Ana tanımla duyarlılıklar (bootstrap'siz) |
| `sonradan_eklenen_denetimler` | Yöntemde yoktu: `yil_yil_kis_min_esigi` (yıl başına `esik`, `blok_aralik_95`, `bant_15_15_5`, `ortusen_ulasilmamis` = en soğuk ulaşılmış hücreden sıcak ulaşılmamış hücre sayısı, `uc_olasilik`) ve `levant_uzakligi` (33,9°K 35,5°D'ye büyük daire uzaklığıyla modeller, 2025 kesiti) |
| `tanima_duyarli`, `tanimlara_gore_karar` | Kazanan ölçüt kıyı tanımına göre değişiyor mu |

`uc_olasilik`: bir tahmin olasılığı 1e-8'den uçsa model geçersiz sayılır (ön kayıtta "ayrışma denetimi"). Gerçek ayrışmayı kanıtlamaz; sınıflar örtüşürken dik bir eğimde de tetiklenir.

## `data/yayilim_belirsizlik.json` — hız aralıkları ve kırılma yılı (#13, #14)
Üreten: `scripts/yayilim.py` (`04`'ten sonra çalışır, ~4 dk). Yöntem ve kararlar: `docs/analiz-yayilim.md`. Özeti `sonuclar.json`'a `h3_hiz_araliklari` ve `kirilma_yili` olarak geçer.

| Anahtar | İçerik |
|---|---|
| `tekrar`, `tohum`, `son_tam_yil`, `pencere`, `nokta_km_yil`, `girdi_izi` | Bootstrap ayarları; hız penceresi ve nokta tahmini (km/yıl); girdinin izi (`04_analiz.input_fingerprint`: hücre × yıl × veri seti tablosu, hücre koordinatları, kural sabitleri) |
| `hucre`, `veri_seti` | Ana aralıklar. Her ölçüm için `tekrar`, `dusen`, `dusen_orani`, `nokta`, `aralik95`, `ortanca`, `ortalama`, `ortanca_eksi_nokta`, `yanli` (ortanca−nokta farkı yarı genişliğin %10'unu geçerse `true`) |
| `hucre_duyarlilik_sabit_pencere`, `hucre_duyarlilik_kopyalar_tek`, `veri_seti_duyarlilik_ormef_iki_birim`, `veri_seti_ormef_icinde`, `veri_seti_ormef_disinda`, `veri_seti_tohum_duyarliligi` | Duyarlılıklar (aynı alanlar; tohum duyarlılığında `[alt, üst, düşen]`) |
| `veri_seti_birim_sayisi`, `veri_seti_ormef_cekilen_tekrar`, `veri_seti_duyarlilik_ormef_iki_birim_ormef_hic_yok` | Sayılar |
| `caba_esitleme` | Çaba eşitleme duyarlılığı (#43; `docs/analiz-yayilim.md` §1.5): `k` (20, 40, 80, 150), `tekrar` (200); her K (`"20"` …) ve ölçüm için `summarize` alanları (`nokta` = tam veriyle hız) | Hızın gözlem miktarına duyarlılığı (km/yıl) |
| `biri_disarida` | Her büyük birim (≥ 10 kayıt) ve en büyük iki birim birlikte çıkarılınca hız: `kayit`, `kuzey_oncu`, `kuzey_yerlesik` |
| `kirilma` | Ölçüm başına `kirilma`, `aralik95`, `aralik_sinira_dayandi`, `arama_araligi`, `once_km_yil`, `sonra_km_yil`, `davies_p`, `en_buyuk_t`, `p_bagimsiz_benzetim`, `p_permutasyon`, `artik_ozilisk_1`, `durbin_watson`, `n_yil`; öncüde `permutasyon_gucu` (üç senaryoda p < 0,05 oranı) |
| `caba` | Yıllık gözlem çabası: `kayit`, `ormef_kayit`, `yeni_hucre`, `kuzey_kayit`, `kuzey_hucre`, `kuzey_yeni_hucre` (kuzey şerit: `kuzey_serit_alt_enlem` = 2025 öncü enlemi − 1°) |

## `data/yayilim_bandi.csv` — Şekil 2'nin bandı (#16)
Üreten: `scripts/yayilim_bandi.py` (`04`'ten önce, ~2 dk); `04` yalnız `girdi_izi` uyarsa okur. Satır = ölçüm (`kuzey_oncu`, `kuzey_yerlesik`) × hız penceresindeki yıl. `yayilim.boot_cells` ile aynı çekilişler (1.000 tekrar, tohum 0).

| Sütun | İçerik |
|---|---|
| `olcum`, `yil` | Ölçüm ve yıl |
| `dogru`, `dogru_alt`, `dogru_ortanca`, `dogru_ust` | Gözlenen eğim doğrusunun o yıldaki değeri ve tekrarlarda uydurulan doğruların 2,5 / 50 / 97,5. yüzdeliği (°K; Şekil 2'deki bant) |
| `cephe`, `cephe_alt`, `cephe_ortanca`, `cephe_ust` | Gözlenen cephe enlemi ve tekrarlardaki yüzdelikleri (°K; Şekil 2'deki çubuklar) |
| `hiz`, `hiz_alt`, `hiz_ust` | Hız ve hücre düzeyi %95 aralığı (km/yıl; `h3_hiz_araliklari` ile aynı) |
| `tekrar`, `tohum`, `girdi_izi` | Ayarlar ve girdinin izi (`04_analiz.input_fingerprint`) |

## `data/arka_plan_hucre.csv` — kıyı hücresi başına gözlem çabası (#17; 351 satır)
Kıyı hücreleri ana tanımla (`04_analiz.py`, `coastal_cells`). Bütün sayılar 2016–2025.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `cell` | tamsayı | Hücre numarası (`04_analiz.py`, `cell_climate`) | `823` |
| `lat`, `lon` | ondalık | Hücre merkezi, 0,25° ızgara | `35.525`, `25.025` |
| `bolge` | metin | Kaba kıyı bölgesi (`arka_plan.py`, `bolge`; yalnız raporlama). Marmara `olcutler.py` ile aynı | `Girit` |
| `hedef_grup_kayit` | tamsayı | Gözlem çabası: hücredeki temiz hedef-grup kaydı, ≥ 0 | `100` |
| `hedef_grup_tur` | tamsayı | Hücrede kaydı olan hedef-grup türü, 0–19 | `17` |
| `hedef_grup_yabanci_kayit` | tamsayı | `hedef_grup_kayit`'ın yabancı (Kızıldeniz kökenli) 9 türden gelen kısmı | `55` |
| `aslan_baligi_kayit` | tamsayı | Hücredeki aslan balığı kaydı (`filter_records` sonrası, 2016–2025) | `18` |
| `arka_plan` | 0/1 | 1 = `hedef_grup_kayit` > 0 (hücre düzeyi arka plan) | `1` |

## `data/arka_plan.csv` — arka plan noktaları (#17; 10.000 satır)
Temiz hedef-grup kayıtlarından tohum 0 ile çekilir; kayıt 10.000'den azsa yerine koyarak (bugün 8.287 kayıt, yani yerine koyarak). Aynı kayıt birden çok satırda olabilir.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `kayit_id` | metin | `GBIF:<key>` ya da `OBIS:<id>` (ham dosyadaki) | `GBIF:1261941388` |
| `tur` | metin | Hedef-grup türü | `Epinephelus marginatus` |
| `lat`, `lon` | ondalık | Kaydın kendi koordinatı | `35.4168`, `25.0192` |
| `cell` | tamsayı | Bağlandığı kıyı hücresi | `823` |

## `data/arka_plan_ozeti.csv` — hedef-grup eleme adımları (#17; 12 satır)
Alanlar: `adim`, `elenen`, `kalan` (`temizleme_ozeti.csv`'deki gibi).

## `data/model_sonuclari.json` — model karşılaştırması (#18)
Tasarım `docs/analiz-model.md` §2. Üst düzey: `degiskenler`, `tekrar` (200), `tohum` (0), `h5` (`en_iyi_model`, `auc_ortanca`, `esik` 0,75, `tuttu`), ve `marmarali` / `marmarasiz`. Bu ikisinin içinde hücre sayıları (`kiyi_hucre`, `kiyi_var`, `ana_hucre`, `ana_var`, `arka_plan_nokta`) ve üç karşılaştırma: `ana_ana` (hedef-grup düzeltmesi), `eski_ana` (düzeltmesiz model, ana yöntemin test hücrelerinde), `eski_kendi` (düzeltmesiz, bütün kıyı hücrelerinde). Her birinde `maxent`, `rastgele_orman`, `lojistik` için `auc` ve `tss`: `ortanca`, `aralik95` (2,5–97,5 yüzdelik), ve `tekrar`.

## `data/model_tekrarlar.csv` — tekrar başına AUC ve TSS (#18; 3.600 satır = 2 veri × 3 karşılaştırma × 3 model × 200)

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `veri` | metin | `marmarali` · `marmarasiz` | `marmarali` |
| `yontem` | metin | `ana` (hedef-grup düzeltmesi) · `eski` (düzeltme yok) | `ana` |
| `test` | metin | `ana` (ana yöntemin test hücreleri) · `kendi` (bütün kıyı hücreleri) | `ana` |
| `model` | metin | `maxent` (eşdeğeri) · `rastgele_orman` · `lojistik` | `rastgele_orman` |
| `tekrar` | tamsayı | Bölümleme numarası, 0–199 | `0` |
| `auc` | ondalık | 5 bölümün ortalama AUC'si, 0–1 | `0.7518` |
| `tss` | ondalık | 5 bölümün ortalama TSS'si (eşik eğitimden), −1–1 | `0.3589` |

## `data/model_ek_tekrarlar.csv` — sonradan duyarlılıklar ve ikinci deneme, tekrar başına (#18)
Alanlar `model_tekrarlar.csv` ile aynı, başta `deneme`: `duyarlilik` (§2, A ve B; `model`: `maxent_bg_hucre`, `maxent_var_kayit`, `yalniz_caba`) · `ikinci` (§3; `model`: `maxent` (var kayıt başına), `rastgele_orman`, `lojistik`). Bütün satırlar ana yöntem, ana test hücreleri. Bölümleme numarası `tekrar`, `model_tekrarlar.csv` ile eşleşir (aynı bölümlemeler). Özetler `model_sonuclari.json`'da `duyarlilik` ve `ikinci_deneme` anahtarlarında (`duyarlilik`: `aciklama` (koşu adı → bir cümlelik tanım), `marmarali`, `marmarasiz`; `ikinci_deneme`: `adaylar`, `degiskenler`, `korelasyon_spearman`, `marmarali`, `marmarasiz`, `fark_ikinci_eksi_ilk` (eşleştirilmiş fark: `ortanca`, `aralik95`, `ikinci_daha_iyi_pay`, `tekrar`; model başına, ayrıca `marmarali` içinde `maxent_a2_karsi`: ikinci denemenin MaxEnt'i − duyarlılık A2), `h5`). `aralik95` her yerde 200 bölümlemenin 2,5–97,5 yüzdeliği: bölümlemeye bağlı oynaklık, hücre örnekleminin güven aralığı değil. Değişken adı `log_sig_nokta_50m` = log(1 + `sig_nokta_50m`).

## `data/ek_degiskenler.csv` — tuzluluk ve klorofil, hücre başına (#18 §3; 1.346 satır = SST'li deniz hücreleri)

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `lat`, `lon` | ondalık | Hücre merkezi, 0,25° | `35.525`, `25.025` |
| `tuzluluk` | ondalık | PSU; toplama alanındaki WOA23 noktalarının ortancası | `39.2` |
| `tuzluluk_dolduruldu` | 0/1 | 1 = toplama alanında WOA noktası yok, en yakın değerli hücreden alındı | `0` |
| `tuzluluk_dolgu_km` | ondalık | Dolgu hücresine uzaklık, km (dolgu yoksa 0) | `0.0` |
| `log_klorofil` | ondalık | log10 mg m⁻³; pikseldeki 2016–2025 aylık log10 ortalamalarının toplama alanındaki ortancası | `-0.89` |
| `log_klorofil_dolduruldu`, `log_klorofil_dolgu_km` | 0/1, ondalık | Tuzlulukla aynı kural | `0`, `0.0` |

## `data/yokluk_uygunluk.csv` — yokluk ziyaretlerinde model uygunluğu (#19; 9 satır, betimleyici)
Model: ikinci denemenin rastgele ormanı (`docs/analiz-model.md` §3–§4). Uygunluk = hücrenin bloğu eğitim dışındayken verilen tahmin, 200 bölümlemede ortanca.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `bolge`, `yer` | metin | Bölge; ClimateFish yer adı (GBIF `locality`) | `Halkidiki`, `Dokos` |
| `tarih` | metin | Ziyaret tarihi, `yyyy-mm-dd` | `2011-12-02` |
| `lat`, `lon` | ondalık | Ziyaret noktası | `39.958591`, `23.682322` |
| `hucre_lat`, `hucre_lon` | ondalık | Bağlandığı hücre merkezi (`assign_cells`) | `40.025`, `23.775` |
| `kiyi_hucresi` | 0/1 | Hücre ana kıyı tanımında mı | `1` |
| `derinlik` | metin | Sayım derinlikleri (GBIF `depth` ± `depthAccuracy`) | `1–3 m` |
| `uygunluk` | ondalık | 0–1 | `0.224` |
| `kayitli_yuzdelik` | ondalık | 172 kayıtlı hücrenin yüzde kaçının uygunluğu bu değere eşit ya da düşük, 0–100 | `1.7` |
| `hucrede_aslan_kaydi` | tamsayı | Hücredeki bütün aslan balığı kayıtları (`filter_records` sonrası, bütün yıllar) | `4` |
| `ilk_kayit_yili` | tamsayı | Hücredeki ilk aslan balığı kaydının yılı; kayıt yoksa boş | `2021` |
| `ziyaretten_sonra_kayit` | tamsayı | Ziyaret yılından sonraki yıllardaki kayıt | `4` |

## `data/uygunluk_hucre.csv` — kıyı hücrelerinde blok dışı uygunluk (#19; 351 satır)
Alanlar: `lat`, `lon`, `var` (2016–2025'te aslan balığı kaydı, 0/1), `model_hucresi` (modelin eğitim/test hücresi, 0/1), `hedef_grup_kayit`, `uygunluk` (0–1, 200 bölümlemede ortanca), `tahmin_sayisi` (ortancaya giren bölümleme, ≤ 200).

## `data/senaryo_hucre.csv` — kıyı hücrelerinde ısınma senaryoları (#20; 351 satır)
Tasarım: `docs/analiz-model.md` §5. İklimler: `bugun` (2016–2025), `isinma_05` (+0,5 °C), `isinma_10` (+1,0 °C).

| Alan | Tür | Açıklama |
|---|---|---|
| `lat`, `lon`, `var` | ondalık / 0–1 | Hücre merkezi; 2016–2025'te aslan balığı kaydı |
| `turkiye` | 0/1 | Türkiye kıyı hücresi (en yakın kara pikseli Türkiye'nin; §5) |
| `marmara` | 0/1 | Marmara kutusunda (`olcutler.MARMARA`) |
| `kiyi_km` | ondalık | Hücreye bağlanan Türkiye kıyısı, km (0,05° kara maskesinde kara–deniz kenarları); Türkiye dışı 0 |
| `deniz_km2` | ondalık | Hücrenin 0,25°'lik karesindeki deniz alanı, km²; Türkiye dışı 0 |
| `orman_uygunluk_<iklim>` | 0–1 | Rastgele ormanın blok dışı tahmini, 200 bölümlemede ortanca (`bugun` = `uygunluk_hucre.csv`) |
| `orman_uygun_pay_<iklim>` | 0–1 | Tahminin bölümün TSS eşiğine eşit ya da üstünde olduğu bölümleme payı |
| `orman_uygun_<iklim>`, `lojistik_uygun_<iklim>` | 0/1 | Uygun = pay ≥ 0,5 (lojistik: yan sonuç) |
| `kis_min_<iklim>` | °C | 2016–2025 kış minimumu ortalaması, ısınmış aylık seriden yeniden hesaplanmış |
| `aralik_disi_<senaryo>` | 0/1 | Isınmış `kis_min` ya da `agustos_ort`, 255 model hücresinin bugünkü en büyük değerinin üstünde |

## `data/senaryo_tekrarlar.csv` — bölümleme ve bootstrap tekrarı başına senaryo ölçüleri (#20)
Alanlar: `kaynak` (`bolumleme` = §4'ün 200 bölümlemesi, `bootstrap` = 200 mekânsal blok bootstrap tekrarı; GA bundan), `model` (`rastgele_orman`, `lojistik`), `kapsam` (`turkiye`, `turkiye_marmarasiz`), `olcu` (`bugun`, `isinma_05`, `isinma_10`, `yeni_<senaryo>` = senaryoda uygun ve bugün değil, `kayip_<senaryo>` = bugün uygun ve senaryoda değil), `tekrar`, `km` (uygun kıyı, km), `km2` (uygun alan), `hucre` (hücre sayısı).

## `data/senaryo_sonuclari.json` — senaryo özeti (#20)
`tasarim` (önceden yazılmış tasarımın belgesi ve commit'i), `turkiye` (hücre sayısı, toplam kıyı km 0,05° ve 0,10° maskede, bağlanamayan km, deniz alanı), `egitim_en_buyuk`, `aralik_disi` (senaryo × kapsam: aralık dışı hücre sayısı), `rastgele_orman` ve `lojistik` (kapsam × ölçü: `km`, `km_ga95`, `km2`, `km2_ga95`, `hucre`, `yuzde_kiyi`, `yuzde_kiyi_ga95`; nokta tahmini çoğunluk haritasından, GA bootstrap'in 2,5–97,5 yüzdeliği), `yalniz_kis_esigi` (17,21 °C ve aralığın uçları; model yok), `bootstrap_atilan`.

## `data/h2_hucre.csv` — Türkiye kıyı hücrelerinde H2 testi (#21; 83 satır)
Tasarım: `docs/analiz-model.md` §6. Model yalnız GBIF/OBIS kayıtlarıyla (literatür kayıtları `var`'dan çıktı).

| Alan | Tür | Açıklama |
|---|---|---|
| `lat`, `lon` | ondalık | Hücre merkezi |
| `marmara` | 0/1 | Marmara kutusunda (`olcutler.MARMARA`) |
| `literatur` | 0/1 | 2016–2025'te veri tabanında eşi olmayan (`veritabaninda_esi = False`) en az bir literatür kaydı var |
| `bagimsiz` | 0/1 | Literatür hücresi ve 2016–2025'te GBIF/OBIS aslan balığı kaydı yok (ana küme) |
| `literatur_kayit` | tamsayı | Hücredeki eşi olmayan literatür kaydı, 2016–2025 |
| `gbif_obis_kayit` | tamsayı | Hücredeki GBIF/OBIS aslan balığı kaydı, 2016–2025 (`filter_records` sonrası) |
| `hedef_grup_kayit` | tamsayı | `arka_plan_hucre.csv`'deki gibi |
| `model_hucresi` | 0/1 | Literatürsüz düzeltilmiş modelin eğitim/test hücresi (aslan balığı ya da hedef-grup kaydı var) |
| `var` | 0/1 | Literatürsüz `var` (= `gbif_obis_kayit` > 0) |
| `puan_duzeltilmis` | 0–1 | İkinci denemenin ormanı, hedef-grup yokluğuyla; blok dışı tahmin, 200 bölümlemede ortanca |
| `puan_duzeltilmemis` | 0–1 | Aynı orman, eski yöntem (bütün kıyı hücreleri, kayıtsız = 0); aynı yol |
| `tahmin_sayisi_<model>` | tamsayı | Ortancaya giren bölümleme (≤ 200) |

## `data/h2_sonuclari.json` — H2 testi özeti (#21)
`tasarim` (önceden yazılmış tasarımın belgesi ve commit'i), `kayitlar` (literatür kaydı sayıları), `model` (literatür dahil ve literatürsüz `var` ve model hücresi sayıları, en az tahmin), `turkiye` (kıyı, Marmara, literatür ve bağımsız literatür hücresi, karşılaştırma grubu sayıları), `denetim`, `satirlar` (8 satır: `model` × `kume` (`bagimsiz`, `tumu`) × `karsilastirma` (`marmarasiz`, `marmarali`); `n_literatur`, `n_karsilastirma`, `U`, `p` (tek yönlü Mann–Whitney), `auc` (= U / (n₁·n₂)), `ortanca_literatur`, `ortanca_karsilastirma`, `ortanca_farki`, `p_olcutu_gecti`, `ana`), `karar` (`h2`: `desteklendi` / `desteklenmedi`, yalnız ana satırdan; `yon_h2_ile_uyumlu`; `betimleyici`), `literatur_hucreleri` (hücre başına puan ve Marmara'sız karşılaştırma grubundaki yüzdelik sırası).

## `data/elle_kontrol.csv` — 100 kayıtlık elle kontrol (#9, H-2; 100 satır = 75 temiz + 25 silinen)
`python scripts/06_elle_kontrol.py orneklem` üretir (tohum 0; dosya varsa üzerine yazmaz). `karar` ve `not` Yürütücünün
kontrolünden doldurulur; `docs/kalite-raporu.md` bu dosyadan `06_elle_kontrol.py rapor` ile üretilir.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `no` | tam sayı | 1–100, kontrol sırası (karıştırılmış) | `5` |
| `grup` | metin | `temiz` (temiz_kayitlar.csv'den) · `silinen` (kopya adımlarında silinmiş) | `silinen` |
| `kayit_id`, `kaynak`, `tarih`, `lat`, `lon` | — | `temiz_kayitlar.csv` ile aynı anlam | `LIT-040` |
| `kaynak_url` | metin | GBIF/OBIS kayıt sayfası; literatürde boş | `https://obis.org/occurrence/…` |
| `yayin` | metin | Literatür kaydında künye — sayfa (yer adı); diğerlerinde boş | `Bilge, Filiz & Yapıcı 2017 … s.4 Tablo 2 (Kaş, Antalya)` |
| `harita_url` | metin | Koordinatın Google Haritalar bağlantısı | `https://www.google.com/maps/search/?api=1&query=36.19,29.64` |
| `silme_adimi` | metin | Yalnız silinenlerde: `tekrar` (aynı yıl, ~500 m, uyumlu tarih) · `literatur` (GBIF/OBIS'te zaten var) | `literatur` |
| `tutulan_id`, `tutulan_kaynak`, `tutulan_tarih`, `tutulan_lat`, `tutulan_lon`, `tutulan_url`, `tutulan_yayin` | — | Yalnız silinenlerde: kaydın kopyası sayılıp tutulan kayıt (03_temizle.py kuralıyla ilk eşleşen) | `GBIF:6249845252` |
| `karar` | metin | `dogru` · `hatali` · `emin_degil`; boş = henüz bakılmadı | `dogru` |
| `gozlem_kaybi` | metin | Yalnız hatali silinenlerde: `evet` (ayrı gözlem temiz veride başka kayıtla da yok) · `hayir` (gözlem başka kayıtla veride duruyor); diğerlerinde boş | `hayir` |
| `not` | metin | Hatanın ya da kuşkunun kısa açıklaması | `tarih kaynakta 2015-08` |

**Metrikler (`docs/kalite-raporu.md`):** temizlerde hatalı oranı ve silinenlerde yanlışlıkla silinen oranı = hatali / (dogru + hatali);
%95 Wilson güven aralığı; `emin_degil` ayrı sayılır. Silinenlerde iki oran: yanlış eşleme (tüm hatali) ve gözlem kaybı
(hatali ve `gozlem_kaybi` = evet). H-2: temizlerde oran ≤ %5.

## `data/ormef_yil_farki.csv` — ORMEF'in iki sürümünde yılı farklı satırlar (#82; 133 satır)
Üreten: `scripts/ormef_surum.py` (hattın parçası değil; karşılaştırma içindir). Eşleştirme: koordinat 3 ondalığa yuvarlanır; aynı yerde önce tarihi aynı satırlar eşlenir, kalanlar arasında yılı 1–2 farklı olanlar (önce gün-ayı aynı olan). Yalnız `yil_farki` ≠ 0 olan çiftler yazılır.

| Sütun | İçerik |
|---|---|
| `gbif_kayit_id`, `gbif_tarih`, `gbif_yil` | ORMEF'in GBIF'teki eski sürümündeki satır |
| `lat`, `lon` | GBIF satırının koordinatı (ondalık derece) |
| `obis_kayit_id`, `obis_tarih`, `obis_yil` | OBIS'teki yeni sürümde eşlenen satır |
| `yil_farki` | `obis_yil − gbif_yil` (±1 ya da ±2) |

## `data/ikinci_tur/<tür>/` — ikinci tür küçük testi (#25; şimdilik `lagocephalus_sceleratus/`)
Üreten: `python scripts/ikinci_tur.py --tur "<bilimsel ad>"` (hattın parçası değil; aslan balığı dosyalarına dokunmaz).
Girdi eldeki hedef-grup kayıtları (yalnız 2016–2025, yalnız aslan balığıyla ortak veri setleri): türün tam verisi değildir.
Açıklama ve elle kontrol: `docs/ikinci-tur-testi.md`.

| Dosya | İçerik |
|---|---|
| `temiz_kayitlar.csv` | `data/temiz_kayitlar.csv` ile aynı alanlar, aslan balığına özel olanlar hariç (`veritabaninda_esi`, `ilk_kayit_*`, `ilk_kayittan_once`, `elle_inceleme`, `sorunlar` yok); ek olarak `tur` (bilimsel ad). 361 satır |
| `temizleme_ozeti.csv` | `data/temizleme_ozeti.csv` biçimi (`kaynak`, `adim`, `elenen`, `kalan`, `isaretlenen`); yalnız TOPLAM, GBIF, OBIS; aslan balığına özel adımlar (P. volitans, literatür, ilk kayıt, elle inceleme) yok. 27 satır = 9 adım × 3 |
| `kontrol_ornegi.csv` | Elle inceleme örneği, tohum 0: 20 temiz + 10 silinmiş kayıt. `durum` (`temiz`/`silindi`), `neden` (silindiği adımın adı; temizde boş), kayıt alanları, `kara_hucresinde` (en yakın 5 km maske hücresi kara mı: True/False), `bolge` (kaba kıyı bölgesi, `arka_plan.bolge`) |

## `data/mpaeu_hucre.csv` — mpaeu modeliyle karşılaştırma (#106; 351 satır)
Üreten: `scripts/mpaeu.py` (kural `docs/analiz-mpaeu.md`). Bizim 351 kıyı hücremiz; mpaeu değerleri hücrenin 5 × 5 mpaeu pikselinden (0,05°).

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `lat`, `lon`, `var`, `turkiye`, `marmara`, `orman_uygunluk_bugun`, `orman_uygun_bugun` | — | `data/senaryo_hucre.csv`'den, aynen (bizim model, bugün) | `30.775` |
| `mpaeu_gecerli_piksel` | tam sayı | Hücredeki deniz pikseli (değeri 255 olmayan), 0–25. 0 ise mpaeu sütunları boş | `21` |
| `mpaeu_ort` | ondalık | Geçerli piksellerin ortalama uygunluğu, 0–1 (maske uygulanmış), 4 ondalık | `0.7312` |
| `mpaeu_uygun_pay` | ondalık | Uygun piksel / geçerli piksel (uygun: değer/100 ≥ 0,6399), 0–1 | `0.8` |
| `mpaeu_uygun` | 0/1 | **Ana tanım:** geçerli piksellerin en az yarısı uygun; boş = karşılaştırılamaz | `1` |
| `mpaeu_uygun_maskesiz`, `mpaeu_ort_maskesiz` | 0/1, ondalık | A duyarlılığı: `fit_region_max_depth` maskesi olmadan | `1` |
| `mpaeu_uygun_gevsek` | 0/1 | B: en az bir geçerli piksel uygun | `1` |
| `mpaeu_uygun_p10` | 0/1 | D: mpaeu `p10` eşiğiyle (0,695) | `0` |
| `mpaeu_uygun_ayni_sayida` | 0/1 | C: `mpaeu_ort`'a göre en yüksek k hücre (k = bizim uygun sayımız) | `1` |
| `kategori` | metin | `ikisi` · `yalniz_biz` · `yalniz_mpaeu` · `hicbiri` · `karsilastirilamaz` | `ikisi` |

## `data/mpaeu_karsilastirma.json` — mpaeu karşılaştırma özeti (#106)
`tasarim` (kural belgesi ve commit'i), `mpaeu` (model tarihi, katman, maske, iki eşik, değişkenler, derinlik katmanı, nokta sayısı, blok boyu, değişken önemi, indirilen dosyaların yolu ve SHA-256), `hucre` (kıyı, karşılaştırılabilen, karşılaştırılamaz, geçerli piksel ortancası), `ana` ve `duyarlilik.<A_maskesiz|B_gevsek|C_ayni_sayida|D_p10>` (`n`, 2 × 2 tablo `ikisi`/`yalniz_biz`/`yalniz_mpaeu`/`hicbiri`, `biz_uygun`, `mpaeu_uygun`, `biz_oran`, `mpaeu_oran`, `jaccard`, `jaccard_sans` = bağımsızlıkta beklenen Jaccard, `kappa`, `uyum`, `okuma` = §6 kuralının sonucu), `spearman` (`rho`, `n`), `betimleme` (bölgelere göre 2 × 2 sayıları; `kayitli_hucre`).

## Değişiklik Günlüğü

| Tarih | Değişiklik |
|---|---|
| 2026-10-31 | İlk sürüm: ön çalışma dosyaları |
| 2026-11-01 | `requirements.txt` eklendi (sürümlü, pytest dahil). GBIF resmi indirmesi istendi (anahtar `0019936-261023074918325`) |
| 2026-11-01 | `data/raw/gbif.csv` artık GBIF resmi indirmesinden (DOI 10.15468/dl.8yec2h); alan tablosu eklendi; satırlar `key`'e göre sıralı |
| 2026-11-01 | `temizleme_ozeti.csv`'ye "Çalışma alanı dışı" adımı eklendi (gerçek veride 0 kayıt eler; literatür kayıtları için) |
| 2026-11-01 | Kopya ayıklamada sabit sıralama kuralı (Yürütücü kararı, #37 madde 2): `temiz_kayitlar.csv` 2.472 → 2.477 satır |
| 2026-11-01 | Yeni dosya `yokluk_ozeti.csv`: yokluk kayıtları da konum adımlarından geçiyor (gerçek veride 0 kayıt eler) (#37 madde 6) |
| 2026-11-06 | Yeni dosya `data/raw/literatur_kayitlari.csv` (#5): 16 yayından 30 kayıt; alan tablosu eklendi |
| 2026-11-06 | `03_temizle.py` literatür kayıtlarını da okuyor (#7): `kaynak = LITERATUR`, `kayit_turu = MATERIAL_CITATION`. `temizleme_ozeti.csv` kaynak bazında satırlı (yeni `kaynak` sütunu) ve yeni adım "Yayında P. volitans olarak bildirilmiş" (Yürütücü kararıyla dahil, 0 eler). Kopyalarda öncelik GBIF > OBIS > literatür. `temiz_kayitlar.csv` 2.477 → 2.502 |
| 2026-11-06 | #38 madde 1: yeni adım "Literatür kaydı GBIF/OBIS'te zaten var" (aynı yıl, uyumlu tarih, ≤ max(5 km, konum belirsizliği); literatür kaydı elenir, veri tabanı kaydı kalır). 9 kayıt eler; `temiz_kayitlar.csv` 2.502 → 2.493. `literatur_kayitlari.csv`: LIT-030 (Hekim Adası) ve LIT-025 (Çökertme) koordinatları OpenStreetMap'e göre düzeltildi |
| 2026-11-13 | K3 (#58): `yayilim_cephesi.csv`'ye öncü/yerleşik/Ege sütunları ve `tam_yil`; `kuzey_cephe` artık yalnız karşılaştırma; `bati_cephe` notu (hız ölçülmez). `sonuclar.json`: `kuzey_yayilim_*`, `bati_*`, `duyarlilik_bati_*`, `duyarlilik_kuzey_km_yil` kaldırıldı; hız, niş, eşik ve model anahtarları yukarıdaki gibi yenilendi. `data/raw/sst.csv` 2026'yı kapsıyor (337.635 → 345.870 satır) |
| 2026-11-28 | Yeni dosya `data/sicaklik_degiskenleri.csv` (#10): hücre × yıl kış minimumu; boş değer %51,0 (yalnız kara hücreleri) |
| 2026-12-24 | Yeni dosya `data/elle_kontrol.csv` (#9): 100 kayıtlık elle kontrol örneklemi ve kararlar; `docs/kalite-raporu.md` bundan üretilir. 2026-12-25: `gozlem_kaybi` sütunu eklendi |
| 2026-12-25 | #39: `temiz_kayitlar.csv`'ye `veritabaninda_esi` sütunu; `temizleme_ozeti.csv`'ye işaretleme adımı "Literatür kaydının GBIF/OBIS'te eşi var ama kayıt kaldı" (13 kayıt); `literatur_kayitlari.csv`'ye `veritabani_esi_elle` sütunu (Adrasan 3 kayıt). H-1 34 → 22 (sayım hatası + elle eşleştirme). `literatur_kayitlari.csv` 84 → 86 kayıt (#17'den 2; ikisi de belirsizlik adımında elenir); LIT-043 koordinatı düzeltildi (Yürütücü kararı) |
| 2026-12-25 | #11: `sicaklik_degiskenleri.csv`'ye `yillik_ort`, `agustos_ort`, `ay_ustu_14c/15c/16c`, `ay_sayisi`, `derinlik_m`, `kiyi`; `sst.csv` 12 aya çıktı (345.870 → 1.380.735 satır); yeni dosya `data/raw/derinlik.csv` |
| 2026-12-25 | #40: `ayri_gozlem.csv`'deki kayıt kopya adımında tutulmuş sayılıyor (önce yalnız sonradan geri alınıyordu; kendi kopyası kalabilirdi). Bugünkü veride sonuç değişmedi |
| 2026-12-25 | #78: kopya kuralı aynı gün farklı gözlemcinin kaydını koruyor (gözlemci adı yalnız ölçüt olarak okunur, çıktıya yazılmaz; ~11 m içinde ad farkı yok sayılır); yeni girdi `data/raw/ayri_gozlem.csv` (2 kayıt). Temiz kayıt 2.511 → 2.530; hız, cephe, eşik ve AUC değişmedi |
| 2026-12-25 | #89: kıyı tanımına derinlik: `kiyi` = ≤ 25 km **ve** toplama alanında en az bir 0–50 m ETOPO noktası (`sig_nokta_50m` ≥ 1; kıyı hücresi 376 → 351). İlk tanım (`sig_pay_50m` ≥ 0,05, 225 hücre) ölçüm hatası yüzünden bırakıldı, duyarlılık olarak duruyor. Yeni sütunlar: `sicaklik_degiskenleri.csv` `sig_nokta_50m`, `sig_pay_50m`; `derinlik.csv` `sig_pay_*`, `sig_nokta_*` (`docs/analiz-kiyi-tanimi.md`) |
| 2026-12-25 | #89: `sonuclar.json`'a `auc_lojistik_rastgele_bolum`, `auc_rastgele_orman_rastgele_bolum` (ortanca, %95 aralık, tekrar). Ana AUC artık bunlar; tek bölümlemeli değerler duruyor |
| 2026-12-25 | #13, #14: yeni dosya `data/yayilim_belirsizlik.json` (`scripts/yayilim.py`); `sonuclar.json`'a `h3_hiz_araliklari` ve `kirilma_yili`. Hat sırası `03` → `05` → `04` → `yayilim` |
| 2026-12-25 | #15: yeni dosya `data/olcut_karsilastirma.json` (`scripts/olcutler.py`); `sonuclar.json`'a `h4_olcut_karsilastirmasi` ve (sonradan eklenen) `h4_yil_yil_esik_sonradan`. Hat sırası `03` → `05` → `04` → `yayilim` → `olcutler` |
| 2026-12-25 | #16: yeni dosya `data/yayilim_bandi.csv` (`scripts/yayilim_bandi.py`; Şekil 2'nin bandı). Hat sırası `03` → `05` → `yayilim_bandi` → `04` → `yayilim` → `olcutler` |
| 2026-12-29 | #25: yeni klasör `data/ikinci_tur/lagocephalus_sceleratus/` (`scripts/ikinci_tur.py`): balon balığı küçük temizleme testi; aslan balığı dosyaları değişmedi |
| 2026-12-29 | #21: yeni dosyalar `data/h2_hucre.csv`, `data/h2_sonuclari.json` (`scripts/h2_testi.py`); hat sırasında `senaryo`'dan sonra |
| 2026-12-29 | #20, #22: yeni dosyalar `data/senaryo_hucre.csv`, `data/senaryo_tekrarlar.csv`, `data/senaryo_sonuclari.json` (`scripts/senaryo.py`); hat sırasında `yokluk`'tan sonra |
| 2026-12-28 | #19: yeni dosyalar `data/yokluk_uygunluk.csv`, `data/uygunluk_hucre.csv`, şekil `sekiller/7_yokluk.png` (`scripts/yokluk.py`) |
| 2026-12-28 | #18 (sonradan): `data/model_ek_tekrarlar.csv`, `data/ek_degiskenler.csv`, `data/raw/tuzluluk.csv`, `data/raw/klorofil.csv` (`scripts/ek_degiskenler.py`, `model.py --duyarlilik`, `--ikinci`) |
| 2026-12-28 | #18: yeni dosyalar `data/model_sonuclari.json`, `data/model_tekrarlar.csv` (`scripts/model.py`). Hat sonuna `model` eklendi |
| 2026-12-28 | #17: yeni dosyalar `data/arka_plan_hucre.csv`, `data/arka_plan.csv`, `data/arka_plan_ozeti.csv`, `data/raw/hedef_grup_gbif.csv`, `data/raw/hedef_grup_obis.csv` (`scripts/arka_plan.py`). Hat sırası `03` → `05` → `arka_plan` → `yayilim_bandi` → `04` → `yayilim` → `olcutler` |
| 2026-12-26 | #82: yeni dosya `data/ormef_yil_farki.csv` (`scripts/ormef_surum.py`). Yürütücü kararıyla ORMEF yalnız OBIS sürümünden: temiz kayıt 2.530 → 2.077, analize giren 2.516 → 2.065; eski hâl `03_temizle.py --ormef-iki-surum` |
| 2026-12-29 | #106: yeni dosyalar `data/mpaeu_hucre.csv`, `data/mpaeu_karsilastirma.json` (`scripts/mpaeu.py`; ham mpaeu dosyaları `data/raw/mpaeu/`, depoda yok) |
| 2026-12-30 | #115: simülasyon haritasının dosyaları (`data/simulasyon_*`, `data/foto_ayiklama.csv`, `data/raw/gbif_foto_dip.csv`; aşağıda). Analiz dosyaları ve sonuçları değişmedi |
| 2027-01-02 | Simülasyon haritasının bilgi kutusuna Kıbrıs zemin haritası satırı (aşağıda). Depoya dosya eklenmedi; analiz dosyaları ve sonuçları değişmedi |

### `data/raw/elle_inceleme.csv` alanları
Yalnız kararı verilmiş kayıtlar yazılır (ilk sürüm: K1, Karar 1, 2026-11-12). Bilinmeyen karar ya da aynı kimliğin iki kez yazılması `03_temizle.py`'yi durdurur.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `kayit_id` | metin | `temiz_kayitlar.csv`'deki `kayit_id` biçimi (`GBIF:<key>`, `OBIS:<id>`); benzersiz. Aynı gözlemin GBIF ve OBIS eşi ayrı satır | `GBIF:6249851257` |
| `karar` | metin | `hata` · `konum_kaba` | `hata` |
| `gerekce` | metin | Kararın kısa gerekçesi | `Sığrı 2020-09-28: … kopyası` |
| `tarih` | metin | Kararın tarihi, `yyyy-mm-dd` | `2026-11-12` |
| `kaynak_belge` | metin | Kanıtın ve kararın yazılı olduğu belge | `docs/analiz-kuzey-kayitlari.md §2 J ve §7 Karar 1` |

### `data/raw/ayri_gozlem.csv` alanları
Kopya kuralının sildiği ama elle kontrolde (#9) ayrı gözlem olduğu görülen kayıtlar (#78). `03_temizle.py` bunları kopya saymaz ve tutulmuş sayar: kendi kopyaları (ör. OBIS'teki aynısı) yine elenir (#40). Gerekçe açıklamasında kesinlik derecesi yazılır.

**Sınırlılık (#40):** "aynı gün farklı gözlemci" kuralıyla korunan 17 kaydın hepsi iNaturalist kaydı; 12'si aynı dalış grubundan (Kaş, 2025-09-28 – 10-03). Grup üyeleri aynı balığı fotoğraflamış olabilir; temiz kayıt sayısı birey ya da bağımsız gözlem sayısı değildir. Hücre düzeyindeki sonuçlar (cephe, hız, eşik, AUC) bu 17 kayıttan etkilenmiyor.

| Alan | Tip | Kural/Aralık | Örnek |
|---|---|---|---|
| `kayit_id` | metin | Korunacak kaydın kimliği (`GBIF:<key>`, `OBIS:<id>`) | `GBIF:3859749042` |
| `tutulan_id` | metin | Kuralın bu kaydı kopyası saydığı kayıt | `GBIF:3859626080` |
| `gerekce` | metin | Neden ayrı gözlem | `Aynı gözlemci, aynı gün 38 dk arayla…` |
| `tarih` | metin | Kararın tarihi, `yyyy-mm-dd` | `2026-12-25` |

### Simülasyon haritasının dosyaları (#115)
Hepsi yalnız `simulasyon/` için; hiçbir analiz sonucu bunlardan hesaplanmaz. Hücre = `senaryo_hucre.csv`'deki 351 kıyı hücresi; `lat`, `lon` hücre merkezi. Yöntem ve sınama: `docs/analiz-simulasyon.md`.

**Sıcaklık adımı ekleri:** `e100`, `e075`, `e050`, `e025` = 1 / 0,75 / 0,5 / 0,25 °C soğuk; `a000` = bugün; `a025` … `a100` = o kadar sıcak.

| Dosya (betik) | Alan | Tip | Anlamı |
|---|---|---|---|
| `data/simulasyon_neden.csv` (`simulasyon_puan.py`) | `kis_min`, `agustos_ort`, `log_sig_nokta_50m`, `tuzluluk`, `log_klorofil` | sayı | Modelin beş değişkeninin hücredeki değeri |
| | `katki_<değişken>` | sayı | Değişkenin tahmine katkısı (Shapley, olasılık birimi); + artırır, − düşürür |
| | `taban` | sayı | Katkılar sıfırken tahmin; taban + katkılar = tahmin |
| `data/simulasyon_isinma.csv` (`simulasyon_isinma.py`) | `puan_<adım>` | tam sayı, 0–100 | O sıcaklıkta uygunluk puanı (200 bölümlemenin ortancası × 100) |
| | `uygun_<adım>` | 0/1 | Model uygun buluyor mu |
| | `disi_<adım>` | 0/1 | Su sıcaklığı modelin gördüğü aralığın dışında mı; 1 ise puana güvenilmez |
| `data/simulasyon_yayilim.csv` (`simulasyon_yayilim.py`) | `gercek` | yıl ya da 0 | Hücredeki ilk kayıt yılı (2012–2025); 0 = kayıt yok. Varış yılı değildir |
| | `model` | yıl ya da 0 | Modelde 200 denemenin en az yarısında dolu olduğu ilk yıl; 0 = 2025'e kadar dolmadı |
| | `bakilan` | 0/1 | Karşılaştırmaya giren hücre: kayıtlı ya da başka türler için bakılmış |
| | `ileri_<adım>` | yıl ya da 0 | 2025'teki gerçek kayıtlardan başlayınca dolduğu yıl (2025 = zaten kayıtlı, en geç 2035); 0 = dolmadı |
| `data/simulasyon_yayilim.json` (`simulasyon_yayilim.py`) | `yontemler` | sözlük | Model ve karşılaştırmaların ayarı ve sınaması (Brier, 2025 doğruluğu, yeni yerlerde AUC) |
| `data/simulasyon_av_turleri.csv` (elle) | `tur`, `ad`, `kanit`, `yer`, `kaynak`, `doi`, `okunan`, `kutu` | metin | Aslan balığının midesinden çıktığı yayınlanmış yerli türler; `okunan` kaynağın ne kadarının görüldüğünü yazar, `kutu` haritadaki kısa cümle (tür başına aynı) |
| `data/simulasyon_yerli_kayit.csv` (`simulasyon_yerli.py`) | `kayit_id`, `tur`, `lat`, `lon`, `cell` | — | Bu türlerin 2016–2025 temiz kıyı kayıtları; her kayıt bir kez |
| `data/raw/yerli_balik_gbif.csv` (`simulasyon_yerli.py`) | `hedef_grup_gbif.csv`'deki gibi | — | Kardinal balığı ve iskorpitin ham GBIF kayıtları; dondurulmuş |
| `data/raw/gbif_foto_dip.csv` (`simulasyon_indir.py`) | `kayit_id`, `lat`, `lon`, `tarih` | — | `temiz_kayitlar.csv`'deki biçimle |
| | `dip` | metin ya da boş | GBIF `habitat` alanından: `mağara`, `kayalık`, `kum ya da çamur`, `yapay yapı` |
| | `foto`, `ceken`, `lisans` | metin | Fotoğrafın adresi, çekeni ve izni; dosyanın kendisi depoda yok. Çeken adı lisansın gereği olarak tutulur |
| `data/foto_ayiklama.csv` (elle) | `foto`, `neden` | metin | Gözle incelenip işaretlenen fotoğraflar; hangi nedenlerin haritadan çıkarıldığı `scripts/simulasyon.py` → `CIKARILAN` |

**Kıbrıs zemin haritası (depoda dosya yok).** Bilgi kutusu, nokta Kıbrıs haritasının kutusundaysa (34,52–35,21°K, 32,23–34,12°D) EMODnet Seabed Habitats'a o noktayı sorar (`simulasyon/uygulama.js` → `kibrisZemin`). Kullanılan alanlar: `hab_type` (AB Habitat Yönergesi kodu: 1170 kayalık resif, 1120 Posidonia çayırı, 1110 Cymodocea çayırı, 8330 su altı mağarası, `Na` listedeki habitatlardan biri değil; başka kod olursa koduyla yazılır) ve `comp` (habitatın 100 m'lik karedeki payı, 0–1; 1'den küçükse kutuda yüzde olarak yazılır). Yanıt gelmezse "alınamadı", nokta haritada yoksa "bu noktada harita yok" yazar.
