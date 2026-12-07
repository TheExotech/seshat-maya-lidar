"""
scan_mx13_batch.py - Fast concurrent-prefetch stream-scanner for 1m bare-earth GeoTIFFs
from OpenTopography S3 (MX13W_Britton & MX13E_Britton: 456 NASA G-LiHT transects).
"""
import os
import sys
import json
import time
import subprocess
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
import numpy as np
import rasterio
from pyproj import Transformer

sys.path.insert(0, os.path.dirname(__file__))
from rvt_detector import compute_lrm, detect_maya_complexes

SCRATCH_DIR = "./scratch/mx13"
DATA_DIR = "./data/mx13_hits"
os.makedirs(SCRATCH_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

XML_PATH = "./data/ot_mx13_raster.xml"
S3_BASE = "https://opentopography.s3.sdsc.edu/raster/"


def list_1m_dems(priority_prefixes=None):
    tree = ET.parse(XML_PATH)
    ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
    keys = []
    for el in tree.getroot().findall("s3:Contents", ns):
        k = el.find("s3:Key", ns).text
        s = int(el.find("s3:Size", ns).text)
        if "DTM_1m" in k and "DEM_1m" in k and k.endswith(".tif"):
            keys.append((k, s))
    if priority_prefixes:
        def prio(item):
            k = item[0]
            for i, p in enumerate(priority_prefixes):
                if p in k:
                    return (i, k)
            return (len(priority_prefixes), k)
        keys.sort(key=prio)
    return keys


def download_file(key: str):
    local_tif = os.path.join(SCRATCH_DIR, os.path.basename(key))
    url = S3_BASE + key
    subprocess.run(
        ["curl.exe", "-4", "-sL", "-m", "90", "--ssl-no-revoke", "-o", local_tif, url],
        check=True,
    )
    return key, local_tif


def scan_tif(tif_path: str, key: str):
    """
    Chunked 1000x1000m scanning with 150m overlap: skips empty bounding-box regions
    around diagonal flightlines for ~10x speedup without losing edge complexes.
    """
    with rasterio.open(tif_path) as src:
        res_m = abs(src.transform.a)
        h_full, w_full = src.height, src.width
        t_wgs = Transformer.from_crs(src.crs, "EPSG:4326", always_xy=True)
        nodata = src.nodata

        step = int(round(1000 / res_m))
        pad = int(round(150 / res_m))
        results = []
        seen_coords = []

        for r_base in range(0, h_full, step):
            for c_base in range(0, w_full, step):
                r0 = max(0, r_base - pad)
                r1 = min(h_full, r_base + step + pad)
                c0 = max(0, c_base - pad)
                c1 = min(w_full, c_base + step + pad)
                win = rasterio.windows.Window(c0, r0, c1 - c0, r1 - r0)
                dtm = src.read(1, window=win).astype(np.float64)
                if nodata is not None:
                    dtm[dtm == nodata] = np.nan
                dtm[dtm < -100] = np.nan
                if float(np.mean(np.isfinite(dtm))) < 0.08:
                    continue

                lrm = compute_lrm(dtm, sigma_m=25.0, res_m=res_m)
                maya_hits = detect_maya_complexes(dtm, lrm, res_m=res_m, min_relief_m=2.0)

                for h in maya_hits:
                    if h["score"] < 140.0 or np.isnan(h["score"]):
                        continue
                    gy = r0 + h["cy"]
                    gx = c0 + h["cx"]
                    # Deduplicate across overlapping chunks
                    if any(abs(gy - sy) < 120 / res_m and abs(gx - sx) < 120 / res_m for sy, sx in seen_coords):
                        continue
                    seen_coords.append((gy, gx))

                    wx, wy = src.xy(int(round(gy)), int(round(gx)))
                    lon, lat = t_wgs.transform(wx, wy)
                    h_rec = {k: v for k, v in h.items() if k != "mounds"}
                    h_rec["cy"] = float(gy)
                    h_rec["cx"] = float(gx)
                    h_rec.update({
                        "key": key,
                        "crs": str(src.crs),
                        "utm_x": float(wx),
                        "utm_y": float(wy),
                        "lon": float(lon),
                        "lat": float(lat),
                        "res_m": float(res_m),
                    })
                    results.append(h_rec)

                    if h["score"] >= 180.0 and h["n_ortho_pairs"] >= 3:
                        cr0 = max(0, int(gy - 300 / res_m))
                        cr1 = min(h_full, int(gy + 300 / res_m))
                        cc0 = max(0, int(gx - 300 / res_m))
                        cc1 = min(w_full, int(gx + 300 / res_m))
                        cwin = rasterio.windows.Window(cc0, cr0, cc1 - cc0, cr1 - cr0)
                        crop = src.read(1, window=cwin).astype(np.float32)
                        if nodata is not None:
                            crop[crop == nodata] = np.nan
                        crop[crop < -100] = np.nan
                        win_transform = src.window_transform(cwin)
                        tag = os.path.basename(key).replace(".tif", "") + f"_y{int(gy)}_x{int(gx)}"
                        out_tif = os.path.join(DATA_DIR, f"{tag}.tif")
                        with rasterio.open(
                            out_tif, "w", driver="GTiff", height=crop.shape[0], width=crop.shape[1],
                            count=1, dtype="float32", crs=src.crs, transform=win_transform, nodata=np.nan
                        ) as dst:
                            dst.write(crop, 1)
                        h_rec["crop_tif"] = out_tif
        results.sort(key=lambda x: x["score"], reverse=True)
        return results


def main():
    start_idx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    prio = ["Centro_Glas", "Centro_NFI", "Out_Yuc_Glas", "Out_Yuc_NFI", "Norte_Glas", "North2_Glas", "South_Glas", "South_NFI", "Yuc_Campeche"]
    dems = list_1m_dems(prio)
    batch = dems[start_idx : start_idx + count]
    print(f"Scanning MX13 batch [{start_idx}:{start_idx+len(batch)}] of {len(dems)} total 1m DEMs...", flush=True)

    log_path = os.path.join(DATA_DIR, f"hits_{start_idx}_{start_idx+len(batch)}.json")
    all_hits = []
    t_start = time.time()

    with ThreadPoolExecutor(max_workers=4) as pool:
        # Bounded prefetch of at most 8 tiles ahead so disk stays < 100 MB
        pending = {}
        next_submit = 0
        for idx in range(len(batch)):
            while next_submit < len(batch) and len(pending) < 8:
                k = batch[next_submit][0]
                pending[next_submit] = pool.submit(download_file, k)
                next_submit += 1
            key = batch[idx][0]
            fut = pending.pop(idx)
            local_tif = None
            try:
                _, local_tif = fut.result()
                hits = scan_tif(local_tif, key)
                if hits:
                    all_hits.extend(hits)
                    top = hits[0]
                    print(
                        f"[{start_idx+idx:03d}] HIT {os.path.basename(key)} | "
                        f"score={top['score']} pairs={top['n_ortho_pairs']} m={top['n_mounds']} "
                        f"h={top['max_relief_m']}m ({top['lat']:.5f}, {top['lon']:.5f})",
                        flush=True,
                    )
                elif (idx + 1) % 10 == 0:
                    print(f"[{start_idx+idx:03d}] {idx+1}/{len(batch)} in {time.time()-t_start:.1f}s (hits: {len(all_hits)})", flush=True)
            except Exception as e:
                print(f"[{start_idx+idx:03d}] ERR {os.path.basename(key)}: {e}", flush=True)
            finally:
                if local_tif and os.path.exists(local_tif):
                    os.remove(local_tif)

    all_hits.sort(key=lambda x: x["score"], reverse=True)
    with open(log_path, "w") as f:
        json.dump(all_hits, f, indent=2)
    print(f"Batch complete in {time.time()-t_start:.1f}s. Total hits: {len(all_hits)}. Saved {log_path}", flush=True)


if __name__ == "__main__":
    main()
