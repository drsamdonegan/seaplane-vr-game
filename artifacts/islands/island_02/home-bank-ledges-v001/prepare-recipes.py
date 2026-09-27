"""Prepare H223 tools offline; this file never touches Blender, UE, or the map."""
from pathlib import Path
import ast
H=Path(__file__).parent;P=H.with_name('home-bank-column-v001')
def write(name,s):
 p=H/name;assert not p.exists();ast.parse(s);p.write_text(s,encoding='utf-8')
s=(P/'dressing.py').read_text()
s=s.replace("cfg=json.loads((H/'shape.json').read_text())","cfg=json.loads((H/'ledges.json').read_text())")
s=s.replace("(P/'world-after.json.gz')","(H/'world-baseline.json.gz')")
s=s.replace("(source[:,2]<3.5)","(source[:,2]<8.5)")
write('dressing.py',s)
s=(P/'source.py').read_text().replace('bank outline','limestone ledges').replace('HomeBankColumn01','HomeBankLedges01').replace("'shape.json'","'ledges.json'").replace('H222','H223').replace('HOME_BANK_OUTLINE','HOME_BANK_LEDGES')
start=s.index(" assert proof['collapsed_faces']")
end=s.index(" o=bpy.data.objects['HomeLowShore01']",start)
s=s[:start]+" assert proof['collapsed_faces']==0 and proof['boundary_exact'] and proof['xy_exact'] and proof['submerged_exact'] and proof['upper_exact']\n assert read(H/'profile-check.json')['nonpositive_samples']==0\n"+s[end:]
start=s.index(' for key,value in uvs.items():')
end=s.index(' assert np.array_equal(f,',start)
s=s[:start]+" # XY and the cylindrical U coordinate remain exact. Only height V changes.\n assert list(uvs)==['UV0World']\n old_uv=uvs['UV0World'];new_uv=old_uv.copy();changed=np.abs(d['vertices'][:,2]-d['previous_vertices'][:,2])>1e-6\n loop_vertices=f.ravel();take=changed[loop_vertices];new_uv[take,1]=d['vertices'][loop_vertices[take],2]/4\n m.uv_layers['UV0World'].data.foreach_set('uv',new_uv.ravel());m.update()\n assert np.array_equal(arr(m.uv_layers['UV0World'].data,'uv',2),new_uv)\n"+s[end:]
s=s.replace("assert np.array_equal(arr(bpy.data.objects[NAME].data.vertices,'co',3),d['vertices'])", "assert np.array_equal(arr(bpy.data.objects[NAME].data.uv_layers['UV0World'].data,'uv',2),new_uv)\n assert np.array_equal(arr(bpy.data.objects[NAME].data.vertices,'co',3),d['vertices'])")
write('source.py',s)
for name in ['export01.py','blender-call.py','close-blender.py','verify-native.py','native.py','native-batch.py','capture.py']:
 s=(P/name).read_text().replace('HomeBankColumn01','HomeBankLedges01').replace('HomeBankColumn_V1','HomeBankLedges_V1').replace('_aaa222_bank_column','_aaa223_bank_ledges').replace('aaa222','aaa223').replace('BANK_COLUMN1_','BANK_LEDGES1_').replace('proposal04.npz','proposal01.npz')
 write(name,s)
print('H223 source/export/native recipes prepared; no native execution.')
