"""
rvt_detector.py - Archaeological Relief Visualization Toolbox (RVT) &
Multi-Element Monumental Complex Detector for 1m Airborne LiDAR DTMs.

Implements:
- NaN-safe multi-scale Local Relief Model (LRM)
- 6-azimuth Multi-Directional Hillshade
- Vectorized 8-direction Positive/Negative Openness & Sky-View Factor (SVF)
- Maya / Mesoamerican Monumental Complex Detector (clustered pyramids/mounds + plazas + orthogonal edges)
- Amazonian Geometric Earthwork Detector (circular ring-ditches + rectilinear/polygonal ditch-berm enclosures)
"""

import math
import numpy as np
from scipy.ndimage import gaussian_filter, label, binary_closing, binary_opening
from skimage.measure import regionprops
from skimage.transform import probabilistic_hough_line


def nan_gaussian_filter(arr: np.ndarray, sigma: float) -> np.ndarray:
    """Compute Gaussian smoothing ignoring NaNs without edge halos."""
    valid = np.isfinite(arr).astype(np.float64)
    filled = np.where(np.isfinite(arr), arr, 0.0)
    num = gaussian_filter(filled, sigma=sigma, mode="nearest")
    den = gaussian_filter(valid, sigma=sigma, mode="nearest")
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(den > 0.1, num / den, np.nan)
    return out


def compute_lrm(dtm: np.ndarray, sigma_m: float = 20.0, res_m: float = 1.0) -> np.ndarray:
    """Local Relief Model: DTM minus macro-topographic Gaussian trend."""
    smooth = nan_gaussian_filter(dtm, sigma=sigma_m / res_m)
    return dtm - smooth


def compute_multi_hillshade(
    dtm: np.ndarray,
    res_m: float = 1.0,
    azimuths_deg=(0, 45, 90, 135, 225, 315),
    altitude_deg: float = 30.0,
) -> np.ndarray:
    """6-azimuth multi-directional hillshade in [0, 1]."""
    filled = np.where(np.isfinite(dtm), dtm, np.nanmedian(dtm))
    dy, dx = np.gradient(filled, res_m)
    slope = np.arctan(np.hypot(dx, dy))
    aspect = np.arctan2(-dx, dy)
    alt_rad = np.radians(altitude_deg)
    zenith_rad = np.pi / 2.0 - alt_rad

    hs_sum = np.zeros_like(filled, dtype=np.float64)
    for az in azimuths_deg:
        az_rad = np.radians(az)
        hs = np.cos(zenith_rad) * np.cos(slope) + np.sin(zenith_rad) * np.sin(slope) * np.cos(az_rad - aspect)
        hs_sum += np.clip(hs, 0.0, 1.0)
    hs_avg = hs_sum / len(azimuths_deg)
    hs_avg[~np.isfinite(dtm)] = np.nan
    return hs_avg


def compute_openness_and_svf(
    dtm: np.ndarray, res_m: float = 1.0, radius_m: float = 20.0, n_dirs: int = 8
):
    """
    Fast vectorized 8-direction Positive Openness, Negative Openness, and SVF approximation.
    Returns (svf, pos_open, neg_open) in degrees / [0,1].
    """
    h, w = dtm.shape
    valid = np.isfinite(dtm)
    filled = np.where(valid, dtm, np.nanmedian(dtm))
    r_px = max(2, int(round(radius_m / res_m)))

    angles = np.linspace(0, 2 * np.pi, n_dirs, endpoint=False)
    radii = np.unique(np.geomspace(1, r_px, num=12).astype(int))

    zenith_sum = np.zeros((h, w), dtype=np.float64)
    nadir_sum = np.zeros((h, w), dtype=np.float64)
    svf_sum = np.zeros((h, w), dtype=np.float64)

    for theta in angles:
        dx_unit = math.cos(theta)
        dy_unit = math.sin(theta)
        max_elev = np.full((h, w), -np.pi / 2.0, dtype=np.float64)
        min_elev = np.full((h, w), np.pi / 2.0, dtype=np.float64)

        for r in radii:
            sx = int(round(dx_unit * r))
            sy = int(round(dy_unit * r))
            if sx == 0 and sy == 0:
                continue
            dist = math.hypot(sx, sy) * res_m
            shifted = np.roll(filled, shift=(-sy, -sx), axis=(0, 1))
            # Mask wrap-around
            elev_angle = np.arctan2(shifted - filled, dist)
            if sy > 0:
                elev_angle[-sy:, :] = -np.pi / 2.0
            elif sy < 0:
                elev_angle[:-sy, :] = -np.pi / 2.0
            if sx > 0:
                elev_angle[:, -sx:] = -np.pi / 2.0
            elif sx < 0:
                elev_angle[:, :-sx] = -np.pi / 2.0

            max_elev = np.maximum(max_elev, elev_angle)

            # For negative openness (nadir angle), invalid wrap should be +pi/2
            elev_neg = np.arctan2(shifted - filled, dist)
            if sy > 0:
                elev_neg[-sy:, :] = np.pi / 2.0
            elif sy < 0:
                elev_neg[:-sy, :] = np.pi / 2.0
            if sx > 0:
                elev_neg[:, -sx:] = np.pi / 2.0
            elif sx < 0:
                elev_neg[:, :-sx] = np.pi / 2.0
            min_elev = np.minimum(min_elev, elev_neg)

        zenith_angle = (np.pi / 2.0) - np.maximum(max_elev, 0.0)
        svf_sum += np.sin(zenith_angle) ** 2
        zenith_sum += (np.pi / 2.0) - max_elev
        nadir_sum += (np.pi / 2.0) + min_elev

    svf = np.clip(svf_sum / n_dirs, 0.0, 1.0)
    pos_open = np.degrees(zenith_sum / n_dirs)
    neg_open = np.degrees(nadir_sum / n_dirs)
    svf[~valid] = np.nan
    pos_open[~valid] = np.nan
    neg_open[~valid] = np.nan
    return svf, pos_open, neg_open


