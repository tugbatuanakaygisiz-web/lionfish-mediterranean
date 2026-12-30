# OBIS mpaeu modeliyle karşılaştırma (#106)

> **Bu kural hiçbir karşılaştırma sonucuna bakılmadan yazıldı**, ayrı bir commit olarak atıldı ve hesaptan önce
> GitHub'a itildi. Sonuç ne çıkarsa çıksın kural değiştirilmez; sonuçlar §8'e sonradan eklenir.
> Önceden bakılanlar yalnız mpaeu'nun **kayıt ve ayar dosyaları** (`log.json`, `thresholds.parquet`,
> `varimportance.parquet`, `cvmetrics.parquet`, raster başlıkları); tahmin raster'ının çalışma alanımızdaki
> değerlerine bakılmadı. Bizim taraf: §5 senaryolarının bugünkü haritası (`data/senaryo_hucre.csv`, önceden biliniyor).

**Soru:** Başka bir ekibin, başka değişkenlerle kurduğu bir dağılım modeli, bizim modelimizin uygun bulduğu kıyıları
uygun buluyor mu? **Kendi modelimiz değişmez; yeni model denemesi yoktur.**

**Bu bir bağımsız doğrulama değildir.** İki model de büyük ölçüde aynı OBIS/GBIF kayıtlarından besleniyor. Uyuşma
"iki farklı yol aynı kayıtlardan benzer harita çıkarıyor" demektir, "modelimiz doğru" demek değildir. Uyuşmazlık
olduğu gibi verilir ve nedeni yalnız iki modelin bilinen farklarıyla tartışılır (§2).

## 1. Hangi dosya

- **mpaeu:** OBIS'in MPA Europe projesi için ürettiği *P. miles* (AphiaID 218077) modeli, `model=mpaeu`, model tarihi
  2025-06-16, obissdm 1.2.0. Kaynak: `https://obis-maps.s3.amazonaws.com/sdm/species/taxonid=218077/model=mpaeu/`.
- **Kullanılan katman:** **ensemble**, bugünkü iklim: `predictions/taxonid=218077_model=mpaeu_method=ensemble_scen=current_cog.tif`,
  1. bant (`current`; 2. bant `current_sd` kullanılmaz). Ensemble, iyi bulunan iki algoritmanın (rastgele orman ve
  XGBoost; MaxEnt başarısız) ortancasıdır (`log.json`: `model_good`, `model_result`).
  Değerler 0–1 uygunluğun 100 katı, tam sayı; 255 = veri yok (denizde değil). 0,05° ızgara, kenar −180 / 90.
- **Maske:** `predictions/..._what=mask_cog.tif`, 4. bant `fit_region_max_depth` (mpaeu'nun haritalarda varsayılan
  gösterdiği maske: modelin kurulduğu bölgeler ve kayıtların en büyük derinliği). Maskenin 0 olduğu piksel "uygun
  değil" sayılır.
- **Eşik:** `metrics/..._what=thresholds.parquet`, `ensemble` satırı, `max_spec_sens` = **0,6399**. Piksel uygun =
  değer / 100 ≥ eşik (mpaeu belgesinin kuralı: ≥).
