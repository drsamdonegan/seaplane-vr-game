"""Export a performance-conscious sample of T3 tree placement point clouds."""

import csv
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "exports" / "foliage" / "t3_reference_trees.csv"

SOURCES = (
    ("GN_Veg_broadleaf_a", 6),
    ("GN_Veg_broadleaf_b", 6),
    ("GN_Veg_small_tree", 6),
    ("GN_Veg_broadleaf_rim", 2),
    ("NOEXPORT_T3_ChannelRimCanopy", 2),
)


def attribute_value(mesh, name, index, default):
    attribute = mesh.attributes.get(name)
    if attribute is None or index >= len(attribute.data):
        return default
    item = attribute.data[index]
    for field in ("value", "vector"):
        if hasattr(item, field):
            return getattr(item, field)
    return default


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    serial = 0
    for object_name, stride in SOURCES:
        obj = bpy.data.objects.get(object_name)
        if obj is None or obj.type != "MESH":
            raise RuntimeError(f"Missing T3 placement source: {object_name}")
        mesh = obj.data
        for index, vertex in enumerate(mesh.vertices):
            if index % stride:
                continue
            position = obj.matrix_world @ vertex.co
            scale = float(attribute_value(mesh, "v_scale", index, 1.0))
            yaw = float(attribute_value(mesh, "v_yaw", index, 0.0))
            variant = int(attribute_value(mesh, "v_variant", index, serial % 3))
            rows.append(
                {
                    "name": f"T3Tree_{serial:04d}",
                    "species": object_name,
                    "x": round(position.x * 100.0, 3),
                    "y": round(position.y * 100.0, 3),
                    "z": round(position.z * 100.0, 3),
                    "yaw": round(yaw, 3),
                    "scale": round(max(0.58, min(1.18, scale * 0.82)), 4),
                    "variant": variant % 3,
                }
            )
            serial += 1
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"UNREAL_T3_FOLIAGE_DONE {len(rows)} {OUTPUT}")


if __name__ == "__main__":
    main()
