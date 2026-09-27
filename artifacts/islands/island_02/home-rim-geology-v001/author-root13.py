from pathlib import Path
import bpy,json,hashlib,os
from mathutils import Matrix,Quaternion
H=Path(__file__).parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 assert not bpy.data.is_dirty;assert os.getpid()==read(H/'blender-final-owner.json')['pid'];parent=H/'HomeUpperLimestone12.blend';assert sha(parent)==read(H/'source12.json')['sha256'];rows=read(H/'root-actual.json')['rows'];assert rows;source=H/'HomeCoastEnvironment13.blend';assert not source.exists();bpy.ops.wm.open_mainfile(filepath=str(parent),load_ui=False,use_scripts=False)
 for i,row in enumerate(rows):
  p=row['actual_transform'];o=bpy.data.objects.new('HomeEdgeTree_%03d'%i,None);bpy.context.scene.collection.objects.link(o);o.location=(p[0]*.01,-p[1]*.01,p[2]*.01);o.empty_display_size=.5;o['native_component']=row['component'];o['native_instance']=row['instance'];o['native_transform']=json.dumps(p);o['previous_native_transform']=json.dumps(row['old_transform']);o['geometry_policy']='Existing full tree mesh, materials, root deformation and LODs retained; native translation only.'
 recipe=json.dumps(rows,sort_keys=True);bpy.context.scene['home_edge_tree_recipe']=recipe;bpy.context.scene['geometry_parent_sha256']=sha(parent);bpy.context.scene['scope']='Natural home upper coast, retained lower shore and reseated edge trees. Source12 owns the two exact exported mesh arrays.';bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True);digest=sha(source);bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and bpy.context.scene['home_edge_tree_recipe']==recipe
 result=dict(result='HOME_CLIFF_AND_EDGE_TREE_SOURCE_SAVED_REOPENED',source=str(source),sha256=digest,parent_source=str(parent),parent_sha256=sha(parent),root_recipe_sha256=sha(H/'root-actual.json'),trees=len(rows),terrain_geometry_unchanged_from_parent=True);(H/'source-final.json').write_text(json.dumps(result,indent=2));return result