def orthogonal_coherence(lrm: np.ndarray) -> float:
    """
    Measure orthogonal (90-deg paired) edge alignment strength in a patch.
    Erodes swath boundary by 36 px so LiDAR swath TIN scallops never contaminate gradients.
    """
    from scipy.ndimage import binary_erosion
    valid = np.isfinite(lrm)
    if np.mean(valid) < 0.15:
        return 0.0
    interior = binary_erosion(valid, iterations=36)
    if np.sum(interior) < 200:
        interior = binary_erosion(valid, iterations=12)
    if np.sum(interior) < 200:
        return 0.0
    filled = np.where(valid, lrm, 0.0)
    gy, gx = np.gradient(filled)
    mag = np.hypot(gx, gy)
    mask = interior & (mag > np.percentile(mag[interior], 75))
    if np.sum(mask) < 50:
        return 0.0
    ang = (np.degrees(np.arctan2(gy[mask], gx[mask])) % 180.0)
    hist, _ = np.histogram(ang, bins=36, range=(0, 180), weights=mag[mask])
    ortho = hist[:18] + hist[18:]
    med = np.median(ortho)
    if med <= 1e-6:
        return 0.0
    return float(np.max(ortho) / med)


def architectural_line_metrics(lrm: np.ndarray, res_m: float = 1.0):
    """
    Detect crisp straight architectural edges (platforms, plazas, pyramid bases, causeways)
    using 1-pixel Canny edges inside the 40m eroded swath interior.
    """
    from scipy.ndimage import binary_erosion
    from skimage.feature import canny
    valid = np.isfinite(lrm)
    if np.mean(valid) < 0.15:
        return 0, 0.0, 0
    interior = binary_erosion(valid, iterations=max(10, int(round(40.0 / res_m))))
    if np.sum(interior) < 400:
        return 0, 0.0, 0
    filled = np.where(valid, lrm, 0.0)
    norm = np.clip(filled, -3.0, 6.0)
    edges = canny(norm, sigma=1.4, low_threshold=0.15, high_threshold=0.45, mask=interior)

    lines = probabilistic_hough_line(
        edges,
        threshold=14,
        line_length=max(10, int(round(20.0 / res_m))),
        line_gap=max(2, int(round(4.0 / res_m))),
    )
    if not lines:
        return 0, 0.0, 0

    angles = []
    lengths = []
    mids = []
    for (x0, y0), (x1, y1) in lines:
        dx, dy = (x1 - x0) * res_m, (y1 - y0) * res_m
        L = math.hypot(dx, dy)
        if L < 20.0:
            continue
        ang = math.degrees(math.atan2(dy, dx)) % 180.0
        angles.append(ang)
        lengths.append(L)
        mids.append(((x0 + x1) * 0.5 * res_m, (y0 + y1) * 0.5 * res_m))

    n_lines = len(angles)
    tot_len = float(sum(lengths))
    n_ortho = 0
    for i in range(n_lines):
        for j in range(i + 1, n_lines):
            da = abs(angles[i] - angles[j])
            da = min(da, 180.0 - da)
            if abs(da - 90.0) <= 8.0:
                dist = math.hypot(mids[i][0] - mids[j][0], mids[i][1] - mids[j][1])
                if dist <= 180.0:
                    n_ortho += 1
    return n_lines, round(tot_len, 1), n_ortho


