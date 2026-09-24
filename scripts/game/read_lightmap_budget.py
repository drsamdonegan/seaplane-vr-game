"""Read native lighting/streaming allocation settings and emit supported texture diagnostics."""
from pathlib import Path
import importlib.util,json,gzip,os
import unreal as U
ROOT=Path(__file__).resolve().parents[2]

def main(run_id,baseline='gates/mcp/cliff-lods-fresh-close-1'):
    spec=importlib.util.spec_from_file_location('_lightmap_budget_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
    A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh evidence required');out.mkdir(parents=True)
    base=(ROOT/baseline).resolve();S.require(base.is_relative_to(ROOT/'gates/mcp'),'Local saved native baseline');pins=S.read(base/'result.json')['packages'];expected=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    before=O.observe(U,N);S.compare_world(before,expected,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Clean baseline required')
    errors=[]
    def props(obj,names):
        result={}
        for n in names:
            try:
                value=obj.get_editor_property(n);result[n]=value if isinstance(value,(str,int,float,bool)) else str(value)
            except Exception as e:errors.append(dict(object=obj.get_class().get_name() if isinstance(obj,U.Object) else type(obj).__name__,property=n,error=str(e)))
        return result
    world=N.world(U);settings=world.get_world_settings()
    r=dict(result='LIGHTMAP_BUDGET_READ_PASS',pid=os.getpid(),scope='Editor diagnostics, not packaged PSVR2 VRAM acceptance')
    r['world_settings']=props(settings,['packed_light_and_shadow_map_texture_size','force_no_precomputed_lighting'])
    r['lightmass_settings']=props(settings.get_editor_property('lightmass_settings'),['compress_lightmaps','volumetric_lightmap_maximum_brick_memory_mb','volumetric_lightmap_detail_cell_size','volume_light_sample_placement_scale','static_lighting_level_scale','num_indirect_lighting_bounces','num_sky_lighting_bounces'])
    r['cvars']={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ['r.AllowStaticLighting','r.TextureStreaming','r.Streaming.PoolSize','r.Streaming.LimitPoolSizeToVRAM','r.Streaming.MipBias','r.Streaming.MaxTempMemoryAllowed','r.Streaming.UseFixedPoolSize','r.Streaming.HLODStrategy','r.Streaming.LightmapStreamingFactor','r.Streaming.ShadowmapStreamingFactor','r.VirtualTextures','r.VirtualTexturedLightmaps','r.VT.PoolSizeScale']}
    r['device_profiles']=[]
    # DeviceProfile is not exported as a Python class in this build. The live UObject
    # instances still expose their reflected settings through get_editor_property.
    for profile in U.ObjectIterator(U.Object):
        # Some reflected classes shadow get_class/get_name with unrelated static helpers.
        cls=U.Object.get_class(profile)
        if cls is None or U.Object.get_name(cls)!='DeviceProfile' or U.Object.get_name(profile) not in ['Windows','WindowsEditor']:continue
        groups=[]
        for group in profile.get_editor_property('TextureLODGroups'):
            # These config-only struct fields are protected from property getters;
            # StructBase.export_text is the supported read-only serialization API.
            serialized=group.export_text()
            if any(x in serialized.lower() for x in ['group=texturegroup_lightmap','group=texturegroup_shadowmap']):
                groups.append(dict(serialized=serialized))
        r['device_profiles'].append(dict(name=U.Object.get_name(profile),path=U.Object.get_path_name(profile),groups=groups))
    r['lighting_volumes']=[]
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if actor.get_class().get_name() in ['LightmassImportanceVolume','VolumetricLightmapDensityVolume']:
            origin,extent=actor.get_actor_bounds(False)
            r['lighting_volumes'].append(dict(label=actor.get_actor_label(),class_name=actor.get_class().get_name(),origin_cm=[origin.x,origin.y,origin.z],extent_cm=[extent.x,extent.y,extent.z]))
    U.log('LIGHTMAP_MEMORY_BEGIN '+run_id)
    U.SystemLibrary.execute_console_command(world,'ListTextures -CSV')
    U.log('LIGHTMAP_MEMORY_END '+run_id)
    r['observation_errors']=errors
    S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Read changed baseline')
    r.update(packages=pins,actors=len(before['actors']),dirty=[]);F.world_file(out/'world-after.json.gz',before);F.write(out/'result.json',r)
    return json.dumps({k:v for k,v in r.items() if k!='packages'})
