"""Prepare a scoped lightmap bake.

Only the island shell is baked: it is where the reference/render deficit lives (bounce
filling the shadowed bowl walls). The ~14k foliage actors are switched to Movable so
Lightmass ignores them -- they keep dynamic direct light and pick up indirect from the
volumetric lightmap, which is the normal arrangement for VR foliage and keeps the bake
small enough to finish.
"""
import unreal, os, json
SP=os.environ.get("SEAPLANE_ART_DIR",os.path.dirname(os.path.abspath(__file__)))
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.load_level("/Game/SeaplaneVR/Maps/L_Island")
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
log={"movable":0,"static_kept":[],"meshes_uv":[]}

BAKE_MESH_KEYS=("T3_Reference","Island_Ocean","T3_Seabed","PebbleBeach","LagoonJetty","Pier_")
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    nm=c.static_mesh.get_name()
    keep_static=any(k in nm for k in BAKE_MESH_KEYS)
    if keep_static:
        try: c.set_editor_property("mobility",unreal.ComponentMobility.STATIC)
        except Exception: pass
        if nm not in log["static_kept"]: log["static_kept"].append(nm)
    else:
        try:
            c.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
            log["movable"]+=1
        except Exception: pass

# lightmap UVs on just the baked meshes
seen=set()
for a in eas.get_all_level_actors():
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    if not c or not c.static_mesh: continue
    sm=c.static_mesh; nm=sm.get_name()
    if nm in seen or not any(k in nm for k in BAKE_MESH_KEYS): continue
    seen.add(nm)
    try:
        bs=sm.get_editor_property("build_settings") if hasattr(sm,"get_editor_property") else None
    except Exception: bs=None
    try:
        unreal.EditorStaticMeshLibrary.set_generate_lightmap_u_vs(sm, True)
        log["meshes_uv"].append(nm)
    except Exception as e:
        try:
            sms=unreal.StaticMeshEditorSubsystem()
            sms.set_generate_lightmap_uvs(sm, True)
            log["meshes_uv"].append(nm)
        except Exception as e2:
            log.setdefault("uv_errors",[]).append("%s: %s"%(nm,str(e2)[:60]))
    try:
        c.set_editor_property("overridden_light_map_res", 256)
    except Exception: pass

for a in eas.get_all_level_actors():
    lbl=a.get_actor_label()
    if lbl=="L_Sun":
        lc=a.get_component_by_class(unreal.DirectionalLightComponent)
        lc.set_editor_property("mobility",unreal.ComponentMobility.STATIONARY)
        log["sun"]="STATIONARY"
    elif lbl=="L_Sky":
        sc=a.get_component_by_class(unreal.SkyLightComponent)
        sc.set_editor_property("mobility",unreal.ComponentMobility.STATIONARY)
        log["skylight"]="STATIONARY"
log["saved"]=str(les.save_current_level())
open(os.path.join(SP,"out","prep_bake.json"),"w").write(json.dumps(log,indent=1))
unreal.SystemLibrary.quit_editor()