- Yalnız bu dosyalar indirilir (tahmin ~11 MB, maske ~1 MB, küçük ayar dosyaları). Ham dosyalar depoya girmez
  (`data/raw/mpaeu/`, `.gitignore`'da); depoya yalnız 0,25° hücre tablosu girer.

## 2. İki modelin farkları (kendi dosyalarından)

| | Bizim model (§3, ikinci deneme) | mpaeu (ensemble) |
|---|---|---|
| Değişkenler | Kış minimumu (`kis_min`), Ağustos ortalaması, sığ alan (log), tuzluluk, klorofil (log) | `thetao_max`, `thetao_range`, `bathymetry_mean`, `sws_max`, `so_min`, `o2_min`, `rugosity` (`log.json`: `variables`, en iyi hipotez `complexity`) |
| En düşük sıcaklık | Var (ana değişken) | **Doğrudan yok.** Ama en yüksek sıcaklık ve sıcaklık aralığı birlikte en düşüğü belirler (en düşük = en yüksek − aralık); ağaç modelleri bunu dolaylı öğrenebilir. "mpaeu kış sıcaklığını bilmiyor" denmez |
| Sıcaklık katmanı | Deniz yüzeyi (CoralTemp) | Ortalama derinlik katmanı (`hab_depth: depthmean`; dip ile yaşayan türler için) |
| Yıllar | 2016–2025 ortalaması (CoralTemp) | Bio-ORACLE "bugün" dönemi 2000–2020 (mpaeu belgesi, `sdms.qmd`) |
| Çözünürlük | 0,25° kıyı hücresi | 0,05° piksel |
| Kayıtlar | GBIF + OBIS + Türkçe literatür, temizlenmiş, yalnız Doğu Akdeniz; 255 model hücresi | OBIS + GBIF (mpaeu indirmesi), bütün dünya: yerli alan (Kızıldeniz, Hint Okyanusu) ve Akdeniz; 358 nokta (`model_fit_points`) |
| Arka plan | Hedef-grup (19 kıyı balığı; gözlem çabası düzeltmesi) | 10.000 arka plan noktası (`background_size`) |
| Doğrulama | 2°'lik mekânsal blok, 200 bölümleme, AUC | 8,9°'lik mekânsal blok (`block_size`), ana ölçüt sürekli Boyce (CBI ≥ 0,3 eşiği); 12 bağımsız nokta |
| "Uygun" | Her bölümün TSS eşiği; 200 bölümlemenin en az yarısında uygun | Tek ensemble, `max_spec_sens` (TSS'yi en büyük yapan eşik) |

İki tarafta da eşik **aynı ilkeyle** seçilir: duyarlılık + özgüllük toplamını en büyük yapan değer.

## 3. 0,25° kıyı hücrelerine taşıma

- **Hücreler:** bizim 351 kıyı hücremiz (`data/senaryo_hucre.csv`; #89 tanımı). Başka hücre eklenmez.
- Her hücre merkez ± 0,125°'lik bir karedir; kenarları mpaeu ızgarasının kenarlarına denk gelir, yani karede tam
  **25 mpaeu pikseli** vardır (piksel merkezi karenin içinde olanlar).
- **Geçerli piksel:** değeri 255 olmayan (denizde) piksel.
- **mpaeu hücre değerleri:** geçerli piksellerin ortalama uygunluğu (`mpaeu_ort`, maske uygulanmış) ve uygun
  piksellerin geçerli piksellere oranı (`mpaeu_uygun_pay`).
- **Hücre mpaeu'ya göre uygun:** geçerli piksellerin **en az yarısı** uygun (bizim "bölümlemelerin en az yarısı"
  kuralının karşılığı; tam yarı uygun sayılır).
- **Geçerli pikseli olmayan hücre:** "karşılaştırılamaz"; sayısı yazılır, ölçülere girmez.

## 4. Örtüşme ölçüsü (ana sonuç)

Karşılaştırılabilen hücrelerde 2 × 2 tablo: ikisi de uygun (a), yalnız bizim (b), yalnız mpaeu (c), ikisi de değil (d); n = a + b + c + d.

1. **Jaccard örtüşmesi** = a / (a + b + c): iki modelden en az birinin uygun bulduğu hücrelerin ne kadarını ikisi
   birden uygun buluyor.
2. **Şansla beklenen Jaccard:** iki harita birbirinden bağımsız olsaydı ve uygun hücre oranları aynı kalsaydı
   (p₁ = (a+b)/n, p₂ = (a+c)/n): J₀ = p₁p₂ / (p₁ + p₂ − p₁p₂).
3. **Cohen kappası** (κ): hücre hücre uyumun şanstan ne kadar iyi olduğu (uygun oranlarındaki farkı hesaba katar).
4. **Uyum yüzdesi** = (a + d) / n ve iki modelin uygun hücre sayısı.
5. **Sürekli karşılaştırma:** bizim hücre uygunluğu (`orman_uygunluk_bugun`, 200 bölümlemenin ortancası) ile
   `mpaeu_ort` arasında Spearman sıra korelasyonu.

*Çekince:* komşu hücreler birbirine benzer (mekânsal bağımlılık). Bu yüzden J₀ ve κ'nın "şans" çizgisi iyimserdir:
bağımsız iki harita bile şanstan biraz iyi görünebilir. p değeri hesaplanmaz.

**Betimleme (ana sonuçla birlikte):** uyuşmayan hücrelerin (b ve c) nerede olduğu: Türkiye kıyısı / öteki kıyılar,
Marmara, 39°K kuzeyi / güneyi; ve bizim kayıtlı 172 hücremizin kaçını mpaeu'nun uygun bulduğu (iki model de bu
kayıtları gördüğü için bu bir doğrulama değildir, yalnız tutarlılık denetimi).

## 5. Duyarlılıklar (önceden sabit, ana sonucu değiştirmez)

- **A. Maskesiz:** mpaeu maskesi uygulanmadan.
- **B. Gevşek kıyı:** hücre, geçerli piksellerinden **en az biri** uygunsa uygun (kıyıdaki birkaç pikselin kaybolmaması için).
- **C. Aynı sayıda hücre:** eşik yok; `mpaeu_ort`'a göre en yüksek k hücre uygun sayılır, k = bizim uygun hücre
  sayımız (iki modelin uygun alan büyüklüğü farkını ortadan kaldırır; yalnız sıralama karşılaştırılır).
- **D. Başka eşik:** mpaeu `p10` eşiği (ensemble, 0,695).

## 6. Okuma kuralı (önceden)

- **κ ≥ 0,4 ve J, J₀'ın açıkça üstünde:** "iki model kıyıların büyük kısmında aynı yerleri uygun buluyor."
- **0,2 ≤ κ < 0,4:** "kısmen uyuşuyor"; uyuşmayan yerler betimlenir.
- **κ < 0,2:** "uyuşmuyor"; bu olduğu gibi yazılır, modelimiz değiştirilmez.
- **Uygun oranı aşırıysa:** mpaeu karşılaştırılabilen hücrelerin %90'ından fazlasını (ya da %10'undan azını) uygun
  buluyorsa κ ve J bilgi taşımaz; bu açıkça yazılır ve sonuç C duyarlılığı (aynı sayıda hücre) ve Spearman ile okunur.
