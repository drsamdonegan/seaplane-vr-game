"""Versioned Blender placement layer; referenced reef meshes remain unchanged."""
from pathlib import Path
import bpy,json,hashlib,os
from mathutils import Matrix,Quaternion,Vector
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def inspect():
 assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
 r=dict(result='CLEAN_SOURCE_SESSION_INSPECTED',pid=os.getpid(),filepath=bpy.data.filepath,objects=[o.name for o in bpy.data.objects]);(H/'source-inspection.json').write_text(json.dumps(r,indent=2));return r
def author():
 assert (H/'source-inspection.json').exists() and not bpy.data.is_dirty and os.getpid()==read(H/'blender-owner.json')['pid']
 proposal=read(H/'proposal.json');parent=read(H.with_name('both-shore-natural-v001')/'source-final.json');assert sha(Path(parent['source']))==parent['sha256'];out=H/'BeachStoneComposition01.blend';assert not out.exists()
 bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
 # A placement-only layer refers to the authoritative unchanged native/source meshes.
 # Coordinate conversion reflects Unreal Y into Blender Y, with metre source units.
 reflect=Matrix.Diagonal((1,-1,1,1));recipe=json.dumps(proposal['rows'],sort_keys=True)
 for row in proposal['rows']:
  p=row['new_transform'];o=bpy.data.objects.new('BeachStone_'+row['key'].replace(':','_'),None);bpy.context.scene.collection.objects.link(o)
  q=Quaternion((p[6],p[3],p[4],p[5]));native=Matrix.LocRotScale(Vector([x*.01 for x in p[:3]]),q,Vector(p[7:]));o.matrix_world=reflect@native@reflect;o.empty_display_type='CUBE';o.empty_display_size=.5
  o['native_component']=row['component'];o['native_instance']=row['index'];o['native_mesh']=row['mesh'];o['native_transform']=json.dumps(p);o['previous_native_transform']=json.dumps(row['old_transform']);o['retained_bed_embed_cm']=row['prior_embed_cm']
 bpy.context.scene['placement_recipe']=recipe;bpy.context.scene['geometry_parent']=parent['source'];bpy.context.scene['geometry_parent_sha256']=parent['sha256'];bpy.context.scene['scope']='Twelve existing compact-beach reef stones: translations only. Geometry, materials, scale and rotation retained. Apply exact native transform metadata.'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);digest=sha(out);bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False)
 assert not bpy.data.is_dirty and len(bpy.data.objects)==12 and bpy.context.scene['placement_recipe']==recipe
 r=dict(result='BEACH_STONE_PLACEMENT_SOURCE_SAVED_REOPENED',source=str(out),sha256=digest,parent_source=parent['source'],parent_sha256=parent['sha256'],proposal_sha256=sha(H/'proposal.json'),instances=12,geometry_unchanged=True,pid=os.getpid());(H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