def detect_maya_complexes(
    dtm: np.ndarray, lrm: np.ndarray, res_m: float = 1.0, min_relief_m: float = 2.0
):
    """
    Detect clustered monumental Maya mound/pyramid/plaza complexes.
    Strictly rejects isolated single bumps AND natural cockpit karst hills
    by requiring straight architectural edges + orthogonal line pairs.
    """
    from scipy.ndimage import binary_erosion
    valid = np.isfinite(lrm)
    # Erode 40 m from swath/NaN boundaries to eliminate wide TIN edge scallops in G-LiHT
    interior_valid = binary_erosion(valid, iterations=max(1, int(round(40.0 / res_m))))
    mound_mask = interior_valid & (lrm >= min_relief_m)
    mound_mask = binary_opening(mound_mask, structure=np.ones((3, 3)))
    mound_mask = binary_closing(mound_mask, structure=np.ones((3, 3)))

    lbl, n_lbl = label(mound_mask)
    mounds = []
    for prop in regionprops(lbl, intensity_image=np.where(valid, lrm, 0.0)):
        area_m2 = prop.area * (res_m ** 2)
        if area_m2 < 80.0 or area_m2 > 25000.0:
            continue
        max_h = float(prop.intensity_max)
        mean_h = float(prop.intensity_mean)
        if max_h < 2.2:
            continue
        cy, cx = prop.centroid
        vol_m3 = float(np.nansum(lrm[lbl == prop.label]) * (res_m ** 2))
        mounds.append(
            {
                "cy": float(cy),
                "cx": float(cx),
                "area_m2": float(area_m2),
                "max_h": max_h,
                "mean_h": mean_h,
                "vol_m3": vol_m3,
                "bbox": prop.bbox,
            }
        )

    if len(mounds) < 2:
        return []

    coords = np.array([[m["cy"], m["cx"]] for m in mounds])
    visited = np.zeros(len(mounds), dtype=bool)
    clusters = []
    radius_px = 140.0 / res_m
    h_img, w_img = dtm.shape

    for i in range(len(mounds)):
        if visited[i]:
            continue
        queue = [i]
        visited[i] = True
        comp = []
        while queue:
            cur = queue.pop()
            comp.append(mounds[cur])
            dists = np.hypot(coords[:, 0] - coords[cur, 0], coords[:, 1] - coords[cur, 1])
            for j in np.where((dists <= radius_px) & (~visited))[0]:
                visited[j] = True
                queue.append(j)

        if len(comp) < 3:
            tot_vol = sum(m["vol_m3"] for m in comp)
            max_relief = max(m["max_h"] for m in comp)
            if not (len(comp) == 2 and tot_vol >= 3000.0 and max_relief >= 4.0):
                continue

        cy_mean = float(np.mean([m["cy"] for m in comp]))
        cx_mean = float(np.mean([m["cx"] for m in comp]))
        tot_vol = float(sum(m["vol_m3"] for m in comp))
        max_relief = float(max(m["max_h"] for m in comp))

        r0 = max(0, int(cy_mean - 160 / res_m))
        r1 = min(h_img, int(cy_mean + 160 / res_m))
        c0 = max(0, int(cx_mean - 160 / res_m))
        c1 = min(w_img, int(cx_mean + 160 / res_m))
        patch = lrm[r0:r1, c0:c1]
        dtm_patch = dtm[r0:r1, c0:c1]
        valid_frac = float(np.mean(np.isfinite(patch)))
        if valid_frac < 0.30:
            continue

        # Karst sinkhole / steep natural canyon check
        lrm_p02 = float(np.nanpercentile(patch, 2))
        dtm_range = float(np.nanpercentile(dtm_patch, 95) - np.nanpercentile(dtm_patch, 5))
        n_lines, tot_line_m, n_ortho = architectural_line_metrics(patch, res_m=res_m)
        ortho = orthogonal_coherence(patch)

        # Require genuine straight architectural lines & orthogonal pairs
        if n_lines < 4 or n_ortho < 2:
            continue
        # Hard reject deep natural cockpit karst sinkholes or steep canyon terrain
        if lrm_p02 < -2.8 or dtm_range > 35.0:
            continue
        if ortho < 1.48:
            continue

        score = (
            n_ortho * 8.0
            + min(n_lines, 30) * 4.0
            + len(comp) * 10.0
            + (ortho - 1.0) * 25.0
            + math.log10(max(tot_vol, 10.0)) * 8.0
            + max_relief * 2.0
        )
        clusters.append(
            {
                "type": "maya_complex",
                "cy": cy_mean,
                "cx": cx_mean,
                "n_mounds": len(comp),
                "max_relief_m": round(max_relief, 2),
                "total_volume_m3": round(tot_vol, 1),
                "ortho_coherence": round(ortho, 2),
                "n_lines": n_lines,
                "n_ortho_pairs": n_ortho,
                "lrm_p02_m": round(lrm_p02, 2),
                "dtm_range_m": round(dtm_range, 1),
                "score": round(score, 2),
                "mounds": comp,
            }
        )

    clusters.sort(key=lambda x: x["score"], reverse=True)
    return clusters