- Hangi kural uygulanırsa uygulansın: uyuşma "doğruladı", uyuşmazlık "modelimiz yanlış" diye yazılmaz; ikisi de aynı
  kayıtlardan besleniyor ve farklı soruları cevaplıyor (biz Doğu Akdeniz'de gözlem çabasına göre düzeltilmiş
  yerleşme, mpaeu dünya ölçeğinde nerede bulunabileceği).

## 7. Çıktılar

- `scripts/mpaeu.py` (indirme `--indir`, hesap); test `tests/test_mpaeu.py`.
- `data/mpaeu_hucre.csv` (351 hücre), `data/mpaeu_karsilastirma.json` (ölçüler, duyarlılıklar, dosya adları ve SHA-256).
- `sekiller/10_mpaeu_karsilastirma.png`: iki modelin uygun kıyıları aynı haritada (dört renk: ikisi, yalnız bizim, yalnız mpaeu, hiçbiri).

## 8. Sonuçlar (kural commit'i `f11f012`'den sonra hesaplandı, bir kez)

`python scripts/mpaeu.py` · `data/mpaeu_karsilastirma.json` · `sekiller/10_mpaeu_karsilastirma.png`.
Hücre değerleri ayrı bir kodla (piksel merkezlerinden, proje işlevleri çağrılmadan) yeniden hesaplandı: aynı.

