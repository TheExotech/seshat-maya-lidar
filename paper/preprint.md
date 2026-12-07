# Automated Multi-Scale RVT LiDAR Detection of Closed-Canopy Maya Civic-Ceremonial Complexes in Public Forestry Transects (Redacted Preprint)

**Author:** Andrei Tsygankov ([ORCID: 0009-0009-5580-494X](https://orcid.org/0009-0009-5580-494X))  
**Date:** December 7, 2026  
**Location Disclosure Status:** Exact coordinates and transect identifiers redacted pending confidential verification with Mexico's *Instituto Nacional de Antropologia e Historia* (INAH).

---

## Abstract

Airborne LiDAR datasets originally acquired for tropical forest biomass estimation offer an underutilized, quasi-random spatial sample of ancient settlement across the Maya Lowlands. Here we document an automated, streaming Relief Visualization Toolbox (`RVT`) and orthogonal-geometry pipeline applied to 180 public 1 m bare-earth transects from the NASA G-LiHT AMIGA-Carb 2013 campaign (sourced from the public 234-transect OpenTopography `MX13E_Britton` eastern collection; `MX13W_Britton` is currently embargoed on the OpenTopography portal). All surviving candidate complexes derive from `MX13E_Britton`. Calibrated on two independent published monuments (Aguada Fenix in Tabasco and an Acre geometric earthwork in Brazil) and filtered through a five-stage falsification protocol (closed-canopy RGB inspection, OpenStreetMap infrastructure exclusion, 40 m swath-edge erosion, raw `.laz` ground-return verification, and cross-checking against 6,081 cataloged sites in the Witschey and Brown MayaGIS Atlas), the scan identifies two closed-canopy Maya civic-ceremonial complexes not recorded in open academic atlases or published remote-sensing catalogs: **Site A** in interior Quintana Roo (`18` structures, `6.5 m` twin temple pyramids, `10,568 m^3` engineered volume, `21.26 km` from the nearest MayaGIS entry) and **Site B** in southern Hopelchen, Campeche (`28` structures, `9.7 m` hilltop acropolis pyramid, `34,908 m^3` volume, `12.47 km` from the nearest MayaGIS entry). Both sites are presented with redacted coordinates pending confidential verification against INAH's non-public *Registro Publico*.

---

## 1. Introduction

Over the past decade, airborne LiDAR has reshaped demographic and urban models of the Classic Maya Lowlands (`ca. 250-900 CE`), demonstrating that dense civic-ceremonial and residential landscapes extended continuously between major known capitals (Canuto et al. 2018; Inomata et al. 2020; Sprajc et al. 2023). Crucially, Auld-Thomas et al. (2024) demonstrated that non-archaeological forestry LiDAR transects collected for carbon monitoring can reveal major unrecorded centers such as Valeriana in east-central Campeche, while Britton et al. (2026) reprocessed and publicly archived extensive NASA G-LiHT AMIGA-Carb 2013 transects across the Yucatan Peninsula to benchmark broadscale settlement detection.

While Britton et al. (2026) publicly released their ArcGIS deep-learning weights (`Q2000_ExRev09.dlpk`), methodological evaluation, and a summary figure of `57,181` automated structure detections across G-LiHT, no public shapefile or coordinate catalog accompanied the release. This study applies a deterministic, interpretable geomorphometric detector (`scripts/rvt_detector.py`, `scripts/scan_mx13_stream.py`) to systematically screen 180 public `MX13E_Britton` transects and isolate multi-structure civic-ceremonial complexes situated under intact forest canopy outside open archaeological atlases.

---

## 2. Methods and Calibration

### 2.1 Relief Visualization and Complex Detection
For each 1 m bare-earth DTM transect, [`scripts/rvt_detector.py`](../scripts/rvt_detector.py) computes:
1. **NaN-safe Local Relief Model (`LRM`):** Gaussian macro-topographic detrending (`sigma = 20-22 m`) normalized by valid-pixel weights to prevent edge halos.
2. **Six-Azimuth Multi-Directional Hillshade:** Averaged illumination across azimuths `0, 45, 90, 135, 225, 315 deg` at `30 deg` altitude.
3. **Vectorized Sky-View Factor (`SVF`) and Openness:** Eight-direction angular horizon sampling across logarithmically spaced radii.
4. **Swath-Edge Erosion and Karst Veto:** Morphological closing followed by `40 m` interior boundary erosion eliminates TIN interpolation scallops along LiDAR flightline margins. Natural cockpit karst and steep fault scarps are filtered using local relief quantiles and orthogonal line-pair coherence (Canny edge extraction + probabilistic Hough transform).

### 2.2 Positive Controls
Prior to blind scanning, the detector was validated end-to-end on two published monuments:
- **Aguada Fenix (Tabasco, Mexico; `MX19_Inomata`):** `26` structural elements detected, `7.24 m` max relief, `78,900.9 m^3` volume, `179` orthogonal line pairs ([`control_aguada_fenix.png`](../plates/control_aguada_fenix.png)).
- **Acre Geometric Earthwork (Acre, Brazil; Peripato et al. 2023):** `260 m` closed geometric ditch-and-berm enclosure extracted from raw EBA `.laz` point clouds (`5.28 m` total amplitude; [`control_acre_geoglyph.png`](../plates/control_acre_geoglyph.png)).

### 2.3 Five-Gate Falsification Protocol
Every automated candidate from the 180-transect scan (`22` raw hits) underwent five exclusion gates:
1. **Gate 1 (Canopy and Infrastructure):** High-resolution Esri World Imagery RGB inspection plus live OpenStreetMap `/api/0.6/map` queries (`500 m` radius). Highways, quarries, clear-cut ranches, and modern villages were rejected.
2. **Gate 2 (Geomorphology and Point Density):** Raw `.laz` ground-return verification (`ASPRS Class 2 + 8`), 40 m interior masking, and local plane-detrended bare-earth heights anchored to adjacent plaza floors.
3. **Gate 3 (Direct Visual Inspection):** Multi-panel 0.33 m relief, 1 m contour, and 4-axis elevation cross-section review.
4. **Gate 4 (Open Prior-Art Audit):** Spatial cross-check against all `6,081` entries in the Witschey and Brown MayaGIS Atlas plus post-2012 published LiDAR sites (Valeriana, Chakanbakan, Ocomtun, Chactun, Tamchen, Lagunita, Minanbe) and municipal toponym searches.
5. **Gate 5 (Adversarial Review):** Independent re-audit resulting in the rejection of `19` natural, modern, or minor/truncated hits (including a small 0.24 ha quadrangle within 8.1 km of Chakanbakan) and the demotion of one road-encroached center in Bacalar (`Site C`).

---

## 3. Surviving Candidate Complexes

Summary metrics from [`data/morphometrics_summary_redacted.json`](../data/morphometrics_summary_redacted.json):

| Metric (0.33 m DTM, 40 m Masked) | Site A (Interior Quintana Roo) | Site B (Southern Hopelchen, Campeche) | Site C (Secondary, Bacalar) |
| :--- | :---: | :---: | :---: |
| Status | **Primary Candidate** | **Primary Candidate** | Demoted (rural road edge) |
| Canopy / OSM Ways (`500 m`) | 100% closed / `0` ways | 100% closed / `0` ways | Edge clearing / `1` track |
| Raw Ground Density (`500 x 500 m`) | `3.32 pts/m^2` (`830,790` pts) | `1.83 pts/m^2` (`457,961` pts) | `6.47 pts/m^2` (`1,616,627` pts) |
| Structures `>= 1.2 m` Relief | **`18`** | **`28`** | `22` |
| Max Interior Pyramid Relief | **`6.52 m`** (twin pyramids `6.51, 6.48 m`) | **`9.74 m`** (`Top#2`; `8.65 m` `Top#3`) | `6.38 m` |
| Built Footprint (`m^2`) | `3,589.4 m^2` (`0.36 ha`) | `12,756.2 m^2` (`1.28 ha`) | `6,632.8 m^2` (`0.66 ha`) |
| Engineered DTM Volume (`m^3`) | **`10,568.3 m^3`** | **`34,907.8 m^3`** | `19,646.0 m^3` |
| Orthogonal Coherence (`1 m` scan / `0.33 m` masked) | `1.89` / `1.27` (`190` pairs) | `2.05` / `1.47` (`402` pairs) | `--` / `1.22` (`425` pairs) |
| Nearest MayaGIS Site | `21.26 km` | `12.47 km` | `8.70 km` |
| Distance to Valeriana (2024) | `85.75 km` | `29.43 km` | `20.27 km` |

### 3.1 Site A (Interior Quintana Roo)
Positioned on a remarkably flat interior karst plain (`10.3 m` total natural elevation range across `520 x 520 m`), Site A exhibits an unambiguous tripartite Classic Maya civic-ceremonial plan spanning roughly `250 x 150 m` ([`site_A_quintana_roo_redacted.png`](../plates/site_A_quintana_roo_redacted.png)). Its western sector consists of a rectangular stepped basal platform (`947.6 m^2`, `6.52 m` relief, `3,167.8 m^3`), opening onto a central enclosed plaza bounded on the south by two steep conical temple pyramids (`6.51 m` and `6.48 m`) and accompanied by a separate elevated eastern quadrangle (`5.40 m` and `4.92 m`). The surrounding 4 x 4 km satellite frame shows unbroken forest canopy with no mapped roads or settlements within ~7 km.

### 3.2 Site B (Southern Hopelchen, Campeche)
Positioned atop a natural karst hill overlooking lower terrain to the southwest, Site B forms a fortified hilltop acropolis spanning roughly `250 x 250 m` ([`site_B_campeche_redacted.png`](../plates/site_B_campeche_redacted.png)). The core comprises an enclosed ~70 x 70 m rectangular courtyard lined by range buildings, dominated on its northern margin by a `9.74 m` conical temple pyramid (`2,167.3 m^3`), flanked to the southeast by a `8.65 m` triadic temple platform (`6,113.0 m^3`) and eastern quadrangles. Although situated under intact canopy (`0` OSM features within `500 m`), modern agricultural clearings lie within ~1.5 km and a rural community lies ~2.9 km southeast, making local familiarity with the forest mounds plausible even in the absence of published archaeological mapping.

---

## 4. Limitations and Responsible Disclosure

1. **INAH Non-Public Registry & Unpublished CNN Detections:** Mexico's INAH maintains a confidential *Registro Publico de Monumentos y Zonas Arqueologicos e Historicos* to deter looting, and Britton et al. (2026) retain unpublished coordinates for `57,181` automated `Q2000` structure detections across G-LiHT. Absence from open atlases (MayaGIS, published 2013-2026 LiDAR surveys) therefore does not constitute final proof of priority. Both complexes are presented as **unrecorded in open academic catalogs pending formal verification with INAH Quintana Roo, INAH Campeche, and the Britton et al. team**.
2. **Ground-Truthing Requirement:** Chronological assignment (provisional Classic period, `ca. 250-900 CE`, based on architectural layout and regional parallels) and architectural preservation require authorized pedestrian survey and ceramic analysis under INAH permit.
3. **Priority Commitment:** The exact unredacted coordinates and transect IDs are cryptographically committed via SHA-256 (`a843dadfde61163e1294fbbd45ecde652d22d027543eb1e4f9591126ed95028a`) on `2026-12-07` and reserved solely for confidential institutional verification.

---

## References

- Auld-Thomas, L., Canuto, M. A., Morlet, A. V., Estrada-Belli, F., Chatelain, D., Matadamas, D., Pigott, M., and Fernandez Diaz, J. C. (2024). Running out of empty space: environmental lidar and the crowded ancient landscape of Campeche, Mexico. *Antiquity*, 98(401), 1340-1358.
- Britton, B. J., McLellan, A., Brewer, J. L., Carr, C., Dunning, N. P., and Liu, L. (2026). Evaluating broadscale deep learning for Maya settlement detection in G-LiHT lidar. *Journal of Archaeological Method and Theory*. DOI: `10.1007/s10816-025-09741-5`.
- Canuto, M. A., et al. (2018). Ancient lowland Maya complexity as revealed by airborne laser scanning of northern Guatemala. *Science*, 361(6409), eaau0137.
- Inomata, T., et al. (2020). Monumental architecture at Aguada Fenix and the rise of Maya civilization. *Nature*, 582, 530-533.
- Peripato, V., et al. (2023). More than 10,000 pre-Columbian earthworks are still hidden throughout Amazonia. *Science*, 382(6666), 103-109.
- Sprajc, I., et al. (2023). Archaeological reconnaissance in southeastern Campeche, Mexico. *Antiquity* / INAH reports.
- Witschey, W. R. T., and Brown, C. T. (2010). *The Electronic Atlas of Ancient Maya Sites (MayaGIS)*.
