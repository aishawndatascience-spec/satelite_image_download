from __future__ import annotations

import math
from datetime import date
from typing import Any

from pystac_client import Client as StacClient

STAC_API_URL = "https://earth-search.aws.element84.com/v1"
COLLECTION = "sentinel-2-l2a"


def bbox_from_center(
    lat: float, lon: float, radius_km: float
) -> tuple[float, float, float, float]:
    """Convert (lat, lon, radius_km) → bounding box (west, south, east, north)."""
    lat_delta = radius_km / 111.0
    lon_delta = radius_km / (111.0 * math.cos(math.radians(lat)))
    return (lon - lon_delta, lat - lat_delta, lon + lon_delta, lat + lat_delta)


def search_scenes(
    bbox: tuple[float, float, float, float],
    start_date: date,
    end_date: date,
    max_cloud: float = 20.0,
    max_results: int = 5,
) -> list[Any]:
    """Search Sentinel-2 L2A via Earth Search STAC API."""
    client = StacClient.open(STAC_API_URL)
    search = client.search(
        collections=[COLLECTION],
        bbox=bbox,
        datetime=f"{start_date.isoformat()}/{end_date.isoformat()}",
        query={"eo:cloud_cover": {"lt": max_cloud}},
        max_items=max_results,
    )
    return list(search.items())
