"""Blender MCP: integrate an explicitly estimated airframe mass distribution."""
from pathlib import Path
import hashlib
import json
import re
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[3]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def matrix_quaternion(m):
    # Keep double precision: Blender's mathutils Matrix narrows to float32.
    q=np.zeros(4);trace=float(np.trace(m))
    if trace>0:
        scale=2*np.sqrt(trace+1);q[3]=scale/4
        q[:3]=[(m[2,1]-m[1,2])/scale,(m[0,2]-m[2,0])/scale,(m[1,0]-m[0,1])/scale]
    else:
        i=int(np.argmax(np.diag(m)));j=(i+1)%3;k=(i+2)%3
        scale=2*np.sqrt(1+m[i,i]-m[j,j]-m[k,k]);q[i]=scale/4
        q[j]=(m[j,i]+m[i,j])/scale;q[k]=(m[k,i]+m[i,k])/scale;q[3]=(m[k,j]-m[j,k])/scale
    q/=np.linalg.norm(q)
    v=q[:3];w=q[3];skew=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]])
    restored=(2*w*w-1)*np.eye(3)+2*np.outer(v,v)+2*w*skew
    assert np.max(np.abs(restored-m))<1e-12
    return q,restored


def main(run_id):
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id or '')
    out=ROOT/'gates/p3-aircraft-balance'/run_id;out.mkdir(parents=True,exist_ok=False)
    path=ROOT/'scripts/game/mass_properties/profile.json';cfg=json.loads(path.read_text())
    source=ROOT/cfg['source_blend'];assert sha(source)==cfg['source_sha256']
    assert not bpy.data.is_dirty,'Preserve unsaved Blender work'
    bpy.ops.wm.open_mainfile(filepath=str(source));assert len(bpy.data.objects)==86
    datum=json.loads((ROOT/cfg['datum_profile']).read_text())['traversal']['physics_reference']['origin_source_root_cm']
    reflection=np.diag([1.,-1.,1.]);datum=np.array(datum)
    rows=[];max_quadrature_error=0
    for name,mass in cfg['surface_mass_kg'].items():
        obj=bpy.data.objects[name];assert obj.type=='MESH' and not obj.modifiers and not obj.constraints and mass>0
        obj.data.calc_loop_triangles()
        vertices=np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices])
        vertices=((vertices-datum)*.01)@reflection
        indices=np.array([list(t.vertices) for t in obj.data.loop_triangles]);tri=vertices[indices]
        areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5
        total=float(areas.sum());assert total>0
        centroids=tri.mean(axis=1);mean=(areas[:,None]*centroids).sum(axis=0)/total
        sums=tri.sum(axis=1)
        second=(np.einsum('nki,nkj->nij',tri,tri)+np.einsum('ni,nj->nij',sums,sums))/12
        raw=(areas[:,None,None]*second).sum(axis=0)/total
        # Independent exact degree-two surface quadrature, not vertex averaging.
        bary=np.array([[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3]])
        samples=np.einsum('ij,njk->nik',bary,tri)
        qraw=np.einsum('nki,nkj->nij',samples,samples)/3
        qraw=(areas[:,None,None]*qraw).sum(axis=0)/total
        error=float(np.max(np.abs(qraw-raw)));max_quadrature_error=max(max_quadrature_error,error);assert error<1e-10
        covariance=raw-np.outer(mean,mean);inertia=mass*(np.trace(covariance)*np.eye(3)-covariance)
        assert np.linalg.eigvalsh(inertia).min()>0
        rows.append({'name':name,'mass_kg':mass,'centre_body_m':mean.tolist(),'raw_second_moment_m2':raw.tolist(),
                     'inertia_about_part_centre_kg_m2':inertia.tolist(),'surface_area_m2':total,
                     'triangle_count':len(indices),'zero_area_triangles':int((areas<1e-15).sum()),
                     'source_bounds_body_m':[vertices.min(axis=0).tolist(),vertices.max(axis=0).tolist()],
                     'model':'uniform triangle-surface mass; design estimate'})
    for item in cfg['internal_boxes']:
        mass=item['mass_kg'];mean=(np.array(item['centre_source_cm'])-datum)*.01@reflection
        covariance=np.diag(np.array(item['half_extent_m'])**2/3);raw=covariance+np.outer(mean,mean)
        inertia=mass*(np.trace(covariance)*np.eye(3)-covariance)
        rows.append({'name':item['name'],'mass_kg':mass,'centre_body_m':mean.tolist(),'raw_second_moment_m2':raw.tolist(),
                     'inertia_about_part_centre_kg_m2':inertia.tolist(),'model':'estimated uniform internal box','basis':item['basis']})
    mass=sum(r['mass_kg'] for r in rows);assert mass==cfg['target_mass_kg']
    centre=sum(r['mass_kg']*np.array(r['centre_body_m']) for r in rows)/mass
    covariance=sum(r['mass_kg']*np.array(r['raw_second_moment_m2']) for r in rows)/mass-np.outer(centre,centre)
    tensor=mass*(np.trace(covariance)*np.eye(3)-covariance)
    # Independent parallel-axis assembly of each part's central tensor.
    parallel=np.zeros((3,3))
    for r in rows:
        arm=np.array(r['centre_body_m'])-centre
        parallel+=np.array(r['inertia_about_part_centre_kg_m2'])+r['mass_kg']*(np.dot(arm,arm)*np.eye(3)-np.outer(arm,arm))
    assert np.max(np.abs(parallel-tensor))<1e-8
    values,axes=np.linalg.eigh(tensor)
    if np.linalg.det(axes)<0:axes[:,0]*=-1
    assert np.min(values)>0 and values.max()<values.sum()-values.max()
    assert np.max(np.abs(axes@np.diag(values)@axes.T-tensor))<1e-8
    quat,restored=matrix_quaternion(axes)
    reconstructed=restored@np.diag(values)@restored.T
    assert np.max(np.abs(reconstructed-tensor))<.001
    assert abs(centre[1])<1e-6 and max(abs(tensor[0,1]),abs(tensor[1,2]))<.01,'Unexpected asymmetric airframe mass'
    assert not bpy.data.is_dirty and sha(source)==cfg['source_sha256']
    result={'schema':'measured-geometry-estimated-mass-v1','result':'DERIVED_UNAPPLIED_CANDIDATE','run_id':run_id,
            'source_sha256':sha(source),'profile_sha256':sha(path),'script_sha256':sha(__file__),
            'datum_profile_sha256':sha(ROOT/cfg['datum_profile']),'source_physics_datum_cm':datum.tolist(),
            'mass_kg':mass,'centre_of_mass_body_m':centre.tolist(),'inertia_body_about_com_kg_m2':tensor.tolist(),
            'principal_inertia_kg_m2':values.tolist(),'principal_axes_body_columns':axes.tolist(),
            'principal_axes_quaternion_xyzw':quat.tolist(),
            'quaternion_reconstruction_max_kg_m2':float(np.max(np.abs(reconstructed-tensor))),
            'quadrature_max_m2':max_quadrature_error,'parts':rows,'objects_preserved':len(bpy.data.objects),
            'geometry_or_blend_mutated':False,'whole_game_acceptance':False,
            'limits':['Masses/distributions are estimates, not measured historical specifications','No runtime application, force-model acceptance, body impulse or flight test yet']}
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return {k:v for k,v in result.items() if k!='parts'}
