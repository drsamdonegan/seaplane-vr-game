"""Bind the exact native stone pose recipe to the saved shoreline source."""
from pathlib import Path
import bpy,json,hashlib,os
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 assert not bpy.data.is_dirty;assert os.getpid()==read(H/'blender-final-owner.json')['pid'];parent=Path(read(H/'source-manifest.json')['source']);assert sha(parent)==read(H/'source-manifest.json')['sha256'];rows=read(H/'stone-actual.json')['rows'];assert len(rows)==31;source=H/'DriftwoodCove_ShoreNatural02.blend';assert not source.exists();bpy.ops.wm.open_mainfile(filepath=str(parent),load_ui=False,use_scripts=False)
 for i,row in enumerate(rows):
  p=row['actual_transform'];o=bpy.data.objects.new('ShoreReefContact_%03d'%i,None);bpy.context.scene.collection.objects.link(o);o.location=(p[0]*.01,-p[1]*.01,p[2]*.01);o.empty_display_size=.2;o['native_component']=row['component'];o['native_instance']=row['instance'];o['native_transform']=json.dumps(p);o['previous_native_transform']=json.dumps(row['old_transform']);o['geometry_policy']='Existing native reef mesh, material, orientation and scale retained. World-space pose controls; terrain object remains island-local.'
 recipe=json.dumps(rows,sort_keys=True);bpy.context.scene['shore_stone_recipe']=recipe;bpy.context.scene['geometry_parent_sha256']=sha(parent);bpy.context.scene['scope']='Softened submerged jetty-bank flanks and31reseated reef stones; Source01 and native-expectations.npz own the precise terrain export.';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);digest=sha(source);bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and bpy.context.scene['shore_stone_recipe']==recipe
 r=dict(result='SHORE_AND_STONE_SOURCE_SAVED_REOPENED',source=str(source),sha256=digest,parent_source=str(parent),parent_sha256=sha(parent),stone_recipe_sha256=sha(H/'stone-actual.json'),stones=len(rows),terrain_geometry_unchanged_from_parent=True,pid=os.getpid());(H/'source-final.json').write_text(json.dumps(r,indent=2));return r
