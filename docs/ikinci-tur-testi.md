# İkinci tür küçük testi: balon balığı (*Lagocephalus sceleratus*) (#25)

**Soru:** Aslan balığı için yazılan temizleme adımları başka bir türün kayıtlarında da hatasız çalışıyor mu?
**Cevap:** Evet, bu küçük testte çalıştı. **Bu bir analiz değil:** balon balığının yayılma hızı, kış eşiği ya da
modeli hesaplanmadı. Her türün yayılma şartları farklıdır; yayılma sonucu için türe özel bir çalışma gerekir.

Kapsam Yürütücü kararıdır (2026-12-29, #25): tür balon balığı (#23), eldeki kayıtlar, yeni indirme yok,
aslan balığına özel girdiler uygulanmaz, 20–30 kayıt tek tek kontrol edilir.

## 1. Nasıl çalıştırılır

```
python scripts/ikinci_tur.py --tur "Lagocephalus sceleratus"
```

Çıktılar yalnız `data/ikinci_tur/lagocephalus_sceleratus/` altına yazılır (alanlar: `docs/veri-sozlugu.md`).
Tür adı tam yazılmalıdır. Dosyada olmayan bir ad verilirse (ör. yalnız `Lagocephalus`) betik durur ve
dosyadaki türleri listeler. Okunan satırlar arasına başka bir tür karışırsa da durur. Test: `tests/test_ikinci_tur.py`.

## 2. Hangi veri? Türün tam verisi değil

Kayıtlar modelin arka planı için indirilmiş hedef-grup dosyalarından süzüldü (`data/raw/hedef_grup_gbif.csv`,
`hedef_grup_obis.csv`; #17): GBIF'ten 243, OBIS'ten (ORMEF) 257, toplam **500 kayıt**.

Bu dosyalar iki yönden sınırlı, bu yüzden **balon balığının tam verisi değildir**:
- Yalnız **2016–2025** yılları var. Türün Doğu Akdeniz'e ilk girişi (2000'lerin sonu) ve ilk yılları yok.
- Yalnız **aslan balığıyla ortak veri setleri** var (aslan balığının temiz kayıtlarını veren 10 GBIF veri seti ve
  OBIS'te ORMEF). Balon balığını kaydeden başka veri setleri ve yayınlar yok.

Gerçek bir ikinci tür çalışması için gerekenler:
1. Türün kendi, **DOI'li GBIF indirmesi** (bütün yıllar ve veri setleri). İndirmeyi Yürütücü kendi hesabıyla ister.
2. **Türe özel ilk kayıt tablosu.** `03_temizle.py`'deki `FIRST_RECORDS` aslan balığının bölge bölge ilk
   kayıtlarıdır; başka türe uygulanamaz.
3. Türe özel literatür kayıtları ve elle inceleme (aslan balığında `literatur_kayitlari.csv`, `elle_inceleme.csv`,
   `ayri_gozlem.csv`).
4. Türün biyolojisine göre kurulmuş bir soru: cephe, sıcaklık ölçütü ve model aslan balığı için seçildi.

## 3. Ne uygulandı, ne uygulanmadı

`ikinci_tur.py`, `03_temizle.py`'nin kendi `clean` ve `uzun_ozet` işlevlerini çağırır; kural kopyalanmaz.
Hedef-grup dosyalarını ortak biçime çeviren işlev de `arka_plan.py`'nin kendisidir (`ortak_bicim`).

| Adım | Balon balığında |
|---|---|
| Yokluk kaydı, yılı eksik, koordinat eksik, çalışma alanı dışı, enlem = boylam, belirsizlik > 10 km, karada, tekrar eden kayıt | Uygulandı (aslan balığıyla aynı kural) |
| ORMEF'in GBIF'teki eski sürümünü atma (#82) | Uygulandı (bu dosyalarda o sürüm yok, 0 kayıt) |
| Literatür kayıtları ve "literatür kaydı GBIF/OBIS'te var" adımları | Uygulanmadı (literatür dosyası aslan balığına özel) |
| *P. volitans* adımı | Uygulanmadı (aslan balığına özel) |
| Bölgenin ilk kaydından önce işaretleme | Uygulanmadı (ilk kayıt tablosu boş verildi) |
| Elle inceleme ve `ayri_gozlem.csv` | Uygulanmadı |

Uygulanmayan adımlar `clean` içinde yine çalışır ama hiçbir kaydı silmez ya da işaretlemez; betik bunu denetler
ve bu adımları özetten çıkarır.

## 4. Sonuç

| Adım | Elenen | Kalan |
|---|---:|---:|
| Ham kayıt (GBIF 243 + OBIS 257) | — | 500 |
| Konum belirsizliği > 10 km | 10 (hepsi GBIF) | 490 |
| Tekrar eden kayıt | 129 (GBIF 40, OBIS 89) | **361** |
| Öteki adımlar | 0 | |

Temiz kayıtlar: 361 (GBIF 193, OBIS 168), 2016–2025.

**Aslan balığı dosyaları değişmedi.** Betik `data/` altındaki öteki 668 dosyanın SHA-256 özetini çalışmadan
önce ve sonra alır; biri değişse hata verir. Bu çalıştırmada hepsi bayt bayt aynıydı. `git status` da yalnız yeni
`data/ikinci_tur/` klasörünü gösterdi.

## 5. 30 kaydın tek tek kontrolü

Tohum 0 ile 20 temiz ve 10 silinmiş kayıt seçildi (`kontrol_ornegi.csv`). **Neyi nasıl kontrol ettiğimi dürüstçe
ayırıyorum:**

- **Elle (tek tek baktım):** ham satırdaki tarih ile yılın uyuşması; konum belirsizliği değerinin kendisi; koordinatın
  denize ya da kıyıya düşüp düşmediği ve hangi kıyıya düştüğü (yer adları koordinattan benim yaklaşık okumamdır);
  silinen her kopya için temiz veride aynı yılda 0–1 m uzakta tutulan eşin bulunması; maskede kara hücresine düşen
  temiz kayıtlarda en yakın deniz hücresine uzaklık.
- **Kuralla (betik):** tür adının tam eşleşmesi, çalışma alanı, belirsizlik eşiği, kara maskesi, kopya kuralı,
  `kara_hucresinde` ve `bolge` sütunları.
- **Kontrol edilmedi:** türün doğru tanınıp tanınmadığı (fotoğraf ya da örnek), GBIF/OBIS kayıt sayfaları ve
  gözlemci. Bu yüzden "kayıt doğru" sözü burada yalnız *temizleme kararı doğru* demektir.

| # | Kayıt | Durum | Yer (yaklaşık), yıl | Not |
|---:|---|---|---|---|
| 1 | OBIS:76e086dd… | temiz | Alanya açığı, 2016-01 | Denizde |
| 2 | GBIF:5195135696 | temiz | Girit güneyi, 2017 | Denizde; yalnız yıl |
| 3 | GBIF:5195132862 | temiz | Rodos batı kıyısı, 2017 | Maskede kara hücresi; deniz hücresine 3,1 km, kıyı kaydı. OBIS'teki eşi (#30) silindi |
| 4 | OBIS:9a8cf307… | temiz | Tel Aviv–Yafa açığı, 2017-08-28 | Denizde |
| 5 | OBIS:23257bda… | temiz | Leros–Patmos arası, 2018 | Denizde |
| 6 | OBIS:b47f564e… | temiz | Kıbrıs kuzey kıyısı, 2018-07-14 | Denizde |
| 7 | OBIS:ddbad536… | temiz | Aşdod açığı, 2019-09-12 | Denizde |
| 8 | GBIF:2988425814 | temiz | Bodrum yarımadası, 2019-09-20 | Belirsizlik 122 m |
| 9 | OBIS:e2073a5b… | temiz | Kuzey Eğriboz Körfezi, 2020 | Denizde; örnekteki en kuzey temiz kayıt, tanı kontrol edilmedi |
| 10 | OBIS:ddf61239… | temiz | Aşkelon açığı, 2020-01-14 | Denizde |
| 11 | OBIS:a42e08af… | temiz | Limasol açığı, 2020-05-05 | Denizde |
| 12 | GBIF:2626098867 | temiz | Akka, 2020-05-13 | Belirsizlik 4 m |
| 13 | OBIS:cbd4334d… | temiz | Paros–Naksos arası, 2020-07-15 | Denizde |
| 14 | OBIS:9b50e444… | temiz | Girit güney kıyısı, 2020-08-09 | Denizde |
| 15 | GBIF:6951918878 | temiz | Fethiye, 2021-06-08 | Belirsizlik 64 m |
| 16 | GBIF:5890238135 | temiz | Akka, 2023-01-02 | Belirsizlik yazılmamış |
| 17 | GBIF:4116667311 | temiz | Tel Aviv kıyısı, 2023-05-13 | Denizde |
| 18 | GBIF:6399450325 | temiz | Hayfa, 2025-03-22 | Belirsizlik 145 m |
| 19 | GBIF:5292254769 | temiz | Paros, 2025-08-15 | Belirsizlik 12 m |
| 20 | GBIF:5830699485 | temiz | Batı Kiklad (Sifnos çevresi), 2025-09-11 | Maskede kara hücresi; deniz hücresine 3,6 km, küçük ada kıyısı |
| 21 | GBIF:2856554389 | silindi: belirsizlik | Kıbrıs iç kesimi, 2020 | Belirsizlik 57.802 m, nokta karada. Silinmesi doğru |
| 22 | GBIF:3416202263 | silindi: belirsizlik | Kemer batısı, karada, 2021 | 28.534 m. Silinmesi doğru |
| 23 | GBIF:3860487046 | silindi: belirsizlik | Kerpe (Karpathos) çevresi, 2022 | 25.008 m. Kurala uygun; nokta bölgede ama 25 km belirsizlikle cephe için kullanılamaz |
| 24 | GBIF:5195133619 | silindi: kopya | Amorgos çevresi, 2020 (yalnız yıl) | Eşi OBIS'te 1 m uzakta, 2020-09-17; daha hassas tarihli eş tutuldu. Doğru |
| 25 | GBIF:5195136035 | silindi: kopya | Orfanos (Strimon) Körfezi, 2017 (yalnız yıl) | Eşi OBIS'te 0 m, 2017-10-18. Doğru |
| 26 | OBIS:00dc52de… | silindi: kopya | Kiklad, 2019 (yalnız yıl) | Eşi GBIF'te 0 m, ikisi de yalnız yıl; kural GBIF'i tutar. Doğru |
| 27 | OBIS:04837587… | silindi: kopya | İstanköy (Kos) batısı, 2019 | Eşi GBIF'te 1 m. Doğru |
| 28 | OBIS:3411c94f… | silindi: kopya | Sisam doğu kıyısı, 2018 | Eşi GBIF'te 0 m. Doğru |
| 29 | OBIS:5c83818e… | silindi: kopya | Rodos doğu kıyısı, 2018 | Eşi GBIF'te 0 m. Doğru |
| 30 | OBIS:5f97478d… | silindi: kopya | Rodos batı kıyısı, 2017 | Eşi #3 (GBIF), 0 m. Doğru |

**Sonuç:** 30 kaydın hiçbirinde temizleme kararı yanlış görünmedi. Örnek küçük: 20 temizde 0 hata için %95 Wilson
aralığının üst sınırı %16, 10 silinende %28; yani bu test "hata oranı düşük" demeye yetmez, yalnız "adımlar
çalışıyor ve göze batan bir yanlışlık yok" der.

**Görülen bir şey:** örnekteki 7 kopyanın 7'si de aynı çift: GBIF'teki `d19b9fd8…` veri setinde yalnız yılı olan bir
kayıt ile OBIS'teki ORMEF'te aynı noktadaki (0–1 m) kayıt. İki veri tabanı aynı derlenmiş kaydı taşıyor; kopya adımı
bunu yakalıyor. Bu, aslan balığındaki ORMEF çakışmasına (#82) benzer bir durumdur ve tam bir çalışmada veri setleri
arası çakışma ayrıca incelenmelidir.
