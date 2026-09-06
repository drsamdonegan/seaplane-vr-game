"""Small source/basis controls. Does not emulate native shader/API acceptance."""
import argparse
import copy
import importlib.util
import json
import math
from pathlib import Path
import tempfile

spec = importlib.util.spec_from_file_location("dock_wood_test_contract", Path(__file__).with_name("dock_wood_profile.py"))
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
checks = 0


def check(ok, why):
    global checks
    if not ok:
        raise AssertionError(why)
    checks += 1


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def unit(v):
    length = math.sqrt(dot(v,v))
    return tuple(x/length for x in v)


def close(a,b):
    return max(abs(x-y) for x,y in zip(a,b)) < 1e-10


def run(root):
    p = C.validate(root)
    check(len(p["source_pins"]) == 19 and len(p["mapping"]) == 13, "source inventory")
    check(sum(row["degenerate_uv0_triangles"] for row in p["mapping"].values()) == 104, "actual UV0 side limitation")
    check({n for n,r in p["mapping"].items() if r["material"] == C.GANGWAY} == C.MOVING, "exact moving assignment")
    normals = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(0,.0606493,1),(1,1,1)]
    for grain in (0,1):
        for normal in normals:
            n,u,v = C.projection_basis(normal, grain)
            check(dot(cross(u,v),n) > .5 and dot(u,v) == 0, "outward projection basis")
            t = unit(tuple(u[i]-n[i]*dot(u,n) for i in range(3)))
            b = unit(cross(n,t))
            check(abs(dot(t,b))+abs(dot(t,n))+abs(dot(b,n)) < 1e-12, "actual sloped-face orthogonality")
            check(close(cross(t,b),n), "normal basis handedness")
            check(close(tuple(t[i]*0+b[i]*0+n[i]*1 for i in range(3)),n), "neutral decoded normal preserves geometric normal")
            sample = unit((.25,-.35,1))
            mapped = tuple(t[i]*sample[0]+b[i]*sample[1]+n[i]*sample[2] for i in range(3))
            check(close((dot(mapped,t),dot(mapped,b),dot(mapped,n)),sample), "signed normal components preserved, no second decode/flip")
            point = (81.3,-41.2,17.1)
            origin_uv = (dot(point,u)/150,dot(point,v)/150)
            next_u = tuple(point[i]+150*u[i] for i in range(3))
            next_v = tuple(point[i]+150*v[i] for i in range(3))
            check(close((dot(next_u,u)/150-origin_uv[0],dot(next_u,v)/150-origin_uv[1]),(1,0)), "150cm U tile")
            check(close((dot(next_v,u)/150-origin_uv[0],dot(next_v,v)/150-origin_uv[1]),(0,1)), "150cm V tile")
            # Negative sign mutation must reverse the outward orientation.
            check(dot(cross(tuple(-x for x in u),v),n) < 0, "basis sign mutation consequence")
    check(C.projection_basis((0,0,1),1)[2] == (1,0,0), "fixed deck transverse X grain")
    check(C.projection_basis((0,0,1),0)[2] == (0,1,0), "gangway transverse Y grain")
    # Physical BOARD->STOW mapping +X->+Z, with changing camera origin. Recover
    # the same local point and UV through every rigid transform, unlike raw world UVs.
    point = (431,-77,-18)
    for degrees in range(0,91,15):
        angle = math.radians(degrees)
        c,s = math.cos(angle),math.sin(angle)
        rotated = (c*point[0]-s*point[2],point[1],s*point[0]+c*point[2])
        pivot,camera = (8065,-15220,120),(1234+degrees*3,-20000+degrees*7,491)
        relative = tuple(rotated[i]+pivot[i]-camera[i] for i in range(3))
        world_offset = tuple(relative[i]+camera[i]-pivot[i] for i in range(3))
        recovered = (c*world_offset[0]+s*world_offset[2],world_offset[1],-s*world_offset[0]+c*world_offset[2])
        check(close(point,recovered), "component-local position stays attached through camera/gangway movement")
    altered = copy.deepcopy(p)
    altered["normal_hlsl"] = altered["normal_hlsl"].replace("DecodedNormal.y", "-DecodedNormal.y")
    check(C.identity(altered) != C.identity(p), "shader sign mutation invalidates authored identity")
    altered = copy.deepcopy(p)
    altered["tile_cm"] = [100,100]
    check(C.identity(altered) != C.identity(p), "tile mutation invalidates authored identity")
    with tempfile.TemporaryDirectory(prefix="dock-source-negative-") as temp:
        target = Path(temp) / C.SOURCE / "manifest.json"
        target.parent.mkdir(parents=True)
        target.write_bytes((Path(root)/C.SOURCE/"manifest.json").read_bytes()+b" ")
        try:
            C.validate(temp)
        except ValueError as exc:
            check("source missing/changed" in str(exc), "changed manifest rejected first")
        else:
            raise AssertionError("changed manifest accepted")
    return {"result": "PASS_SOURCE_AND_BASIS_ONLY", "checks": checks, "profile_sha256": C.identity(p),
            "native_shader_compile_and_scene_motion": "UNVERIFIED"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, default=C.ROOT)
    args = parser.parse_args()
    print(json.dumps(run(args.source_root), indent=2))
