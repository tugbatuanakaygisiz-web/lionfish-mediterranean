# Literatür Arama Kaydı

`docs/literatur-listesi.md`'deki yayınların hangi aramalarla bulunduğunu kayda geçirir; böylece tarama
başkası tarafından tekrarlanabilir. Her satır bir aramadır. "Sonuç" veri tabanının bildirdiği sayıdır.

**Neden ayrı bir kayıt:** H1'de (2026-11-01) liste hazırlanırken yapılan aramalar tek tek yazılmadı
(listede yalnız "DergiPark, Ege JFAS, Google Scholar benzeri web aramaları ve Crossref" yazıyordu).
O aramaların sorgu ve sonuç sayıları geriye dönük bilinmiyor; bu kayıt #37 (madde 5) ile başlıyor.

## Aramalar

| Tarih | Veri tabanı | Sorgu (alan) | Sonuç | Listeye eklenen | Not |
|---|---|---|---|---|---|
| 2026-11-01 | Google Scholar | `"Pterois miles" Turkey`, 2014– | — | — | **Engellendi:** "unusual traffic" robot doğrulaması çıktı; aşılmadı. Yürütücü kendi tarayıcısından yapacak |
| 2026-11-03 | Google Scholar (Yürütücünün Chrome'u) | `"Pterois miles" Turkey`, yıl 2014– | ~781 | 18 (#41–#58) | İlk 50 sonuç okundu (3 sayfa). 2. ve 4. sayfada robot doğrulaması çıktı; birincisini Yürütücü geçti, ikincisinde durduruldu. 50 sonucun 23'ü listede zaten vardı; konu dışı/alan dışı olanlar eklenmedi (ör. Adriyatik, Atlantik derlemesi, zehirlenme, risk taraması Filiz vd. 2017, Rodos kongre bildirisi) |
| 2026-11-03 | DergiPark (Yürütücünün Chrome'u; doğrulamayı Yürütücü geçti) | `Pterois miles` (makale) | 349 | 4 (#59–#62) | Sorgu "miles" kelimesini de eşleştiriyor; ~20. sonuçtan sonrası konu dışı (Miles-Huberman, Miles ve Snow…). İlk sayfa okundu |
| 2026-11-03 | DergiPark | `Pterois` (makale) | 25 | (yukarıdakilerle aynı) | 25'in tamamı okundu; listede olmayan 4'ü eklendi. Eklenmeyenler: zehir/biyomedikal derleme (Uyan 2022), zehirlenme (Tanrıverdi ve Gökoğlu 2022), *P. volitans* toksin biyoinformatiği (Çavaş ve Bilgin 2021) |
| 2026-11-03 | DergiPark | `aslan balığı` (makale) | 7.916 | 0 | Kelimeleri ayrı eşleştiriyor; ilgili sonuçlar ilk 8'de, hepsi listede. Ek: Kara 2025 (gıda olarak aslan balığı; kayıt yok, eklenmedi) |
| 2026-11-03 | DergiPark | `lionfish` (makale) | 21 | 0 | 21'in tamamı okundu; yeni kayıt içeren yayın yok (zehir, eğitim, tedavi yazıları eklenmedi) |
| 2026-11-01 | YÖK Ulusal Tez Merkezi | `Pterois` (Tümü) | 10 tez | 5 tez (#36–#40) | 2'si listedeki makalelerin tez hâli (Dağhan 2020 → #8; Yılmaz 2024 → #9 ile aynı veri). 3'ü konu dışı (besin ağı modeli, ağır metal, protein eldesi) |
| 2026-11-01 | YÖK Ulusal Tez Merkezi | `aslan balığı` (Tümü) | 7 tez | 0 yeni | 6'sı `Pterois` aramasında da çıktı; 1'i gastronomi (konu dışı) |
| 2026-11-01 | Web araması | `"Pterois miles" "Ulusal Su Ürünleri Sempozyumu" bildiri kitabı` | 10 bağlantı | 0 | Bildiri kitabı değil, hep dergi makaleleri çıktı |
| 2026-11-01 | Web araması | `Ulusal Su Ürünleri Sempozyumu bildiri özetleri kitabı pdf` | 10 bağlantı | 0 | Yalnız 19. sempozyum (Sinop, 2017) kitabı bulundu: sinop.edu.tr'de PDF. Yürütücü indirdi; içinde arama bir alt satırda |
| 2026-11-01 | 19. Ulusal Su Ürünleri Sempozyumu bildiri özetleri kitabı (Sinop, 12–15 Eylül 2017; 266 sayfa, sinop.edu.tr) | Tam metinde `Pterois`, `aslan bal`, `lionfish`, `firefish` | 0 | 0 | Kitabın metni okunabiliyor ("istilacı" 5, "yabancı tür" 10 kez geçiyor); aslan balığı bildirisi yok. 2017'de tür Türkiye'de yeni (ilk kayıt 2014), beklenen bir sonuç |
| 2026-11-01 | Web araması | `"aslan balığı" "Ulusal Deniz Bilimleri Konferansı" bildiri özetleri kitabı Pterois` | 10 bağlantı | 0 | Konferans kitabı çıkmadı |
| 2026-11-01 | Web araması | `Ulusal Deniz Bilimleri Konferansı bildiri özetleri kitabı pdf` | 10 bağlantı | 0 | Kitap PDF'i bulunamadı; 5. (KTÜ, 2022), 6. (Rize, 2024), 7. (2026) konferans yalnız tek tek özet olarak AVESİS'te görünüyor |

## Yapılamayanlar (Yürütücü için)

1. [ ] **Google Scholar:** `"Pterois miles" Turkey` ilk 50 sonuç tamam (3 Kasım). Kalan: 51–100. sonuçlar ve `"Pterois miles" Türkiye` sorgusu (her sayfada robot doğrulaması çıkıyor).
2. [x] **DergiPark:** 4 sorgu tarandı (3 Kasım), 4 yayın eklendi.
3. [x] **Ulusal Su Ürünleri Sempozyumu:** 19. (2017) tarandı, sonuç yok. 20.–22. (2019–2023) kitapları **erişilemedi** — internette bulunamadı; Yürütücü kararıyla kapatıldı (2026-11-03).
4. [x] **Ulusal Deniz Bilimleri Konferansı:** kitaplar **erişilemedi** — PDF bulunamadı; Yürütücü kararıyla kapatıldı (2026-11-03).
