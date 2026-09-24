"""Prepare isolated native import/verification helpers."""
from pathlib import Path
H=Path(__file__).parent
P=H.with_name('beach-foot-v001')/'transition-v002'
source=(P/'native-pilot.py').read_text()
start=source.index("   elif mode=='DUMP_CANDIDATE':")
end=source.index("   elif mode=='SCOPE_PROOF':",start)
dump=source[start:end].replace("   elif mode=='DUMP_CANDIDATE':"," if mode=='DUMP_CANDIDATE':")
dump='\n'.join(line[2:] if line.startswith('    ') else line for line in dump.splitlines())
start=source.index("   elif mode=='DUMP_COLORS':")
end=source.index("   elif mode=='APPLY_MESH':",start)
color=source[start:end].replace("   elif mode=='DUMP_COLORS':"," elif mode=='DUMP_COLORS':")
color='\n'.join(line[2:] if line.startswith('    ') else line for line in color.splitlines())
header="from pathlib import Path\nimport json,array,gc\nDEST='/Game/SeaplaneVR/Islands/Island02/ShelfTransition_V1Trial'\ndef run(N,s,H,mode,out,verify):\n U=N.U;r={}\n"
(H/'dump-native.py').write_text((header+dump+'\n'+color+'\n return r\n').replace('BEACH_FOOT2','SHELF_FAIRING1'))
code=(H.with_name('beach-profile-v002')/'water-native.py').read_text()
code=code.replace('BeachProfile_V2Trial','ShelfTransition_V1Trial').replace('WaterPolish_V1Trial/M_WaterPolish02.M_WaterPolish02','FoliageNormals_V1Trial/M_WaterFoliageNormals01.M_WaterFoliageNormals01').replace('WaterPolish_V1Trial/MI_WaterPolish02.MI_WaterPolish02','FoliageNormals_V1Trial/MI_WaterFoliageNormals01.MI_WaterFoliageNormals01').replace('ShoreFoot_V4Trial/T_ShoreFoot_Bathymetry.T_ShoreFoot_Bathymetry','BeachProfile_V2Trial/T_BeachProfile02_Bathymetry.T_BeachProfile02_Bathymetry').replace('T_BeachProfile02_Bathymetry.png','T_ShelfFairing01_Bathymetry.png').replace("names=['T_BeachProfile02_Bathymetry','M_BeachProfile02_Water','MI_BeachProfile02_Water']","names=['T_ShelfFairing01_Bathymetry','M_ShelfFairing01_Water','MI_ShelfFairing01_Water']").replace('BEACH_PROFILE2','SHELF_FAIRING1')
(H/'water-native.py').write_text(code)
code=(P/'verify-native.py').read_text();code=code[:code.index('assert not (H/')]
code+='''
assert not (H/'native-fidelity-review.json').exists();started=time.monotonic();export=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==export['expectations_sha256']
report=read(B/'aaa33-fairing-candidate-dump-1/result.json');assert report['result']=='SHELF_FAIRING1_NATIVE_ARRAYS_DUMPED'
d=np.load(H/'native-expectations.npz');vertices=d['vertices_cm'];faces=d['triangles'];normals=d['normals'];uv=d['corner_uv'];roles=d['material_indices'];slots=export['material_slots'];records=[]
for row in report['sections']:
 index=slots.index(row['role']);selected=roles==index;sp,sn,suv=canonical(vertices[faces[selected]],normals[selected],uv[selected]);ap,an,auv=native(row);exact=np.array_equal(sp,ap);assert exact
 maximum=0.;invalid=0
 for offset in range(0,len(sp),200000):
  a=an[offset:offset+200000].astype(float);b=sn[offset:offset+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);invalid+=int((length<.5).sum());angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/np.maximum(length,1e-20),-1,1)));maximum=max(maximum,float(angle.max()))
 direct=float(np.max(abs(auv-suv)));suv[:,:,1]=1-suv[:,:,1];inverse=float(np.max(abs(auv-suv)));rec=dict(role=row['role'],triangles=len(sp),every_triangle_corner_position_exact=exact,maximum_normal_error_degrees=maximum,invalid_normals=invalid,uv_error=min(direct,inverse));assert maximum<1 and invalid==0 and rec['uv_error']<.0001;records.append(rec);del sp,sn,suv,ap,an,auv;gc.collect()
result=dict(result='SHELF_FAIRING1_NATIVE_FIDELITY_PASS',records=records,source_sha256=export['source_sha256'],fbx_sha256=export['fbx_sha256'],elapsed=time.monotonic()-started,scope='Every imported LOD0 triangle position exact to saved Blender source. All normals within packing precision; UVs preserved. Colors and collision verified separately; not visual acceptance.')
(H/'native-fidelity-review.json').write_text(json.dumps(result,indent=2)+'\\n');print(json.dumps(result))
'''
(H/'verify-native.py').write_text(code)
code=(P/'verify-colors.py').read_text().replace('aaa22-beach-foot2-color-dump-1','aaa33-fairing-color-dump-1').replace('BEACH_FOOT2','SHELF_FAIRING1');(H/'verify-colors.py').write_text(code)
print('Prepared native helpers')
