"""Versioned far-only canopy assets. Existing production assets are read-only."""
from pathlib import Path
import json,runpy,copy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/HomeCanopyDistance_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def prepare(N,s,index):
    U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);E=U.MaterialEditingLibrary
    path=H/'native-prepared.json';done=read(path) if path.exists() else {};key=str(index);assert key not in done
    g=s['groups'][index];proof=read(H/'exports.json')[index];assert index==proof['index']
    file=Path(proof['file']);assert N.sha(file)==proof['sha256'] and N.sha(Path(proof['atlas']))==proof['atlas_sha256']
    names=dict(mesh='SM_HomeFarCrown_%02d'%index,texture='T_HomeFarCrown_%02d'%index,material='M_HomeFarCrown_%02d'%index,candidate='SM_HomeCanopy_%02d'%index)
    assert all(not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+n) for n in names.values())
    I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file)
    task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name=names['mesh'];task.automated=True;task.save=False;task.replace_existing=False;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    proxy=U.load_asset(DEST+'/'+names['mesh']);assert proxy and proxy.get_num_triangles(0)==proof['triangles']==12
    b=proxy.get_bounding_box();expected=proof['bounds_cm'];expected=[expected[0][0],-expected[1][1],expected[0][2],expected[1][0],-expected[0][1],expected[1][2]]
    assert max(abs(x-y) for x,y in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.02
    tex_task=U.AssetImportTask();tex_task.filename=proof['atlas'];tex_task.destination_path=DEST;tex_task.destination_name=names['texture'];tex_task.automated=True;tex_task.save=False;tex_task.replace_existing=False
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([tex_task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    tex=U.load_asset(DEST+'/'+names['texture']);assert tex
    tex.set_editor_property('srgb',True);tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7)
    tex.set_editor_property('do_scale_mips_for_alpha_coverage',True);tex.set_editor_property('alpha_coverage_thresholds',U.Vector4(0,0,0,.6665))
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset(names['material'],DEST,U.Material,U.MaterialFactoryNew());assert mat
    mat.set_editor_property('blend_mode',U.BlendMode.BLEND_MASKED);mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    mat.set_editor_property('two_sided',True);mat.set_editor_property('tangent_space_normal',False);mat.set_editor_property('dithered_lod_transition',True)
    mat.set_editor_property('opacity_mask_clip_value',.333)
    sample=E.create_material_expression(mat,U.MaterialExpressionTextureSample,-650,0);sample.set_editor_property('texture',tex);sample.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_COLOR)
    E.connect_material_property(sample,'RGB',U.MaterialProperty.MP_BASE_COLOR);E.connect_material_property(sample,'RGB',U.MaterialProperty.MP_SUBSURFACE_COLOR)
    fade=E.create_material_expression(mat,U.MaterialExpressionPerInstanceFadeAmount,-650,250);mul=E.create_material_expression(mat,U.MaterialExpressionMultiply,-350,250)
    E.connect_material_expressions(sample,'A',mul,'A');E.connect_material_expressions(fade,'',mul,'B');E.connect_material_property(mul,'',U.MaterialProperty.MP_OPACITY_MASK)
    for value,prop,y in [(.88,U.MaterialProperty.MP_ROUGHNESS,350),(.12,U.MaterialProperty.MP_SPECULAR,450)]:
        node=E.create_material_expression(mat,U.MaterialExpressionConstant,-350,y);node.set_editor_property('r',value);E.connect_material_property(node,'',prop)
    pos=E.create_material_expression(mat,U.MaterialExpressionPreSkinnedPosition,-650,-250)
    normal=E.create_material_expression(mat,U.MaterialExpressionCustom,-300,-200);normal.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3)
    item=U.CustomInput();item.set_editor_property('input_name','P');normal.set_editor_property('inputs',[item])
    lo=g['bounds_min'];hi=g['bounds_max'];center=[(lo[0]+hi[0])*.5,(lo[1]+hi[1])*.5,lo[2]+(hi[2]-lo[2])*.66];rad=[(hi[j]-lo[j])*([.5,.5,.34][j]) for j in range(3)]
    normal.set_editor_property('code','float3 Q=(P-float3(%s))/float3(%s); Q.z+=1e-6; return normalize(mul(DFToFloat3x3(GetWorldToInstanceDF(Parameters)),normalize(Q)));'%(','.join(str(v) for v in center),','.join(str(v*v) for v in rad)))
    interp=E.create_material_expression(mat,U.MaterialExpressionVertexInterpolator,-80,-200)
    assert E.connect_material_expressions(pos,'',normal,'P');assert E.connect_material_expressions(normal,'',interp,'VS');assert E.connect_material_property(interp,'PS',U.MaterialProperty.MP_NORMAL)
    errors=list(E.recompile_material(mat));assert not errors,errors
    proxy.set_material(0,mat)
    original=U.load_asset(g['mesh']);M=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'))
    signatures=[M['signature'](N,original,i) for i in [0,1]];candidate=U.EditorAssetLibrary.duplicate_asset(g['mesh'],DEST+'/'+names['candidate']);assert candidate
    assert sub.set_lod_from_static_mesh(candidate,2,proxy,0,True)==2
    assert sub.set_lod_screen_sizes(candidate,[1,.3,.008,0])
    # Keep the original close geometry/material bounds. Far cards fit inside them.
    op=N.xyz(original.get_editor_property('positive_bounds_extension'));on=N.xyz(original.get_editor_property('negative_bounds_extension'))
    candidate.set_editor_property('positive_bounds_extension',U.Vector(0,0,0));candidate.set_editor_property('positive_bounds_extension',U.Vector(*op));candidate.set_editor_property('negative_bounds_extension',U.Vector(*on))
    current=candidate.get_bounding_box();clo=N.xyz(current.min);chi=N.xyz(current.max)
    pp=[op[i]+g['bounds_max'][i]-chi[i] for i in range(3)];nn=[on[i]+clo[i]-g['bounds_min'][i] for i in range(3)]
    assert min(pp+nn)>=-.002 and max(abs(a-b) for a,b in zip(pp+nn,op+on))<=max(op+on)+.002
    pp=[max(0,x) for x in pp];nn=[max(0,x) for x in nn]
    candidate.set_editor_property('positive_bounds_extension',U.Vector(*pp));candidate.set_editor_property('negative_bounds_extension',U.Vector(*nn))
    adjustment=dict(before=clo+chi,positive=pp,negative=nn)
    assert [M['signature'](N,candidate,i) for i in [0,1]]==signatures,'Original close/middle render data changed'
    assert candidate.get_num_triangles(2)==12 and candidate.get_material(sub.get_lod_material_slot(candidate,2,0))==mat
    bounds=N.xyz(candidate.get_bounding_box().min)+N.xyz(candidate.get_bounding_box().max)
    assert max(abs(x-y) for x,y in zip(bounds,g['bounds_min']+g['bounds_max']))<.002
    row=dict(index=index,source=g['mesh'],candidate=candidate.get_path_name(),proxy=proxy.get_path_name(),texture=tex.get_path_name(),material=mat.get_path_name(),triangles=[candidate.get_num_triangles(i) for i in range(candidate.get_num_lods())],screens=list(sub.get_lod_screen_sizes(candidate)),bounds=bounds,near_middle_exact=True,signatures=signatures,bounds_adjustment=adjustment)
    done[key]=row;path.write_text(json.dumps(done,indent=2));s.setdefault('prepared',{})[key]=row
    return dict(result='FAR_ONLY_CANOPY_VARIANT_PREPARED',index=index,triangles=row['triangles'],near_middle_exact=True,completed=len(done))
