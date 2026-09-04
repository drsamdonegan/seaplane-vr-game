import unreal, json
OUT = r"C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\axes_result.json"
GEO = "/Game/Generated/UnityIsland/Geometry/island/StaticMeshes"
r={}
for n in ("Arch","Cliffs","Plateau"):
    m=unreal.EditorAssetLibrary.load_asset(GEO+"/"+n)
    if not m: continue
    b=m.get_bounds()
    o=b.origin; e=b.box_extent
    r[n]={"origin_m":[round(o.x/100,1),round(o.y/100,1),round(o.z/100,1)],
          "extent_m":[round(e.x/100,1),round(e.y/100,1),round(e.z/100,1)],
          "min_m":[round((o.x-e.x)/100,1),round((o.y-e.y)/100,1),round((o.z-e.z)/100,1)],
          "max_m":[round((o.x+e.x)/100,1),round((o.y+e.y)/100,1),round((o.z+e.z)/100,1)]}
open(OUT,'w').write(json.dumps(r,indent=2))
