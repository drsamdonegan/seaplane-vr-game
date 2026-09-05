"""Read FBX Geometry/Model identities and OO links without loading geometry arrays.

This is a bounded binary-directory reader, not a mesh converter. The caller pins
the entire FBX before using these names to associate imported Unreal packages.
"""
from pathlib import Path
import struct


def geometry_names(path):
    data = Path(path).read_bytes()
    if data[:23] != b"Kaydara FBX Binary  \x00\x1a\x00":
        raise ValueError("Expected binary FBX")
    version = struct.unpack_from("<I", data, 23)[0]
    header = "<QQQB" if version >= 7500 else "<IIIB"
    header_size = struct.calcsize(header)

    def node(offset):
        end, count, size, length = struct.unpack_from(header, data, offset)
        if not end:
            return None
        cursor = offset + header_size
        name = data[cursor:cursor + length]
        cursor += length
        prop_end = cursor + size
        if not offset < prop_end <= end <= len(data):
            raise ValueError("Invalid FBX directory bounds")
        values = []
        for _ in range(count):
            kind = chr(data[cursor])
            cursor += 1
            if kind in "YCIFDL":
                fmt = {"Y": "h", "C": "?", "I": "i", "F": "f", "D": "d", "L": "q"}[kind]
                values.append(struct.unpack_from("<" + fmt, data, cursor)[0])
                cursor += struct.calcsize(fmt)
            elif kind in "SR":
                length = struct.unpack_from("<I", data, cursor)[0]
                cursor += 4
                values.append(data[cursor:cursor + length])
                cursor += length
            else:
                raise ValueError("Unexpected property in FBX identity directory: " + kind)
        if cursor != prop_end:
            raise ValueError("FBX identity properties do not match their byte length")
        return name, values, prop_end, end

    def children(start, end):
        while start + header_size <= end:
            item = node(start)
            if item is None:
                break
            yield item
            start = item[3]

    roots = {name: (start, end) for name, props, start, end in children(27, len(data))}
    objects = {props[0]: (name, props) for name, props, _, _ in children(*roots[b"Objects"])}
    links = [props for name, props, _, _ in children(*roots[b"Connections"])
             if name == b"C" and props[0] == b"OO"]
    result, geometry_ids = {}, set()
    for _, source, destination in links:
        if source not in objects or destination not in objects:
            continue
        skind, sprops = objects[source]
        dkind, dprops = objects[destination]
        if skind != b"Geometry" or dkind != b"Model":
            continue
        model = dprops[1].split(b"\0")[0].decode("utf-8")
        geometry = sprops[1].split(b"\0")[0].decode("utf-8")
        if model in result or geometry in result.values() or source in geometry_ids:
            raise ValueError("Ambiguous FBX Geometry/Model binding")
        result[model] = geometry
        geometry_ids.add(source)
    if geometry_ids != {uid for uid, (kind, _) in objects.items() if kind == b"Geometry"}:
        raise ValueError("Unconnected FBX Geometry")
    return dict(sorted(result.items()))
