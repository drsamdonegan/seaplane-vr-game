"""First changed-compound production berth observation through serial Unreal MCP."""
from pathlib import Path
import importlib.util,json,hashlib
ROOT=Path(__file__).absolute().parents[3]
STATE={}

def start(run_id):
    assert run_id in ('p3-aircraft-collision-berth-1','p3-aircraft-collision-berth-2','p3-aircraft-collision-berth-3')
    path=ROOT/'scripts/game/probe_berth_clearance.py'
    spec=importlib.util.spec_from_file_location('_compound_berth',path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    geometry=m.component_geometry
    def collision_geometry(component,base):
        row=geometry(component,base)
        if callable(getattr(component,'get_collision_mesh',None)):
            mesh=component.get_collision_mesh()
            row['physics_collision_mesh']=mesh.get_path_name() if mesh else None
            if mesh and 'half_extent_cm' in row:row['legacy_box_half_extent_cm']=row.pop('half_extent_cm')
        return row
    m.component_geometry=collision_geometry
    load_base=m.load_base
    def load():
        b=load_base();original_module=b.module;sample=b.sample;finish=b.finish
        def module(name,relative):
            value=original_module(name,relative)
            if relative=='scripts/game/audit_gangway_pose_fixture.py':
                value.BASELINE='gates/mcp/p3-aircraft-collision-apply-1/baseline.json'
            return value
        def observe(actor):
            body=actor.get_editor_property('physics_body');mesh=body.get_collision_mesh()
            assert mesh and mesh.get_path_name()=='/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1/SM_S21_CockpitTraversal.SM_S21_CockpitTraversal'
            row=sample(actor);row['physics_collision_mesh']=mesh.get_path_name()
            native=body.get_native_mass_properties();frame=native.get_editor_property('mass_frame_local')
            inertia=b.xyz(native.get_editor_property('principal_inertia_kgm2'))
            authored=actor.get_editor_property('data').get_editor_property('mass_properties')
            com=b.xyz(authored.get_editor_property('center_of_mass_body_m'))
            target_i=b.xyz(authored.get_editor_property('principal_inertia_kgm2'))
            axes=authored.get_editor_property('principal_axes_body')
            assert max(abs(x-100*y) for x,y in zip(b.xyz(frame.translation),com))<.0002
            assert max(abs(x-y) for x,y in zip(inertia,target_i))<.001
            assert abs(sum(getattr(frame.rotation,k)*getattr(axes,k) for k in ('x','y','z','w'))) > 1-1e-10
            row['mass_frame_local']=b.pose(frame);row['principal_inertia_kgm2']=inertia
            return row
        def finished(error=None):
            finish(error)
            b.STATE['report']['collision_scope']='Existing26convexes on the single aircraft body; all production step collision remains enabled'
            b.STATE['report']['input_sha256']['scripts/game/collision/probe.py']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
            b.write()
        b.module=module;b.sample=observe;b.finish=finished
        return b
    m.load_base=load;STATE['probe']=m
    return m.start(run_id,'production')
