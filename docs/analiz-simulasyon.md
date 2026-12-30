# Simülasyon haritası: yöntem, sınama, sınırlar (#115)

Sayfa: `simulasyon/index.html` (veri: `scripts/simulasyon.py` → `simulasyon/veri.js`). Amaç anlatmaktır; projenin analiz sonuçları bu dosyalardan etkilenmez.

## Ne gösteriyor
1. **Kayıtlar:** analize giren 2.065 kayıt; bölge ya da nokta seçince fotoğraf ve bilgi.
2. **Balık koyma:** kıyının puanı = `senaryo_hucre.csv` `orman_uygunluk_bugun` × 100. Nedenler Shapley değerleridir. Puan "balığın görüldüğü yerlere benzerlik"tir, "burada olur" ihtimali değildir.
3. **Isınma:** suyun −1 … +1 °C değişmesi, `senaryo.py` ile aynı yöntemle 9 adımda. Uygun kıyı hücresi: −1 °C 159, bugün 199, +1 °C 222. Modelin görmediği sıcaklığa çıkan hücre sayısı +1 °C'de 143; oralardaki puana güvenilmez.
4. **Yıl yıl yayılma:** aşağıda.
5. **Risk altına girebilecek yerli balıklar:** midesinden çıktığı yayınlanmış ve 2016–2025 kaydı olan beş tür (papaz balığı, gün balığı, kardinal balığı, iskorpit, iskaroz). İzmarit de yeniyor ama bölgede 8 ham kaydı var, listeye alınmadı. Kayıtlar `scripts/simulasyon_yerli.py` ile arka plandaki eleme kurallarından geçer; önceki sürüm `arka_plan.csv` örneklemini saydığı için tekrarlı ve fazlaydı. Sayılarının **azaldığını göstermez**; bunu gösteren sayım yok.

## Yayılma modeli
- 2012'de Lübnan'daki tek hücreden başlar. Her yıl boş hücre, dolu hücrelere **denizden** yakınlığına ve kendi puanına göre dolar; modelin uygun bulmadığı hücre dolmaz. 200 deneme, tohum 0.
- İki ayar yalnız 2013–2018 kayıtlarıyla seçildi; 2019–2025 sınamadır. Karşılaştırma bakılmış 263 hücrede.

| Yöntem | Sınama hatası (Brier, küçük iyi) | 2025'te dolu (gerçekte 188) | 2025'te doğru |
|---|---|---|---|
| Model | 0,235 | 167 | %76,8 |
| İlk kural (uygunluk şartı yok) | 0,285 | 263 | %71,5 |
| Puan kullanmayan | 0,310 | 263 | %71,5 |
| Sabit hızla büyüyen halka | 0,300 | 263 | %71,5 |
| 2018'de duran | 0,265 | 98 | %65,8 |

"Her yerde var" demek %71,5 tutar; modelin kazancı küçüktür.

**Sonradan yapılan değişiklik.** Önceden yazılan ilk kural 2025'te bakılmış hücrelerin hepsini doldurdu. "Uygun olmayan hücre dolmaz" şartı bu sonuç **görüldükten sonra** eklendi; bu yüzden modelin sınama sayıları iyimserdir.

**2018'den sonraki yeni yerleri sıralama:** model AUC 0,669; halka 0,679. Yani model, yeni yerlerin **hangisi** olacağını basit halkadan daha iyi bilmiyor.

**2035'e kadar eklenen hücre:** 1 °C soğukta 54, bugünkü suda 52, 1 °C sıcakta 64. "Isınınca daha hızlı yayılıyor" denemez.

## Sınırlar
- Kayıt yılı varış yılı değildir; kayıtlar gözlem çabasına bağlıdır.
- Puanı veren model 2016–2025 kayıtlarıyla eğitildi; sınama bu yüzden tam bağımsız değildir.
- Akıntılar, avcılar ve yumurta/larva taşınması yok. Model Kuzey Ege'de fazla düşük puan veriyor.
- Kaş çevresi gibi bazı kıyı parçaları 351 hücrenin dışında kalır; harita orada en yakın hücrenin puanını, uzaklığıyla birlikte yazar.
- İskarozun kanıtı en zayıftır: yalnız Savva vd. 2020'den bir alıntı görüldü, av tablosu okunamadı.

## Yeniden üretme
`model.py --ikinci` ve `senaryo.py`'den sonra:
```
python scripts/simulasyon_puan.py && python scripts/simulasyon_isinma.py && python scripts/simulasyon_yayilim.py && python scripts/simulasyon_yerli.py && python scripts/simulasyon.py
```
Fotoğraf listesi (`scripts/simulasyon_indir.py`) GBIF'ten çekilir; GBIF değiştikçe değişir, bu yüzden hatta yoktur. Açmak için depo klasöründe `python -m http.server 8765 -d simulasyon`, sonra `http://localhost:8765/`.
