# Veri Lisansı / Data License

**Kod:** MIT ([`LICENSE`](LICENSE)). **Veri:** [Creative Commons Attribution-NonCommercial 4.0 (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/).

Bu repodaki veri dosyaları (`data/` altındaki ham, temiz ve türetilmiş dosyalar; `sekiller/` altındaki, bu verilerden üretilen figürler) CC BY-NC 4.0 ile paylaşılır: atıfla kullanılabilir, ticari amaçla kullanılamaz.
Neden: GBIF indirmesindeki kayıtların bir kısmı CC BY-NC 4.0 lisanslıdır; bu kayıtlardan **türetilen** her veri de (`data/temiz_kayitlar.csv`, `data/yayilim_cephesi.csv` ve benzerleri) en az aynı koşulu taşımak zorundadır.

*Data files in this repository (`data/`, and figures in `sekiller/` derived from them) are released under CC BY-NC 4.0: free to use with attribution, not for commercial use. Derived data inherits this licence because part of the GBIF download is CC BY-NC 4.0.*

## Kaynaklar ve atıflar

- **GBIF:** GBIF.org (31 October 2026) GBIF Occurrence Download https://doi.org/10.15468/dl.8yec2h (CC BY-NC 4.0; 3.162 kayıt, 12 veri seti).
- **OBIS:** OBIS (2026) Ocean Biodiversity Information System. Intergovernmental Oceanographic Commission of UNESCO. https://obis.org. Erişim: 2026-10-31.
- **ORMEF** (OBIS; temiz kayıtların %57'si): Azzurro E, D'Amen M, Biancone N (2026). ORMEF_v1: Occurrence Records of Mediterranean Exotic Fishes (updated to 01/01/2026). Version 1. CC BY-NC 4.0.
- **NOAA CoralTemp:** NOAA Coral Reef Watch (2018, sürekli güncelleniyor). NOAA Coral Reef Watch Version 3.1 Monthly Global 5km Satellite Coral Bleaching Heat Stress Monitoring Product Suite (CoralTemp aylık SST, `CRW_sst_v3_1_monthly`). NOAA PIFSC OceanWatch ERDDAP. Erişim: 2026-12-25.
  (Biçim `docs/veri-kaynaklari.md`'den aynen alındı; son kullanımdan önce NOAA'nın kendi atıf sayfasından kontrol edilmeli.)
- **Türkçe literatür kayıtları** (`data/raw/literatur_kayitlari.csv`): Kayıtlardaki olgular (yer, tarih, derinlik) kaynak yayınlara aittir; her satır kendi yayınına atıflıdır (`liste_no`, `kaynak_kunye`, `yayindaki_yer`; liste: `docs/literatur-listesi.md`). Bu dosyada yalnız olgular derlenmiştir, yayınların metni ya da PDF'leri yoktur; yayınların telif hakkı yazarlarına/dergilerine aittir.
- **Kıbrıs zemin haritası** (yalnız simülasyon haritasının bilgi kutusunda gösterilir; depoda kopyası yok, analizde kullanılmaz): Department of Fisheries and Marine Research (DFMR), Cyprus. Habitat map of the coastal waters of Cyprus in the Eastern Mediterranean Sea (CY005001). EMODnet Seabed Habitats. CC-BY 4.0. https://emodnet.ec.europa.eu/geonetwork/srv/api/records/decd1149-b37e-41b5-a379-b068d9782920. Erişim: 2027-01-02.

Ayrıntı: [`docs/veri-kaynaklari.md`](docs/veri-kaynaklari.md).
