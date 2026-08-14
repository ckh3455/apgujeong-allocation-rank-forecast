#!/usr/bin/env python3
import hashlib
import json
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "future_layout_v1_diff.json"
BASE = "https://raw.githubusercontent.com/ckh3455/APGUJEONG-VIEW/main/releases/future-layout/v1/"
FILES = {
    "2": "apgujeong_2_units.geojson",
    "4": "apgujeong_4_units.geojson",
    "5": "apgujeong_5_units.geojson",
}
EXPECTED_CANONICAL_BLOBS = {
    "2": "4f12faa0adde868fba9a02ee52657be1ffa002e1",
    "4": "fb42cf4c847b5065bcae11a80e688758cae410a1",
    "5": "dc003377253f02882ae85e30856ad06e9f5f56c6",
}
EXPECTED_LEGACY_BLOBS = {
    "2": "6942d8d33b867eadea955408f6d790d959721be7",
    "4": "9e015a0c708e5ba86a123e038c79b1816d72c3d6",
    "5": "236a296b9420e1d2c1c626941130477addc38217",
}


def git_blob_sha(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def load_local(path: Path):
    raw = path.read_bytes()
    return raw, json.loads(raw.decode("utf-8-sig"))


def load_remote(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "apgujeong-asset-audit/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    return raw, json.loads(raw.decode("utf-8-sig"))


def norm(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def feat_sig(feature: dict) -> str:
    return hashlib.sha1(norm(feature).encode()).hexdigest()


def geom_sig(feature: dict) -> str:
    return hashlib.sha1(norm(feature.get("geometry")).encode()).hexdigest()


def summarize(data: dict) -> dict:
    feats = data.get("features", [])
    type_counts = Counter()
    dong_counts = Counter()
    property_keys = set()
    floors_sum = 0.0
    coords = []

    def walk(v):
        if isinstance(v, list):
            if len(v) >= 2 and all(isinstance(x, (int, float)) for x in v[:2]):
                coords.append((float(v[0]), float(v[1])))
            else:
                for x in v:
                    walk(x)

    for f in feats:
        p = f.get("properties") or {}
        property_keys.update(map(str, p.keys()))
        type_counts[str(p.get("unit_type") or "")] += 1
        dong_counts[str(p.get("dong") or "")] += 1
        try:
            floors_sum += float(p.get("floors") or 0)
        except Exception:
            pass
        walk((f.get("geometry") or {}).get("coordinates"))

    bbox = None
    if coords:
        xs = [x for x, _ in coords]
        ys = [y for _, y in coords]
        bbox = [min(xs), min(ys), max(xs), max(ys)]

    return {
        "feature_count": len(feats),
        "floors_sum": floors_sum,
        "property_keys": sorted(property_keys),
        "unit_type_counts": dict(sorted(type_counts.items())),
        "dong_counts": dict(sorted(dong_counts.items())),
        "bbox": bbox,
    }


def compare(zone: str, filename: str) -> dict:
    local_raw, local = load_local(ROOT / filename)
    remote_raw, remote = load_remote(BASE + filename)
    lf = local.get("features", [])
    rf = remote.get("features", [])

    local_feat = Counter(feat_sig(f) for f in lf)
    remote_feat = Counter(feat_sig(f) for f in rf)
    local_geom = Counter(geom_sig(f) for f in lf)
    remote_geom = Counter(geom_sig(f) for f in rf)

    exact_matches = sum((local_feat & remote_feat).values())
    geometry_matches = sum((local_geom & remote_geom).values())
    local_blob = git_blob_sha(local_raw)
    remote_blob = git_blob_sha(remote_raw)

    if local_blob != EXPECTED_LEGACY_BLOBS[zone]:
        raise SystemExit(f"zone {zone}: local blob changed unexpectedly: {local_blob}")
    if remote_blob != EXPECTED_CANONICAL_BLOBS[zone]:
        raise SystemExit(f"zone {zone}: canonical v1 blob mismatch: {remote_blob}")

    local_summary = summarize(local)
    remote_summary = summarize(remote)
    return {
        "zone": zone,
        "file": filename,
        "legacy_blob_sha": local_blob,
        "canonical_blob_sha": remote_blob,
        "identical_blob": local_blob == remote_blob,
        "legacy": local_summary,
        "canonical_v1": remote_summary,
        "exact_feature_matches": exact_matches,
        "geometry_matches": geometry_matches,
        "legacy_only_exact_features": len(lf) - exact_matches,
        "canonical_only_exact_features": len(rf) - exact_matches,
        "legacy_only_geometries": len(lf) - geometry_matches,
        "canonical_only_geometries": len(rf) - geometry_matches,
        "same_feature_count": len(lf) == len(rf),
        "same_unit_type_distribution": local_summary["unit_type_counts"] == remote_summary["unit_type_counts"],
        "same_dong_distribution": local_summary["dong_counts"] == remote_summary["dong_counts"],
        "same_floors_sum": local_summary["floors_sum"] == remote_summary["floors_sum"],
        "same_bbox": local_summary["bbox"] == remote_summary["bbox"],
    }


def main() -> None:
    rows = [compare(zone, fn) for zone, fn in FILES.items()]
    result = {
        "audit": "rank-forecast legacy vs future-layout v1",
        "canonical_release": "ckh3455/APGUJEONG-VIEW/releases/future-layout/v1",
        "zones": rows,
        "safe_for_blind_cutover": all(
            r["identical_blob"] or (
                r["same_feature_count"]
                and r["same_unit_type_distribution"]
                and r["same_dong_distribution"]
                and r["same_floors_sum"]
                and r["geometry_matches"] == r["legacy"]["feature_count"]
            )
            for r in rows
        ),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
