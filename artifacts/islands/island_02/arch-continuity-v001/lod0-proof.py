import json,array,hashlib,gc
def run(N,s,H):
 U=N.U;exp=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ArchContinuity_V1Trial/'+exp['mesh']);before=json.loads((H/'native-dump.json').read_text());rows=[]
 for row in before['sections']:
  section=row['section'];x=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);digests={}
  for label,typ,items in [('positions','f',(v for p in x[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in x[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in x[3] for v in (p.x,p.y))),('indices','I',x[1])]:
   payload=array.array(typ,items);digest=hashlib.sha256(payload).hexdigest();assert digest==row['files'][label]['sha256'],(section,label);digests[label]=digest
  rows.append(dict(section=section,triangles=len(x[1])//3,hashes=digests));del x;gc.collect()
 r=dict(result='LOD0_AFTER_REDUCTION_EXACT',triangles=sum(r['triangles'] for r in rows),sections=rows,scope='Byte-exact LOD0 positions,oriented indices,normals,UV0 against previously verified native import after adding reduction levels. UV1 input is retained in source; reduced-level UV1 appearance reviewed separately.');N.write(H/'lod0-after-proof.json',r);return dict(result=r['result'],triangles=r['triangles'])