def detect_amazon_earthworks(dtm: np.ndarray, lrm: np.ndarray, res_m: float = 1.0):
    """
    Detect Amazonian geometric enclosures (ring-ditches, squares, octagons)
    characterized by deep continuous ditches (LRM <= -0.45 m) with paired berms.
    """
    from scipy.ndimage import binary_erosion
    valid = np.isfinite(lrm)
    interior = binary_erosion(valid, iterations=max(1, int(round(18.0 / res_m))))
    ditch_mask = interior & (lrm <= -0.45)
    ditch_mask = binary_opening(ditch_mask, structure=np.ones((2, 2)))
    ditch_mask = binary_closing(ditch_mask, structure=np.ones((3, 3)))

    lbl, _ = label(ditch_mask)
    h_img, w_img = dtm.shape
    candidates = []

    for prop in regionprops(lbl, intensity_image=np.where(valid, lrm, 0.0)):
        area_m2 = prop.area * (res_m ** 2)
        minr, minc, maxr, maxc = prop.bbox
        bh = (maxr - minr) * res_m
        bw = (maxc - minc) * res_m
        span = max(bh, bw)
        # Geoglyphs / ring ditches typically span 40 m to 400 m, and ditch itself is narrow (perimeter loop)
        if span < 40.0 or span > 450.0:
            continue
        if area_m2 < 250.0 or area_m2 > 40000.0:
            continue
        # Ditch loop has low fill ratio inside bounding box (unlike a solid pond or quarry pit)
        bbox_area = max(1.0, bh * bw)
        fill_ratio = area_m2 / bbox_area
        if fill_ratio > 0.45:
            # Likely a solid depression / pond / sinkhole / quarry, NOT a ring or square ditch!
            continue

        # Check perimeter vs span (an enclosed ring/square ditch has euler_number <= 0 or high perimeter/span)
        perim_m = prop.perimeter * res_m
        if perim_m < 140.0:
            continue

        # Sample berm-to-ditch amplitude in 15m halo around ditch
        r0 = max(0, minr - int(15 / res_m))
        r1 = min(h_img, maxr + int(15 / res_m))
        c0 = max(0, minc - int(15 / res_m))
        c1 = min(w_img, maxc + int(15 / res_m))
        patch = lrm[r0:r1, c0:c1]
        if float(np.mean(np.isfinite(patch))) < 0.75:
            continue

        ditch_depth = abs(float(prop.intensity_min))
        berm_height = float(np.nanpercentile(patch, 95))
        amplitude = ditch_depth + max(0.0, berm_height)
        if amplitude < 0.85:
            continue

        # Check for closed loop (euler_number <= 0 means at least 1 hole = enclosed interior!)
        # or strong linear segments via Hough lines
        sub_mask = (lbl[r0:r1, c0:c1] == prop.label)
        lines = probabilistic_hough_line(sub_mask, threshold=18, line_length=int(25 / res_m), line_gap=int(6 / res_m))
        is_closed = prop.euler_number <= 0

        if not is_closed and len(lines) < 2 and fill_ratio > 0.30:
            continue

        cy, cx = prop.centroid
        ortho = orthogonal_coherence(patch)
        score = (
            (30.0 if is_closed else 0.0)
            + len(lines) * 4.0
            + amplitude * 15.0
            + (1.0 - fill_ratio) * 20.0
            + ortho * 5.0
        )
        candidates.append(
            {
                "type": "amazon_earthwork",
                "cy": float(cy),
                "cx": float(cx),
                "span_m": round(float(span), 1),
                "ditch_area_m2": round(float(area_m2), 1),
                "fill_ratio": round(float(fill_ratio), 3),
                "is_closed_loop": bool(is_closed),
                "n_hough_lines": len(lines),
                "ditch_depth_m": round(ditch_depth, 2),
                "berm_height_m": round(berm_height, 2),
                "amplitude_m": round(amplitude, 2),
                "ortho_coherence": round(ortho, 2),
                "score": round(score, 2),
            }
        )

    candidates.sort(key=lambda x: x["score"], reverse=True)
    return candidates
