"""Toronto park drinking water inventory and the outside edge of its city wards."""

from collections import Counter, defaultdict
from datetime import date, datetime, timezone
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://ckan0.cf.opendata.inter.prod-toronto.ca/"
API = HOST + "api/3/action/"
STATUS = {"0": "Closed", "1": "Marked open", "2": "Service alert"}


def read(url):
    with urlopen(url, timeout=65) as response:
        return json.load(response)


def export(key, title):
    package = read(API + "package_show?id=" + key)["result"]
    files = {r["name"]: r for r in package["resources"]}
    resource = files[title + " - 4326.geojson"]
    if not resource["url"].startswith(HOST):
        raise ValueError("Unexpected Toronto download host")
    rows = read(resource["url"])["features"]
    count = read(
        API + "datastore_search?resource_id=" + files[title]["id"] + "&limit=1"
    )["result"]["total"]
    if len(rows) != count:
        raise ValueError("Incomplete Toronto " + title)
    return rows, date.fromisoformat(resource["last_modified"][:10]).isoformat()


def outline(wards):
    # Cancel shared ward edges. Tiny closed slivers in the source are internal
    # seams. Stop for review if there is a second substantial ring or an open edge.
    edges = Counter()
    for ward in wards:
        geometry = ward["geometry"]
        if geometry["type"] != "MultiPolygon":
            raise ValueError("Unexpected ward geometry")
        for polygon in geometry["coordinates"]:
            for ring in polygon:
                if ring[0] != ring[-1]:
                    raise ValueError("Open ward boundary")
                edges.update(
                    tuple(sorted((tuple(a), tuple(b)))) for a, b in zip(ring, ring[1:])
                )
    adj = defaultdict(set)
    for (a, b), n in edges.items():
        if n == 1:
            adj[a].add(b)
            adj[b].add(a)
        elif n != 2:
            raise ValueError("Overlapping ward edges")
    if not adj or any(len(v) != 2 for v in adj.values()):
        raise ValueError("Unjoined Toronto boundary")
    rings = []
    while adj:
        start = next(iter(adj))
        ring = [start]
        while True:
            points = adj.pop(ring[-1])
            nxt = (
                min(points)
                if len(ring) == 1
                else next(x for x in points if x != ring[-2])
            )
            ring.append(nxt)
            if nxt == start:
                break
        rings.append(ring)
    rings.sort(key=len, reverse=True)
    for ring in rings[1:]:
        # Approximate square metres per square degree at Toronto's latitude.
        twice_area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(ring, ring[1:]))
        if abs(twice_area) * 4.5e9 > 1:
            raise ValueError("Review separate Toronto boundary")
    return [[round(x, 6), round(y, 6)] for x, y in rings[0]]


def clean(value):
    return "" if value in (None, "None") else value.strip()


def asset_id(properties):
    value = str(properties.get("ASSET_ID")).strip()
    if not value.isascii() or not value.isdecimal():
        raise ValueError("Missing or invalid Toronto ASSET_ID")
    return value


def check_assets(facilities):
    """Check this inventory without treating the export row number as an asset."""
    seen = set()
    for item in facilities:
        # Toronto can repeat an asset number at different water stations.
        # Compare the coordinates actually displayed, within this edition only.
        point = tuple(item["xy"]) if item["kind"] == "Fountain" else None
        key = (item["kind"], item["id"], point)
        if key in seen:
            raise ValueError(f"Ambiguous Toronto {item['kind']} ASSET_ID {item['id']}")
        seen.add(key)


def fountain(row):
    p = row["properties"]
    kinds = set(p["TYPE"].split(", "))
    if kinds - {
        "Bottle Filling Station",
        "Drinking Fountain",
        "Dog Fountain",
        "Water Tap",
    }:
        raise ValueError("Review new drinking water asset type")
    if not kinds & {"Bottle Filling Station", "Drinking Fountain"}:
        return None
    geom = row["geometry"]
    if geom["type"] != "MultiPoint" or len(geom["coordinates"]) != 1:
        raise ValueError("Expected one Toronto point")
    x, y = geom["coordinates"][0]
    if not (-80 < x < -79 and 43 < y < 44):
        raise ValueError("Unexpected Toronto coordinates")
    status = STATUS[str(p["Status"])]
    posted = (
        date.fromisoformat(p["PostedDate"][:10]).isoformat()
        if clean(p["PostedDate"])
        else "date unavailable"
    )
    note = " · ".join(
        filter(None, [status, posted, clean(p["Reason"]), clean(p["LOCATION_DETAILS"])])
    )
    return dict(
        kind="Fountain",
        id=asset_id(p),
        name=clean(p["ALTERNATIVE_NAME"]) or p["LOCATION"] + " · " + p["TYPE"],
        location=clean(p["ADDRESS"]),
        season="Seasonal",
        note=note,
        markedOpen=status == "Marked open",
        xy=[round(x, 6), round(y, 6)],
    )


def collect():
    rows, fd = export("parks-drinking-fountains", "Parks Drinking Fountains")
    wards, bd = export("city-wards", "City Wards Data")
    if len(wards) != 25:
        raise ValueError("Review Toronto ward count")
    facilities = [f for row in rows if (f := fountain(row))]
    check_assets(facilities)
    if len(facilities) < 500:
        raise ValueError("Toronto inventory dropped substantially")
    return dict(
        retrieved=datetime.now(timezone.utc).date().isoformat(),
        dates=dict(fountains=fd, boundary=bd),
        count=len(facilities),
        excluded=len(rows) - len(facilities),
        facilities=facilities,
        boundary=outline(wards),
        route=[[-79.37637, 43.6468], [-79.3619, 43.6497]],
    )


def publish(data):
    path = ROOT / "web/toronto.json"
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        + "\n"
    )
    temp.replace(path)


if __name__ == "__main__":
    publish(collect())
