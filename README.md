# Lionfish on the move: invasion front vs. winter sea temperature in the Eastern Mediterranean

**English** · [Türkçe](README.tr.md)

How fast is the invasive lionfish (*Pterois miles*) spreading through the Eastern Mediterranean, and how is that spread related to winter sea temperature? This independent data science project answers from open biodiversity records (GBIF, OBIS, Turkish-language literature) and 40 years of satellite sea surface temperature (SST). Most of the effort went into the step that usually gets skipped: **cleaning the data before trusting it**.

Developed by **Tuğba Tuana Kaygısız**. AI assistance was used in the code and analysis.

**Live demo:** https://tugbatuanakaygisiz-web.github.io/lionfish-mediterranean/site/en.html

![Northward spread of the invasion front (leading and established edge), 2010–2026](sekiller/en/2_yayilim_cephesi.png)

**Interactive map:** [open the live map](https://tugbatuanakaygisiz-web.github.io/lionfish-mediterranean/simulasyon/index.html?dil=en) to click any coast and try "could it live here?". A simpler offline version is in [`harita/index.html`](harita/index.html) (download and open in any browser); its year slider shows each year's new records, earlier records and the two front lines.

## Key findings

- **Cleaning matters.** 47% of the raw records were duplicates of the same sighting, mostly across databases, often with different date precision and coordinates a few hundred metres apart. 12 records dated before the species reached their region are flagged and kept out of the analysis; put back in, they drop the leading-edge rate from 44.8 to 1.8 km/year. 2,077 records are clean, 2,065 enter the analysis.
- **The species moved north at about 45 km/year (2013–2025).** Leading edge (mean latitude of the 5 northernmost occupied cells) **44.8 km/year** (cell bootstrap 95% interval 34.9–50.1); established edge (the same for cells recorded in at least two years) **44.9 km/year** (30.4–56.2). 78% of records come from two sources (ORMEF, iNaturalist), so the dataset-level interval is wide (26.3–49.0 and 0.5–56.5).
- **The rate is sensitive to the amount of observation, but the share of the rate due to growing effort cannot be measured here.** Keeping at most 20 records per year gives 29.1 (leading) and 15.9 km/year (established); the northward advance holds at every effort level. But thinning records lowers the rate by itself: in a synthetic series with constant effort and a true 45 km/year front, 20 records per year give 29.7. These are **not** "corrected" rates.
- **Whether the front has stopped cannot be told.** The leading edge has been flat at 40.2°N since 2021, when observation effort also fell; the break is not significant (permutation p = 0.69) and the test has little power (~17%).
- **Winter minimum SST explains where the species has arrived better than the annual mean** (ΔAIC 332; months above 16 °C is a close rival, ΔAIC 17). The winter minimum where arrival probability crosses 0.5 is 17.2 °C (16.8–17.9). **This is not a limit the fish cannot pass**: it is high because 2013–2025 are pooled, and it falls to 15.9 °C in 2025. Likewise, 14.5 °C (5th percentile of winter minimum in occupied coastal cells) is not a settlement limit: the coldest occupied coastal cell sees 12.3 °C.
- **The effort-corrected distribution model sits around its AUC ≥ 0.75 target (H-5).** First attempt: 0.733 (random forest, target-group background, 2° spatial block CV). Second attempt, planned in advance, with salinity and chlorophyll: 0.762 (95% of splits 0.701–0.810); another 20 splits give 0.751, so whether it passes depends on the splits. A model that knows only sampling effort already reaches 0.718.
- **Warming scenarios and H2.** On the Turkish coast the suitable coastline is 1,832 km today, 2,108 km at +1.0 °C, but the net gain is uncertain: +102 km (95% −424 to +385) is the median of the differences within each bootstrap repeat, not the difference between the two figures above and the result depends heavily on the model (logistic regression gives 2,491 km for today). H2 (few Turkish records because few people look) is not supported in the test planned in advance (p = 0.40; 5 cells, little power).
- **The cleaning steps also run on another species.** A small test with the silver-cheeked toadfish (*Lagocephalus sceleratus*) ran without errors (500 → 361 records; 30 records checked one by one). This is not an analysis of that species ([`docs/ikinci-tur-testi.md`](docs/ikinci-tur-testi.md), Turkish).
- **Comparison with others.** OBIS's separately built mpaeu model only partly agrees on which coasts are suitable (κ 0.23; it rates more of the northern Aegean suitable), and both use the same OBIS/GBIF records, so this is not validation. No published northward rate in km/year was found to compare with ~45 km/year ([`docs/analiz-mpaeu.md`](docs/analiz-mpaeu.md), [`docs/literatur-karsilastirma.md`](docs/literatur-karsilastirma.md), Turkish).

Details, in Turkish: [`docs/analiz-yayilim.md`](docs/analiz-yayilim.md) (rate), [`docs/analiz-olcutler.md`](docs/analiz-olcutler.md) (temperature measures), [`docs/analiz-model.md`](docs/analiz-model.md) (model, scenarios, H2), [`docs/kalite-raporu.md`](docs/kalite-raporu.md) (manual check of 100 records).

## Data cleaning

Every rule is in [`scripts/03_temizle.py`](scripts/03_temizle.py); the records each step removes are written to `data/temizleme_ozeti.csv`, in total and per source.

| Step | Removed | Remaining |
|---|---:|---:|
| Raw records (GBIF 1,408 + OBIS 2,926 + literature 86); ORMEF taken from its current OBIS version only | – | 4,420 |
| Absence records (kept separately) | 108 | 4,312 |
| Missing year | 2 | 4,310 |
| Coordinate uncertainty > 10 km | 66 | 4,244 |
| On land, > ~10 km from the sea (all from one DNA barcoding project's lab locations) | 70 | 4,174 |
| Duplicates (same year, ~500 m, compatible dates; same-day records by different observers are kept) | 2,056 | 2,118 |
| Literature record already in GBIF/OBIS | 41 | **2,077** |
| Flagged, not removed: dated before the region's first published record (12), manual review (4), literature with a database twin (13) | 0 | 2,077 |

Steps that removed nothing (missing coordinates, outside the area, latitude = longitude, *P. volitans* reports) are in the summary file. 2,065 records enter the analysis: 11 of the 12 pre-first-record flags and 1 record that maps to no grid cell stay out.

## Method in brief

- **Grid:** 0.25° sea cells × year, 30–41°N, 22–37°E. Temperature comparisons and the model use coastal cells only (351 cells; `docs/analiz-kiyi-tanimi.md`).
- **Front and rate (H-3):** leading and established edge as above; linear trend over a fixed year window (first year with 10 cells → last complete year, 2025). 95% percentile bootstrap (1,000 replicates, seed 0) over cells and over datasets; segmented regression with a permutation test for a break year (`scripts/yayilim.py`).
- **Temperature measures (H-4):** winter minimum (lower of February and March), annual mean, August mean, months above 14/15/16 °C; one logistic regression per measure on coastal cell × year, compared by AIC; block bootstrap for the threshold (`scripts/olcutler.py`). Planned in advance.
- **Model (H-5):** target-group background (19 coastal fish recorded in the same datasets), MaxEnt equivalent, random forest and logistic regression; 2° spatial block cross-validation over 200 random fold assignments (`scripts/model.py`).
- **SST:** NOAA Coral Reef Watch CoralTemp v3.1, monthly, 5 km.

## Repository layout

| Path | Contents |
|---|---|
| `scripts/01_indir.py`, `02_sicaklik.py` | Download records and monthly SST |
| `scripts/03_temizle.py` | Cleaning pipeline and step summary |
| `scripts/05_degiskenler.py` | Temperature measures, depth and coast flag per cell and year |
| `scripts/arka_plan.py`, `yayilim_bandi.py`, `04_analiz.py` | Target-group background; Figure 2 band; front, niche and figures |
| `scripts/yayilim.py`, `olcutler.py` | Rate intervals and break year; temperature-measure comparison |
| `scripts/model.py`, `ek_degiskenler.py`, `yokluk.py`, `senaryo.py`, `h2_testi.py` | Distribution model, extra variables, absence visits, warming scenarios, H2 test |
| `scripts/harita.py` | Builds the interactive map `harita/index.html` |
| `scripts/ikinci_tur.py` | Runs the cleaning steps on another species: `--tur "Lagocephalus sceleratus"` |
| `scripts/06_elle_kontrol.py`, `ormef_surum.py` | One-off checks (manual check sample; ORMEF versions), not part of the pipeline |
| `data/` | Raw (frozen) and cleaned data, results (`sonuclar.json`); dictionary in `docs/veri-sozlugu.md` |
| `harita/`, `sekiller/` | Interactive map; figures (English versions in `sekiller/en/`) |
| `docs/` | Analysis notes, data sources, data dictionary (Turkish). Tags such as `#12` or `H5` are internal task and week numbers from the working period |
| `simulasyon/`, `site/` | "Could it live here?" map; the project website |
| `tests/` | Unit tests |

## Reproduce

Python 3.11 or newer (tested with 3.12). In a fresh virtual environment:

```
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

To reproduce the numbers above from the frozen files in `data/raw/` (downloaded 31 October and 28 December 2026), run in this order (30–40 minutes in total):

```
python scripts/03_temizle.py
python scripts/05_degiskenler.py
python scripts/arka_plan.py
python scripts/yayilim_bandi.py      # ~2 min
python scripts/04_analiz.py
python scripts/yayilim.py            # ~4 min
python scripts/olcutler.py           # ~1.5 min
python scripts/model.py              # ~13 min
python scripts/model.py --duyarlilik
python scripts/ek_degiskenler.py
python scripts/model.py --ikinci
python scripts/yokluk.py
python scripts/senaryo.py            # ~4 min
python scripts/h2_testi.py           # ~3 min
python scripts/harita.py             # interactive map
python scripts/ikinci_tur.py --tur "Lagocephalus sceleratus"
pytest tests/
```

Figure 6 is drawn by `04` from the file `olcutler` writes: if `olcutler` changed its numbers, run `04` once more. `01_indir.py` and `02_sicaklik.py` download fresh data (results will drift as databases grow); they are only needed to refresh `data/raw/`. The whole pipeline was re-run from scratch in week 8 and reproduced the same files (#43); with other package versions or on another machine, model scores can differ in the third decimal.

## Limitations

- The dates of the tests "planned in advance" are recorded in the private working repository; this one was opened without its history, so they cannot be verified from outside. Commit hashes in the notes also refer to that repository.
- Records show where people looked as much as where the fish is; 57% of clean records come from one compilation (ORMEF). No record does not mean no fish.
- The species is still spreading, so the model can learn "not reached yet" as "unsuitable"; scenarios are lower bounds, not climate projections.
- The leading edge is an extreme-value measure, so its percentile bootstrap interval may be too narrow.
- 0.25° SST misses small bays; first-record regions are coarse rectangles; 2026 is an incomplete year.

## Data sources and license

- Records: GBIF.org (31 October 2026) GBIF Occurrence Download https://doi.org/10.15468/dl.8yec2h; OBIS (API, 31 October 2026, frozen); ORMEF: Azzurro E, D'Amen M, Biancone N (2026) ORMEF_v1, CC BY-NC 4.0; absence visits ClimateFish ([10.15468/wphfqt](https://doi.org/10.15468/wphfqt)); Turkish-language literature (`docs/literatur-listesi.md`).
- SST: NOAA Coral Reef Watch CoralTemp v3.1. Depth: ETOPO 2022 ([10.25921/fd45-gt74](https://doi.org/10.25921/fd45-gt74)). Salinity: World Ocean Atlas 2023 ([10.25923/70qt-9574](https://doi.org/10.25923/70qt-9574)). Chlorophyll: ESA Ocean Colour CCI v6.0.
- **Code:** MIT ([`LICENSE`](LICENSE)). **Data and map:** CC BY-NC 4.0 ([`LICENSE-DATA.md`](LICENSE-DATA.md)); source dataset licences also apply. Details: [`docs/veri-kaynaklari.md`](docs/veri-kaynaklari.md).

## Selected references

- Bariche, M., Torres, M. & Azzurro, E. (2013). The presence of the invasive lionfish *Pterois miles* in the Mediterranean Sea. *Mediterranean Marine Science*, 14(2), 292–294. https://doi.org/10.12681/mms.428
- Golani, D. & Sonin, O. (1992). New records of the Red Sea fishes, *Pterois miles* (Scorpaenidae) and *Pteragogus pelycus* (Labridae) from the eastern Mediterranean Sea. *Japanese Journal of Ichthyology*, 39(2), 167–169. https://doi.org/10.1007/BF02906001
- Oruç, A. Ç., Şensurat-Genç, T., Özgül, A. & Lök, A. (2022). The northernmost dispersal record of the lionfish, *Pterois miles* (Bennett, 1828) for the Aegean Sea. *Ege Journal of Fisheries and Aquatic Sciences*, 39(1), 84–87. https://doi.org/10.12714/egejfas.39.1.12

The full list is in [`docs/literatur-listesi.md`](docs/literatur-listesi.md).
