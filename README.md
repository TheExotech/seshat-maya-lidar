# Automated Multi-Scale RVT LiDAR Detection of Closed-Canopy Maya Civic-Ceremonial Complexes in Public Forestry Transects

**Author:** Andrei Tsygankov ([ORCID: 0009-0009-5580-494X](https://orcid.org/0009-0009-5580-494X))  
**Date of Record / Priority Stamp:** `2026-12-07`  
**Code License:** MIT (`scripts/`)  
**Text, Figures & Summary Data License:** CC BY 4.0 (`paper/`, `docs/`, `plates/`, `data/`)  
**Heritage Protection Notice:** Exact WGS84 coordinates, flightline identifiers, and georeferenced rasters for all candidate sites are **intentionally redacted** in accordance with Mexican federal heritage law (*Ley Federal sobre Monumentos y Zonas Arqueologicos, Artisticos e Historicos*) and standard archaeological remote-sensing ethics. Unredacted coordinates are prepared exclusively for confidential verification with Mexico's *Instituto Nacional de Antropologia e Historia* (INAH) and credentialed Maya archaeologists.

---

## Overview

Public airborne LiDAR transects originally flown for tropical forest biomass and carbon accounting have emerged as a major source for landscape-scale archaeology across the Maya Lowlands and Amazonia (Peripato et al. 2023; Auld-Thomas et al. 2024; Britton et al. 2026). This repository presents a lightweight, streaming Python Relief Visualization Toolbox (`RVT`) and orthogonal-geometry detection pipeline applied across **180 public 1 m bare-earth forestry transects** from the NASA G-LiHT AMIGA-Carb 2013 campaign (sourced from the public 234-transect OpenTopography `MX13E_Britton` eastern release; `MX13W_Britton` is currently embargoed on the portal). All surviving candidate complexes derive exclusively from `MX13E_Britton`.

Following end-to-end calibration on two published positive-control monuments (Aguada Fenix in Tabasco, Mexico, and an Acre geometric earthwork in Brazil) and a five-gate falsification workflow (intact canopy verification, OpenStreetMap infrastructure veto, 40 m swath-edge erosion, raw `.laz` ground-return density checks, and cross-checks against the 6,081-site Witschey and Brown MayaGIS Atlas plus 2023-2026 published LiDAR discoveries), the scan isolated **two substantial, closed-canopy Maya civic-ceremonial complexes** absent from open academic site atlases and public remote-sensing catalogs:

1. **Candidate Complex A (Interior Quintana Roo, Municipality of Jose Maria Morelos)**
   - **Canopy & Access:** 100% closed tropical forest canopy (`0` OpenStreetMap nodes or ways within `500 m`; remote interior jungle >7 km from the nearest rural settlement).
   - **Architecture (0.33 m bare-earth DTM, `3.32` ground pts/m^2):** **`18` distinct architectural structures** (`>= 1.2 m` local relief) on a nearly flat karst plain (`10.3 m` total tile relief), totaling `3,589.4 m^2` built footprint and **`10,568.3 m^3`** engineered volume. The tripartite plan comprises a western stepped basal platform (`947.6 m^2`, `6.52 m` relief), an enclosed central plaza flanked by **twin conical temple pyramids (`6.51 m` and `6.48 m` relief)**, and an eastern quadrangle (`5.40 m` and `4.92 m`).
   - **Isolation in Open Atlases:** `21.26 km` from the nearest MayaGIS record and `85.75 km` from Valeriana (Auld-Thomas et al. 2024).

2. **Candidate Complex B (Southern Hopelchen, Campeche)**
   - **Canopy & Access:** 100% closed tropical forest canopy (`0` OpenStreetMap nodes or ways within `500 m`; situated in the southern Hopelchen forest belt outside the core Calakmul Biosphere Reserve).
   - **Architecture (0.33 m bare-earth DTM, `1.83` ground pts/m^2):** **`28` distinct architectural structures** forming a fortified hilltop acropolis (`12,756.2 m^2` / `1.28 ha` built footprint, **`34,907.8 m^3`** engineered volume). Features an enclosed ~70 x 70 m walled courtyard flanked by **temple pyramids reaching `9.74 m` and `8.65 m`** above the upper plaza floor, plus nested eastern range quadrangles.
   - **Isolation in Open Atlases:** `12.47 km` from the nearest MayaGIS record and `29.43 km` from Valeriana.

- **Note on Resolution & Reproducibility:** During 1 m screening (`scripts/rvt_detector.py`), `detect_maya_complexes` requires `ortho_coherence >= 1.48`, which both candidates exceed (`1.89` for Site A, `score = 768.57`; `2.05` for Site B, `score = 1669.75`). In the 0.33 m post-audit (`data/morphometrics_summary_redacted.json`), `ortho_coherence` computed on 40 m-masked 0.33 m crops drops to `1.27` (Site A) and `1.47` (Site B) because sub-meter `np.gradient` responds to fine-scale canopy-floor micro-relief.
- **INAH & Prior-Art Status:** These complexes are **not yet field-verified or confirmed by INAH**. While absent from open atlases (MayaGIS, Valeriana 2024, Ocomtun 2023, Minanbe 2026), Britton et al. (2026) report `57,181` automated CNN structure detections across G-LiHT whose coordinates remain unpublished; individual mounds within Site A or Site B may appear in unpublished `Q2000` runs or INAH's confidential *Registro Publico*.

---

## Redacted Visual Evidence

### Candidate Complex A (Interior Quintana Roo, Mexico)
![Redacted 0.33 m LiDAR relief of Candidate Complex A](plates/site_A_quintana_roo_redacted.png)

### Candidate Complex B (Southern Hopelchen, Campeche, Mexico)
![Redacted 0.33 m LiDAR relief of Candidate Complex B](plates/site_B_campeche_redacted.png)

### Pipeline Calibration: Published Positive Controls

Before blind screening, [`scripts/rvt_detector.py`](scripts/rvt_detector.py) was validated against two published benchmark monuments:
- **Aguada Fenix (Tabasco, Mexico; Inomata et al. 2020):** Detected at center (`26` structural elements, `7.24 m` max relief, `78,900.9 m^3` volume, `179` orthogonal line pairs). See [`plates/control_aguada_fenix.png`](plates/control_aguada_fenix.png).
- **Acre Geometric Earthwork (Acre, Brazil; Peripato et al. 2023):** Extracted from raw EBA `.laz` point clouds via last-return minimum + 15 m morphological opening (`260 m` span, `5.28 m` ditch-berm amplitude). See [`plates/control_acre_geoglyph.png`](plates/control_acre_geoglyph.png).

---

## Cryptographic Priority Commitment (SHA-256)

To establish a verifiable date of record (`2026-12-07`) without disclosing sensitive archaeological coordinates publicly, the unredacted coordinate dossier (exact 5-decimal WGS84 coordinates, transect identifiers, and author ORCID) has been sealed with SHA-256:

```text
SHA-256: a843dadfde61163e1294fbbd45ecde652d22d027543eb1e4f9591126ed95028a
```

Upon verification with INAH Quintana Roo, INAH Campeche, or credentialed project directors, the exact plaintext string can be disclosed privately to verify authorship and timestamp integrity. See [`docs/ethics_and_inah_protocol.md`](docs/ethics_and_inah_protocol.md) for the full responsible-disclosure policy.

---

## Repository Contents

```text
seshat-maya-lidar/
├── README.md
├── CITATION.cff
├── .zenodo.json
├── LICENSE
├── requirements.txt
├── paper/
│   └── preprint.md                           # Full redacted technical report and methodology
├── docs/
│   └── ethics_and_inah_protocol.md           # Heritage protection and INAH disclosure protocol
├── plates/
│   ├── site_A_quintana_roo_redacted.png      # 0.33 m redacted relief plate (Site A)
│   ├── site_B_campeche_redacted.png          # 0.33 m redacted relief plate (Site B)
│   ├── control_aguada_fenix.png              # Published positive control (Tabasco)
│   └── control_acre_geoglyph.png             # Published positive control (Acre, Brazil)
├── data/
│   └── morphometrics_summary_redacted.json   # Coordinate-free morphometric metrics
└── scripts/
    ├── rvt_detector.py                       # Reusable RVT (LRM, Hillshade, SVF) & complex detector
    └── scan_mx13_stream.py                   # Streaming 1 m GeoTIFF batch scanner for OpenTopography S3
```

---

## Citation

```bibtex
@misc{tsygankov2026mayalidar,
  author       = {Tsygankov, Andrei},
  title        = {Automated Multi-Scale RVT LiDAR Detection of Closed-Canopy Maya Civic-Ceremonial Complexes in Public Forestry Transects},
  year         = {2026},
  month        = dec,
  publisher    = {GitHub / Zenodo},
  url          = {https://github.com/TheExotech/seshat-maya-lidar}
}
```
