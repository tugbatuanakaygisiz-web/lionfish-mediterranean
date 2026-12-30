# Sıcaklık ölçütlerinin karşılaştırması (#15; H1, H-4)

> **Yöntem bölümü sonuçlara bakılmadan yazıldı** ve ayrı bir ilk commit olarak atıldı. Sonuçlar ve karşılaştırmalar aşağıda, sonradan eklenir. Yöntem sonuçlardan sonra değiştirilmez; değişirse "sonradan değişti" diye ayrıca yazılır.
> Betik: `scripts/olcutler.py` → `data/olcut_karsilastirma.json`. Testler: `tests/test_olcutler.py`.

## Yöntem (önceden yazıldı)

### Soru
Hangi sıcaklık ölçütü, bir kıyı hücresinin "o yıla kadar türe ulaşmış olmasını" en iyi açıklıyor (H-4)? Kış minimumu yıllık ortalamadan daha mı iyi (H1'in ikinci kısmı)? Eşik nerede?

Bu bir **ilişki** ölçümüdür. Sıcaklığın yayılıma neden olduğu iddia edilmez.

### Tek tanım (taslak Faz 4 ve #15; değişmez)
- **Birim:** kıyı hücresi × yıl.
- **Bağımlı değişken:** tür o yıla kadar o hücreye ulaşmış mı (1/0). Hücrenin ilk kayıt yılı ≤ o yıl ise 1.
  - Kayıtlar ana analizdekiyle aynı: `04_analiz.filter_records` (`hata` dışarıda, `ilk_kayittan_once` dışarıda) ve `assign_cells` (en yakın hücre, < 0,3°).
- **Ölçütler, her biri ayrı modelde:** kış minimumu (`kis_min`), yıllık ortalama (`yillik_ort`), Ağustos ortalaması (`agustos_ort`), 14 / 15 / 16 °C üstündeki ay sayısı (`ay_ustu_14c`, `_15c`, `_16c`). Toplam 6 model.
- **Model:** tek değişkenli lojistik regresyon (kesişim + ölçüt), **cezasız** en çok olabilirlik.
- **Karar kuralı:** AIC = 2k − 2·logL. En düşük AIC'li ölçüt ikinciden en az 2 düşükse (ΔAIC ≥ 2) "cepheyi en iyi açıklayan ölçüt"; değilse **"ölçütler ayırt edilemedi"**. Bu da geçerli bir sonuçtur.
- **H1, ikinci kısım:** kış minimumu modelinin AIC'si yıllık ortalama modelininkinden en az 2 düşükse "desteklendi", değilse "desteklenmedi".
- **Eşik:** seçilen ölçütte (ayırt edilemezse kış minimumunda) olasılığın 0,5'i geçtiği değer: x* = −b₀ / b₁.

### Önceden verilen kararlar
1. **Yıl aralığı: 2013–2025.**
   - Gerekçe yayılımın tarihine dayanıyor, veriye değil (kaynaklar: `03_temizle.FIRST_RECORDS`). Tür 1991'de Levant'ta görüldü, sonra uzun süre Levant dışına yayılmadı. Levant dışında 2013'ten önce yalnız iki tek kayıt var: Gazipaşa 2004 (kişisel bildirim, örnekle belgelenmemiş) ve Kalimnos 2008 (Dimitriadis vd. 2020: "2014'e kadar yalnız Levant'ta, tek istisna Kalimnos 2008"). Kesintisiz yayılım Kıbrıs'ta, Şubat 2013'te başlıyor (Bariche vd. 2013; Kletou vd. 2016). Ardından Türkiye güney kıyısı 2014, Rodos ve güney Ege 2015, Girit 2015, orta Ege 2016–2018 geliyor.
   - Yani 2013, yayılımın Levant dışına taşmaya başladığı yıl. Daha önceki yıllarda Levant dışındaki hücrelerin hepsi 0 olurdu. O zaman model sıcaklık farkını değil, "erken yıl"ı öğrenirdi.
   - Bitiş 2025, son tam yıl. 2026 her ölçütte dışarıda (yıl bitmedi; `yillik_ort` ve ay ölçütleri boş).
   - Duyarlılık: 1991–2025.
2. **Aynı satırlar.** Altı modelin hepsi aynı satırlarla kurulur: altı ölçütün de dolu olduğu hücre × yıllar. Satır sayısının altısında da aynı olduğu kodda denetlenir. Farklıysa program durur.
3. **O yılın sıcaklığı.** Tek tanım "hücre × yıl" diyor. Bu yüzden her satırda **o yılın** değeri kullanılır.
   - Belirsiz yer: bağımlı değişken birikimli ("o yıla kadar ulaşmış"), sıcaklık ise yalnız o yılın. Bir hücre sıcak bir yılda 1 olur, sonraki soğuk yıllarda da 1 kalır. Bu ilişkiyi zayıflatır ve sınırlılık olarak yazılır.
   - "O yıla kadarki ortalama" denenmez; tek tanımın dışına çıkar.
4. **Cezasız regresyon; ayrışma ve yakınsama denetimi.**
   - sklearn'ün varsayılan lojistik regresyonu L2 cezalıdır; cezalı modelin AIC'si doğru değildir. Bu yüzden cezasız en çok olabilirlik (Newton–Raphson) ayrı yazıldı.
   - Her modelde denetlenir: yakınsama (50 adımda, logL değişimi < 1e-10) ve ayrışma (tahmin olasılıklarının 1e-8'den küçüğü ya da 1 − 1e-8'den büyüğü varsa, ya da katsayı patlarsa).
   - Yakınsamayan ya da ayrışan model "geçersiz" diye işaretlenir; AIC'si karara girmez.
   - Ölçüt, sayısal kararlılık için ortalamasından çıkarılarak (merkezlenerek) kullanılır. Eşik ve AIC bundan etkilenmez.
5. **Satırlar bağımsız değil.** Aynı hücrenin yılları ve komşu hücreler birbirine bağlı. Bu yüzden AIC farkı olduğundan güvenilir görünür. Kural yine de uygulanır, ama yanına oynaklığı konur:
   - **Blok bootstrap (ana):** 2°'lik mekânsal bloklar, yerine koyarak seçilir; seçilen bloğun bütün hücre × yılları alınır.
   - **Hücre bootstrap:** hücreler, bütün yıllarıyla birlikte yerine koyarak seçilir.
   - Her ikisinde 1.000 tekrar, tohum 0.
   - Her tekrarda altı model yeniden kurulur. Şunlar raporlanır: her ölçütün kaç tekrarda en iyi çıktığı; ilk ikisi arasında ΔAIC ≥ 2'nin kaç tekrarda tuttuğu; kış − yıllık ortalama AIC farkının dağılımı.
6. **Yıl karıştırıcı.** Deniz ısınıyor, kayıtlar da yıllar içinde birikiyor. Bu yüzden her ölçüt modeline doğrusal yıl eklenmiş hâli duyarlılık olarak verilir: kesişim + ölçüt + yıl, k = 3. Karar ana modelden verilir.
7. **Eşik ve aralığı.**
   - Ana aralık blok bootstrap'in 2,5 ve 97,5. yüzdelikleri; hücre bootstrap aralığı yan yana verilir.
   - Eşik, verideki ölçüt aralığının dışına düşerse ya da eğim ≤ 0 ise (olasılık sıcaklıkla artmıyorsa) **"tanımsız"** sayılır. Bootstrap'te tanımsız çıkan tekrarların oranı yazılır; aralık yalnız tanımlı tekrarlardan hesaplanır.
   - **H-4 hedefi** (taslak: "seçilen eşik ±0,5 °C güven aralığıyla verilmiş"): blok bootstrap aralığının yarı genişliği ≤ 0,5 °C ise **tuttu**; değilse **tutmadı**. Tanımsız tekrar oranı %5'i aşarsa da **tutmadı**.
   - Seçilen ölçüt bir ay ölçütüyse eşik "ay sayısı" olarak verilir; °C cinsinden H-4 hedefi bu ölçütte tanımlı olmaz ve "tutmadı (ölçüt °C değil)" yazılır. Kış minimumu eşiği yine ikincil olarak verilir.
8. **H1, birinci kısım (15–15,5 °C izotermi):** kış minimumu eşiğinin blok bootstrap aralığına bakılır.
   - Aralık tamamen 15,0–15,5 °C'nin içindeyse "uyumlu".
   - Aralık bu bantla örtüşüyorsa "dışlanamadı".
   - Hiç örtüşmüyorsa "tutmadı".
9. **Çoklu deneme.** Üç ay ölçütü (14/15/16 °C) aynı fikrin üç denemesi. Biri öne çıkarsa bu not edilir ve üçünün sonucu da verilir.
10. **Kıyı tanımı.** Ana karar yalnız ana kıyı tanımıyla verilir: ≤ 25 km ve toplama alanında en az bir 0–50 m nokta; 351 hücre (#89). Aynı analiz şunlarla da yapılır ve yan yana verilir:
    - yalnız 25 km;
    - ilk tanım "%5 kendi karesi";
    - Marmara'sız ana tanım (≥ 40,2°K ve 26,6–30°D kutusu çıkarılır; çalışma planı: "#15'te Marmara'lı ve Marmara'sız karşılaştırma yapılacak").

    Bunlar kazanan seçemez. Karar ya da en iyi ölçüt tanıma göre değişirse "tanıma duyarlı" diye yazılır.
11. **Tarih hassasiyeti (taslak Faz 4 duyarlılığı):** yalnız `tarih_hassasiyeti` "gun" ya da "ay" olan kayıtlarla tekrarlanır. "yil" hassasiyetli kayıtlar çıkarılır, hücrelerin ilk kayıt yılı yeniden hesaplanır.
12. **Ayrıntılar.**
    - Hücrenin ilk kayıt yılı, süzülmüş kayıtlarının en küçük `yil` değeridir. 2026 kayıtları da sayılır; ama 2026 satırı olmadığı için yalnız "2025'e kadar ulaşmamış" anlamına gelir.
    - Satırlar: seçilen kıyı hücrelerinin 2013–2025 arasındaki bütün yılları. Bir ölçüt boşsa o hücre × yıl bütün modellerden çıkar (karar 2).
    - Bootstrap tekrarında bir model geçersizse (karar 4) o tekrar "geçersiz" sayılır ve oranı yazılır.
    - Yıllı modelde (karar 6) eşik verilmez; yalnız AIC sıralaması.

### Ne söylenemeyecek
- Sıcaklık yayılımı "belirliyor" denemez; ilişki gözlemsel.
- Ölçütler birbirine çok bağlı (sıcak yer her ölçütte sıcak). Küçük AIC farkları ölçütün kendisinden çok örnekleme gürültüsünü yansıtabilir.
- "0" "tür orada yok" demek değil, "o yıla kadar kayıt yok" demek. Kayıt çabası bölgeye göre değişiyor (az örneklenen kıyılar 0 görünür). Bu, eşiği ve AIC'yi etkileyebilir; düzeltilmez, sınırlılık olarak yazılır.

## Sonuçlar (yöntemden sonra eklendi)

Yöntemde sonradan değişen bir şey yok. Sayılar `data/olcut_karsilastirma.json`'dan alındı.

> **#82'den sonra (2026-12-26):** ORMEF tek sürüme (OBIS) geçince hat baştan çalıştı ve bu bölümün sayıları yeni çıktıyla güncellendi. Karar değişmedi (kış minimumu en iyi), ama fark daraldı. Önceki (iki sürümlü) sayılar: ilk iki ölçüt arasında ΔAIC 46,2, blok bootstrap'te kış minimumu %81,1, eşik 17,08 °C (16,66–17,81); uzaklık + yıl modelinde "ayırt edilemedi". Eski ve yeni sayıların tablosu: `docs/analiz-yontem-notu.md` bölüm h. Ana modellerin AIC'si ve eşiği sklearn'ün cezasız modeliyle (`C=inf`) ayrıca hesaplandı; altı modelde de aynı çıktı.

### Veri
- Ana kıyı tanımı: 351 hücre × 13 yıl (2013–2025) = 4.563 satır. Boş ölçüt yok, satır düşmedi.
- 1 olan satır 1.428. 2025'e kadar ulaşılan hücre 182; 2013'te 11 (Levant), 2019'da 117.
- Altı modelin hepsi yakınsadı; hiçbirinde uç olasılık işareti yok (ön kayıttaki adıyla "ayrışma"; aşağıdaki nota bakın). Dört kıyı tanımında da altı model geçerli.
- Havuzlanmış bootstrap'te geçersiz tekrar oranı: blok bootstrap'te ana tanım 0, yalnız 25 km %0,1 (1 tekrar), ilk tanım 0, Marmara'sız 0; hücre bootstrap'inde dördünde de 0. Uzaklıklı iki modelin blok bootstrap'inde de 0.

### AIC tablosu (ana tanım)
| Ölçüt | AIC | ΔAIC | Eşik (olasılık 0,5) | Blok bootstrap'te en iyi çıkma oranı |
|---|---|---|---|---|
| Kış minimumu | 4.727,1 | 0 | 17,21 °C | %62,9 |
| 16 °C üstü ay sayısı | 4.744,4 | 17,3 | tanımsız (tekrarların %63,9'unda tanımsız) | %33,9 |
| 15 °C üstü ay sayısı | 4.865,9 | 138,8 | tanımsız | %2,4 |
| Yıllık ortalama | 5.058,7 | 331,6 | 22,61 °C | %0,3 |
| 14 °C üstü ay sayısı | 5.076,8 | 349,7 | tanımsız | %0,5 |
| Ağustos ortalaması | 5.445,8 | 718,7 | 29,84 °C | %0 |

Hücre bootstrap'inde kış minimumu tekrarların %66,9'unda, 16 °C ölçütü %32,3'ünde en iyi.

### Karar
- **Ana karşılaştırmada en iyisi kış minimumu** (ΔAIC 17,3 ≥ 2).
- Bu karar dört kıyı tanımında da aynı (aşağıda), ama Marmara'sız tanımda fark yalnız 4,7.
- İkinci sıradaki 16 °C üstü ay sayısı yakın bir rakip: blok bootstrap'te kış minimumu tekrarların %63'ünde, 16 °C ölçütü %34'ünde birinci. İki duyarlılık analizinde ve uzaklık + yıl modelinde öne geçiyor (aşağıda). AIC satırları bağımsız sayar; blok bootstrap'in gösterdiği mekânsal bağımlılığı hesaba katmaz, bu yüzden ΔAIC tek başına farkı büyük gösterir. Doğru cümle şu: "Kış minimumu ana analizde en iyi; 16 °C üstü ay sayısından ayrımı sağlam değil."
- **Sonradan eklenen iki denetimle (aşağıda) kısa sonuç:** Kış soğuğunu ölçen değişkenler (kış minimumu ve soğuk ay sayıları) yıllık ortalamadan açıkça iyi; bu, Levant'a uzaklık ve yıl hesaba katılınca da sağlam. "En iyisi kış minimumu" ana kurala göre doğru ama koşula bağlı: uzaklık + yıl eklenince 16 °C üstü ay sayısı öne geçiyor. 17,21 °C eşiği ise yıllar havuzlandığı için yüksek; yıl yıl bakınca eşik 2016'da 17,7'den 2025'te 15,9 °C'ye iniyor; düz bir iniş değil (2022 15,4, 2024 16,6).

### Eşik ve aralığı
- Kış minimumu eşiği **17,21 °C**. Dayanma sınırı değil; `sonuclar.json`'daki 14,5 °C'lik eşikle (`esik_C`) karıştırılmamalı (bkz. "Eşiği okurken").
- Blok bootstrap aralığı (ana): **16,80–17,94 °C**; yarı genişlik 0,57 °C. Tanımsız tekrar yok.
- Hücre bootstrap aralığı: 16,93–17,57 °C.
- **H-4 eşik hedefi (±0,5 °C): tutmadı.** Önceden seçilen ana aralık blok bootstrap'i; yarı genişliği 0,57 °C. Hücre bootstrap'iyle tutardı (0,32 °C), ama o ana aralık değil.
- H-4'ün "en az 3 ölçüt karşılaştırıldı" kısmı tuttu: 6 ölçüt.
- Ay ölçütlerinde eşik çoğu zaman tanımsız. Satırların %53'ünde 16 °C üstü ay sayısı zaten 12 (yılın tamamı). Olasılık 0,5'e ancak tavanda ulaşıyor.

**Eşiği okurken:** bu sayı "kış en soğuk ayı 17 °C olan bir kıyı hücresinin, 2013–2025 arasında herhangi bir yıl, türe o yıla kadar ulaşmış olma olasılığı yarı yarıya" demek. Türün dayanabildiği en düşük sıcaklık değil. Bağımlı değişken birikimli ve yayılım daha bitmedi; soğuk ama ulaşılmamış hücreler eşiği yukarı çeker. Ana analizdeki kayıtlı hücrelerin kış sıcaklığının 5. yüzdeliği (14,70 °C; `sonuclar.json`, `hucre_kis_sst_p05`) başka bir soruyu yanıtlıyor. İki sayı birbirinin yerine kullanılamaz.

### H1'in iki kısmı
1. **Kış minimumu yıllık ortalamadan daha iyi mi? Desteklendi.**
   - ΔAIC 331,6.
   - Blok bootstrap'te fark tekrarların %99,7'sinde ≥ 2; aralık 73,6–535,7.
   - Dört tanımda, 1991–2025'te, yıl eklenmiş modelde ve gün/ay kayıtlarıyla da ≥ 2.
   - Bu, ölçülen en sağlam sonuç.
2. **15–15,5 °C izotermi: tutmadı** (önceden yazılan kurala göre).
   - Kış minimumu eşiğinin blok aralığı (16,80–17,94 °C) 15–15,5 °C bandıyla örtüşmüyor; bandın üstünde.
   - Ama yukarıdaki not geçerli: 0,5 olasılık eşiği "dayanma sınırı" değil. Bu sonuç "yayılım cephesi 15–15,5 °C'de duruyor" fikrini çürütmez, yalnız bu ölçümle desteklemez.

### Duyarlılıklar
| Analiz | Hücre | En iyi | İlk iki arasındaki ΔAIC | Kış − yıllık ΔAIC | Kış min. eşiği (blok aralığı) |
|---|---|---|---|---|---|
| Ana tanım | 351 | kış min. | 17,3 | 331,6 | 17,21 (16,80–17,94) |
| Yalnız 25 km | 376 | kış min. | 20,8 | 316,6 | 17,37 (16,95–18,09) |
| İlk tanım (%5 kendi karesi) | 225 | kış min. | 32,1 | 222,1 | 17,44 (16,72–18,40) |
| Marmara'sız | 331 | kış min. | 4,7 | 303,0 | 17,22 (16,78–17,96) |
| 1991–2025 (ana tanım) | 351 | kış min. | 257,0 | 378,4 | 18,38 (bootstrap yok) |
| Yalnız gün/ay kayıtları | 351 | **16 °C üstü ay** (kış min. üçüncü) | 32,1 | 289,1 | 18,07 (bootstrap yok) |
| Yıl eklenmiş model | 351 | **16 °C üstü ay** | 41,8 | 319,7 | eşik verilmez |

- Dört kıyı tanımında da karar ve H-4 sonucu aynı (H-4 dördünde de tutmadı). İlk tanımda blok bootstrap'te kış − yıllık farkının alt ucu 18,5; fark tekrarların %98,6'sında ≥ 2.
- Yıl eklenince ve yalnız gün/ay hassasiyetli kayıtlarla 16 °C üstü ay sayısı kış minimumunun önüne geçiyor (gün/ay kayıtlarıyla kış minimumu 15 °C ölçütünün de gerisinde). Kış minimumu ile 16 °C ay ölçütü arasındaki sıra sağlam değil.

### Çoklu deneme notu
Üç ay ölçütü (14/15/16 °C) aynı fikrin üç denemesi. En iyi çıkan ay ölçütü (16 °C) üçü içinden seçildiği için iyiliği biraz abartılı görünür. Ana analizde ay ölçütleri kazanmadı. Ama iki duyarlılıkta 16 °C öne geçti; bunu "16 °C kritik sınır" diye okumak bu çoklu denemeyi görmezden gelmek olur.

### Ne söylenemez
- Sıcaklığın yayılıma yol açtığı söylenemez; ilişki gözlemsel.
- AIC farkları büyük görünüyor, ama satırlar bağımsız değil. Asıl güven ölçüsü bootstrap oranları: kış minimumu blok tekrarlarının %63'ünde en iyi, %37'sinde değil (%34'ünde 16 °C ölçütü).
- 17,21 °C türün yaşayabildiği en düşük sıcaklık değil (bkz. "Eşiği okurken").
- "0" "yok" demek değil, "kayıt yok" demek; az örneklenen kıyılar sonucu etkileyebilir.
- Sıcaklık o yılın değeri, bağımlı değişken birikimli; bu uyumsuzluk ilişkiyi zayıflatabilir (yöntem, karar 3).

## Sonradan eklenen denetimler (yöntemde yoktu, sonradan eklendi)

Bu iki denetim ana oturumun bağımsız doğrulamasından sonra eklendi. **Önceden yazılan karar, eşik (17,21 °C), H-4 ve H1 sonuçları aynen geçerli; bu bölüm onları değiştirmez**, yalnız nasıl okunacaklarını sınırlar. Sayılar `data/olcut_karsilastirma.json` → `sonradan_eklenen_denetimler`.

### 1. Eşik yıllar içinde düşüyor
Kış minimumu modeli her yıl ayrı kuruldu. Her yılda 351 hücre var. Aralıklar 2°'lik blok bootstrap'iyle hesaplandı (1.000 tekrar, tohum 0).

| Yıl | Ulaşılmış hücre | Eşik (°C) | Blok aralığı | 15–15,5 °C bandına göre |
|---|---|---|---|---|
| 2013 | 11 | — (model geçersiz: uç olasılık işareti; sınıflar ayrışmıyor) | — | — |
| 2014 | 27 | tanımsız (veri aralığı dışında) | tekrarların %95'inde tanımsız | — |
| 2015 | 42 | 17,36 (model geçersiz: uç olasılık işareti; güvenilmez) | tekrarların %99'u geçersiz | — |
| 2016 | 52 | 17,73 | 17,44–17,99 (%16 tanımsız, %27 geçersiz) | üstünde |
| 2017 | 75 | 16,86 | 16,51–17,27 (%18 geçersiz) | üstünde |
| 2018 | 91 | 17,45 | 17,05–17,96 | üstünde |
| 2019 | 117 | 16,65 | 16,34–16,98 | üstünde |
| 2020 | 149 | 16,21 | 15,75–16,80 | üstünde |
| 2021 | 166 | 16,25 | 15,43–17,17 | örtüşüyor |
| 2022 | 169 | 15,42 | 14,78–16,05 | bandı içine alıyor |
| 2023 | 171 | 16,09 | 15,11–17,00 | örtüşüyor |
| 2024 | 176 | 16,65 | 15,80–17,42 | üstünde |
| 2025 | 182 | **15,92** | **14,87–16,90** | **bandı içine alıyor** |

- Havuzlanmış 17,21 °C, büyük ölçüde türün henüz ulaşmadığı erken yılların eklenmesinden geliyor. Bu yüzden "sınır sıcaklık" gibi okunamaz. 1991–2025'te eşiğin 18,38 °C çıkması da aynı nedenden.
- H1'in 15–15,5 °C kısmının "tutmadı" sonucu, seçilen yıl penceresine bağlı. 2025'in aralığı bandı içine alıyor, ama aralık 2,0 °C genişliğinde. Bu "H1 tuttu" demek değil; yalnız "son yılda bant dışlanamıyor" demek. Önceden yazılan kural havuzlanmış eşiğe göre; o sonuç "tutmadı" olarak kalıyor.
- Düşüşün nedeni ayrılamıyor. Yayılımın soğuk kıyılara ilerlemesi, o yılların kışlarının farkı ve kayıtların birikmesi aynı yöne çalışıyor.
- Eşiğin seyri: güvenilir ilk yıl olan 2016'da 17,7 °C, 2025'te 15,9 °C. İniş düz değil: 2022'de 15,4, 2024'te 16,6.
- **2013 ve 2015'te model neden geçersiz?** Ön kayıttaki "ayrışma denetimi" aslında bir **uç olasılık işareti**: herhangi bir tahmin olasılığı 1e-8'den küçükse model geçersiz sayılıyor. Bu iki yılda sınıflar kış sıcaklığında ayrışmıyor:
  - Ulaşılmamış hücrelerden 136'sı (2013) ve 83'ü (2015), ulaşılmış en soğuk hücreden daha sıcak.
  - Model yakınsıyor. Ama ulaşılmış hücre az ve hepsi 16,4–17,7 °C'de olduğu için eğim dik çıkıyor. Bu dik eğim en soğuk hücrelere (7–12 °C; Marmara ve kuzey Ege) 1e-8'den küçük olasılık veriyor.
  - Yani işaret gerçek ayrışmayı değil, yalnız uç olasılığı gösteriyor. Kural değişmedi (bu yıllar yine geçersiz). Sınırlılık şu: ölçüt, sınıflar örtüşürken dik ama sonlu bir eğimde de tetikleniyor. 2016–2017 bootstrap'indeki geçersiz tekrarlar (%27, %18) da aynı nedenden.
  - Bu yıllarda ulaşılmış hücre az. Eşik zaten güvenilir olmazdı.
  - Havuzlanmış ana modellerde işaret hiç tetiklenmedi (yukarıda).
- JSON'da alanın adı `ayrisma` iken `uc_olasilik` oldu; yıl yıl tabloya gerçek örtüşme sayısı (`ortusen_ulasilmamis`) eklendi.

### 2. Levant'a uzaklık karıştırıcısı
Tür Levant'tan yayıldı ve Levant aynı zamanda en sıcak kıyı. Bu yüzden sıcaklık, "kaynağa yakınlık"ın yerine geçiyor olabilir. Her ölçüt modeline Levant'taki bir noktaya (33,9°K 35,5°D) uzaklık eklendi. Uzaklık kuş uçuşu (büyük daire); deniz yolu değil, bu bir sınırlılık.

| Model | En iyi | ΔAIC: kış min. / 16 °C / 15 °C | Kış − yıllık ΔAIC | Blok bootstrap: kış − yıllık ≥ 2 | Kış eğimi pozitif |
|---|---|---|---|---|---|
| Ölçüt (ana) | kış min. | 0 / 17,3 / 138,8 | 331,6 | %99,7 | — |
| Ölçüt + uzaklık | kış min. | 0 / 17,5 / 77,5 | 334,9 | %99,8 | %100 |
| Ölçüt + uzaklık + yıl | **16 °C üstü ay** (15 °C ikinci) | 54,8 / 0 / 23,1 | 300,5 | %99,6 | %100 |
| Yalnız 2025, ölçüt | ayırt edilemedi (15 °C önde) | 10,9 / 1,5 / 0 | 38,9 | bootstrap yok | — |
| Yalnız 2025, ölçüt + uzaklık | ayırt edilemedi (16 °C önde) | 7,0 / 0 / 1,0 | 42,7 | bootstrap yok | — |

- Blok bootstrap'te en iyi çıkma oranları: uzaklıklı modelde kış minimumu %63,0, 16 °C %28,7. Uzaklık + yıl modelinde kış minimumu %5,9, 15 °C %24,8, 16 °C %58,2.
- **Sağlam olan:** kış soğuğunu ölçen değişkenler (kış minimumu ve 15/16 °C üstü ay sayısı) yıllık ortalamadan ve Ağustos'tan iyi. Uzaklık ve yıl eklense de kış − yıllık farkı ≥ 2; kış eğimi her tekrarda pozitif.
- **Koşula bağlı olan:** "en iyisi kış minimumu". Ana kurala göre doğru, ama uzaklık + yıl eklenince 16 °C üstü ay sayısı açıkça öne geçiyor (ΔAIC 23,1; #82'den önce "ayırt edilemedi" idi), yalnız son yıla bakınca da soğuk ay sayılarından ayırt edilemiyor.
- Bağımsız doğrulama (#82 öncesi veriyle): ana oturumun ayrı betiği uzaklığı düz yaklaşımla hesapladı (enlem × 111 km, boylam × 111 × cos 36°). Bu yaklaşımın büyük daireden farkı en çok 40 km. Aynı yaklaşım bu betikle denendiğinde sayılar birebir çıkıyor: 16 °C 41,6 geride; uzaklık + yılda kış 22,8 geride; 2025 kesiti aynı. Tablodaki küçük farklar yalnız uzaklık formülünden.

## Yürütücünün yorumu

*Tuğba Tuana Kaygısız, 2026-12-26*

**Kış sıcaklığının daha iyi çıkması ne demek?** Balığın bir kıyıya ulaşıp ulaşmadığını, oranın kışın ne kadar soğuduğu, yıl boyunca ortalama ne kadar sıcak olduğundan daha iyi açıklıyor. Bu bir ilişki; soğuğun balığı durdurduğunu tek başına kanıtlamaz.

**17 °C neden dayanma sınırı değil?** 17 °C, balığın bir kıyıya ulaşmış olma ihtimalinin yarı yarıya olduğu sıcaklık. Bir yerde kayıt olmaması oranın çok soğuk olduğunu göstermez, balık oraya henüz varmamış ya da kimse görmemiş olabilir. Zaten daha soğuk kıyılarda da kayıt var.

**Eşik yıllar içinde neden düşmüş olabilir?** Balık önce en sıcak kıyılara ulaştı, sonra kuzeydeki daha soğuk yerlere yayıldı. Kayıtların birikmesi ve o yılların kış sıcaklığı da etkilemiş olabilir; hangisinin ne kadar etkilediğini bu veriyle ayıramıyoruz.

Yardımcı sorular:
1. Kış minimumu yıllık ortalamadan açıkça daha iyi çıktı. Bunu kendi cümlenle nasıl söylerdin?
2. 17 °C eşiği ile daha önce bulduğumuz 14,7 °C (5. yüzdelik) neden farklı? Hangisi "türün dayanabildiği sınır" sorusuna daha yakın?
3. Kış minimumu ile "16 °C üstü ay sayısı" bazı analizlerde yer değiştiriyor. Sence ikisi aynı şeyi mi ölçüyor?
4. H1'in 15–15,5 °C kısmı bu yöntemle tutmadı. Bunu raporda nasıl yazmak istersin?
5. Eşik 2016'da 17,7 °C'den 2025'te 15,9 °C'ye iniyor, ama düz bir çizgide değil. Sence neden?
