# Satellite Imagery Downloader — Explanation

Downloads Sentinel-2 RGB satellite imagery for a given location (lat/lon), radius, and date range. Uses **open-source STAC APIs** — no API key required.

---

## Architecture

```
main.py
  │
  ├─ src/satellite.py    # Geometry helpers + STAC catalogue search
  ├─ src/download.py     # COG band reading + RGB compositing
  └─ src/display.py      # matplotlib viewer
```

### Data source

We use the **[Element 84 Earth Search](https://earth-search.aws.element84.com/)** STAC API (`sentinel-2-l2a` collection). It's a **free, open** catalogue of Sentinel-2 L2A (atmospherically corrected) imagery stored as Cloud-Optimised GeoTIFFs (COGs) on AWS. No registration or API key is needed for read access.

---

## Files

### `main.py` — Entry point

Uses `argparse` for CLI arguments:

| Argument       | Description                        |
|----------------|------------------------------------|
| `lat`          | Centre latitude (decimal degrees)  |
| `lon`          | Centre longitude                   |
| `radius`       | Search radius in kilometres        |
| `start`        | Start date (YYYY-MM-DD)            |
| `end`          | End date                           |
| `--max-cloud`  | Max cloud cover % (default 20)     |
| `--max-results`| Max scenes to fetch (default 5)    |
| `--output`     | Output directory (default ./output)|

**Flow:**
1. `bbox_from_center()` — converts lat/lon + radius into a bounding box
2. `search_scenes()` — queries STAC for matching Sentinel-2 scenes
3. `download_scenes()` — downloads RGB bands and composites them
4. `show_images()` — displays results in a matplotlib window

### `src/satellite.py` — Search + geometry

**`bbox_from_center(lat, lon, radius_km)`**

Converts a centre point + radius into a (west, south, east, north) bounding box using:
- `1° latitude ≈ 111 km` (constant)
- `1° longitude ≈ 111 × cos(lat) km` (meridian convergence)

**`search_scenes(bbox, start_date, end_date, max_cloud, max_results)`**

Queries the STAC API:
- Collection: `sentinel-2-l2a`
- Filters by bounding box, date range, and cloud cover (`eo:cloud_cover < max_cloud`)
- Returns a list of PySTAC `Item` objects

### `src/download.py` — Band download + RGB composite

**Bands used (10 m resolution):**
- `red` — Band B04 (Red)
- `green` — Band B03 (Green)
- `blue` — Band B02 (Blue)

Asset keys from Earth Search use `red`, `green`, `blue` (not `B04`, `B03`, `B02`).

**Process per scene:**
1. Open each band's COG URL with `rasterio` (reads directly from AWS S3)
2. Read as `float32` numpy array
3. Scale: `clip(value / 3000, 0, 1)` then `uint8`
4. Stack into RGB array and **downsample** to max 2000 px on the longest side
5. Save as `output/<scene-id>/rgb.png`

The divisor 3000 maps the reflectance range (0.0–0.3) to the full 8-bit range, which gives good visual contrast for most land surfaces.

Downsampling prevents 10000×10000 px full-tile images from consuming excessive disk space.

### `src/display.py` — Visualisation

- Finds all `rgb.png` files under the output directory
- Arranges them in a horizontal matplotlib figure
- Labels each sub-image with the scene ID
- Calls `plt.show()` to open a window on screen

### `pyproject.toml`

Modern Python project metadata following PEP 621. Declares minimum Python 3.10 and all dependencies.

---

## Why these choices?

| Decision | Rationale |
|----------|-----------|
| Element 84 Earth Search over Copernicus Data Space | No registration, no token needed, fast AWS-hosted COGs |
| STAC API over Sentinel Hub WMS | Open standard, returns full scenes not tiles, easily swapped to other providers |
| COG direct read via rasterio | Streams only needed bytes from S3 — no full download before processing |
| PNG output | Universally viewable, small file size, preserves pixel values exactly |
| PySTAC Client | Official STAC client, maintained, well-documented |

---

## Alternative providers

To switch to a different STAC provider, change `STAC_API_URL` in `src/satellite.py`:

| Provider | STAC API URL | Notes |
|----------|-------------|-------|
| Element 84 Earth Search | `https://earth-search.aws.element84.com/v1` | Free, no key (default) |
| Microsoft Planetary Computer | `https://planetarycomputer.microsoft.com/api/stac/v1` | Free, optional token |
| Copernicus Data Space | `https://catalogue.dataspace.copernicus.eu/stac` | Free, requires login |