**Karşılaştırılabilen hücre:** 351 kıyı hücresinin **325**'i. 26 hücrede mpaeu'nun hiç deniz pikseli yok
(18'i Marmara'da, 6'sı Korint Körfezi'nde, 1'i Çanakkale Boğazı'nda, 1'i Nil deltasında): mpaeu'nun ortam katmanları bu suları kapsamıyor.
Bu 26 hücrenin yalnız 1'inde bizim kaydımız var. Hücre başına geçerli piksel ortancası 21 / 25.

| | Bizim model uygun | Bizim model uygun değil | Toplam |
|---|---:|---:|---:|
| **mpaeu uygun** | 144 | 63 | 207 |
| **mpaeu uygun değil** | 54 | 64 | 118 |
| **Toplam** | 198 | 127 | 325 |

- **Jaccard 0,55** (şansla beklenen 0,45) · **κ 0,23** · uyum %64 · Spearman ρ 0,35 (n 325).
- İki model kıyıların benzer bir payını uygun buluyor (%61 ve %64), yani fark alan büyüklüğünden değil, **yerden**.
- **Okuma kuralına göre (§6): "kısmen uyuşuyor."** Örtüşme şanstan iyi ama zayıf.

**Duyarlılıklar** (okuma hiçbirinde değişmedi, B hariç):

| | J (şansla) | κ | mpaeu uygun oranı | Okuma |
|---|---|---:|---:|---|
| A. Maskesiz | 0,55 (0,45) | 0,23 | %64 | kısmen (maske bu bölgede hiçbir pikseli değiştirmiyor) |
| B. Gevşek kıyı (en az bir piksel) | 0,60 (0,59) | 0,05 | %94 | uç oran: bilgi taşımaz |
| C. Aynı sayıda hücre | 0,53 (0,44) | 0,22 | %61 | kısmen |
| D. mpaeu `p10` eşiği | 0,51 (0,41) | 0,24 | %55 | kısmen |

**Uyuşmazlık nerede** (325 hücre):
- **39°K kuzeyi (62 hücre):** iki modelin birlikte uygun bulduğu hücre **yok**; mpaeu 23 hücreyi uygun buluyor
  (kuzey ve batı Ege), bizim model yalnız 2'sini. 37 hücreyi ikisi de uygun bulmuyor.
- **39°K güneyi (263 hücre):** 144 ortak; yalnız bizim 52 (dağınık: Kıbrıs 9, Libya–Mısır 8, Girit 7, Ege 7,
  Türkiye'nin güney kıyısı 6, kalanı Levant), yalnız mpaeu 40 (27'si 36,3°K kuzeyinde orta ve batı Ege ile Mora).
- **Türkiye kıyısı (68 hücre):** 39 ortak, yalnız bizim 6, yalnız mpaeu 15, hiçbiri 8.
- Bizim kayıtlı 171 hücremizin (karşılaştırılabilen) 133'ünü mpaeu, 135'ini bizim model uygun buluyor. İki model de
  bu kayıtları gördüğü için bu yalnız bir tutarlılık denetimidir.

**Nasıl okunur (yorum, kanıt değil):**
- En açık fark kuzeyde: mpaeu kuzey ve batı Ege'nin bir kısmını uygun buluyor, bizim model bulmuyor. Bizim
  modelin ana değişkeni kış minimumu; mpaeu'da en önemli değişken en yüksek sıcaklık (önem 0,54; aralık 0,04) ve
  sıcaklık ortalama derinlik katmanından. Kış soğuğunun kuzeyde uygunluğu kısıtladığı bizim modelde açık, mpaeu'da
  dolaylı. Bu fark iki modelin hangisinin "doğru" olduğunu göstermez: mpaeu bütün dünyadaki (yerli alan dahil)
  kayıtlarla "türün yaşayabileceği yer"i, bizim model Doğu Akdeniz'de gözlem çabasına göre düzeltilmiş
  "türün şimdiye kadar ulaştığı yer"i öğreniyor. Tür hâlâ kuzeye yayıldığı için bizim model "henüz ulaşılmadı"yı
  "uygun değil" diye öğrenmiş olabilir (README sınırlılığı); mpaeu'nun kuzeydeki uygunluğu buna uyuyor.
- Güneydeki "yalnız bizim" hücreler dağınık; ortak bir özellikleri bu çalışmada aranmadı. mpaeu'da derinlik ve
  engebe de önemli (`bathymetry_mean` 0,25, `rugosity` 0,17); fark bundan gelebilir, denenmedi.
- **Bağımsız doğrulama değildir:** iki model de aynı OBIS/GBIF kayıtlarından besleniyor. Kendi modelimiz değiştirilmedi.
