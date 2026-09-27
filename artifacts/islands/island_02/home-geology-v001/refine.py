"""Second source study: bounded monotone radial deformation without folded edge fades."""
from pathlib import Path
import bpy,numpy as np,math,json,runpy,hashlib
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from mathutils import Vector
H=Path(__file__).parent

def main():
    assert Path(bpy.data.filepath).resolve()==(H/'HomeEastGeology.blend').resolve() and not bpy.data.is_dirty
    d=np.load(H/'geometry-comparison.npz');before=d['before'];faces=d['faces'];boundary=d['boundary']
    center=np.array([0.,105.]);ang=np.arctan2(before[:,1]-center[1],before[:,0]);radius=np.linalg.norm(before[:,:2]-center,axis=1)
    bvh=BVHTree.FromPolygons(before.tolist(),faces.tolist(),all_triangles=True);stations=np.linspace(float(ang.min()),float(ang.max()),801);fits=[];tops=[]
    for a in stations:
        direction=Vector((math.cos(a),math.sin(a),0));rows=[]
        for z in np.arange(.5,32,.5):
            p,n,f,dist=bvh.ray_cast(Vector((center[0]+direction.x*600,center[1]+direction.y*600,float(z))),-direction,600)
            if p is not None:rows.append((z,600-dist))
        if len(rows)>12:
            zz,rr=np.array(rows).T;fits.append(np.polyfit(zz,rr,1));tops.append(max(zz))
        else:fits.append([float('nan')]*2);tops.append(float('nan'))
    fits=np.array(fits);tops=np.array(tops);ok=np.isfinite(tops)
    for j in range(2):fits[:,j]=np.interp(stations,stations[ok],fits[ok,j])
    tops=np.interp(stations,stations[ok],tops[ok])
    # Ray-fit noise at individual old polygon transitions must not become
    # new vertical creases. Smooth the reference profile over roughly 5 metres.
    kernel=np.exp(-.5*(np.arange(-12,13)/4.)**2);kernel/=kernel.sum()
    for j in range(2):fits[:,j]=np.convolve(np.pad(fits[:,j],12,mode='edge'),kernel,mode='valid')
    tops=np.convolve(np.pad(tops,12,mode='edge'),kernel,mode='valid')
    src=np.load(H/'measured-relief.npz');xs,zs,field=src['xs'],src['zs'],src['field']
    kd=KDTree(len(boundary))
    for k,i in enumerate(boundary):kd.insert((float(ang[i]*240),float(before[i,2]),0),k)
    kd.balance();after=before.copy();weights=[]
    def smooth(v):
        v=np.clip(v,0,1);return v*v*(3-2*v)
    for i,(x,y,z) in enumerate(before):
        a=float(ang[i]);r=float(radius[i]);dist=a*240;_,_,edge=kd.find((dist,float(z),0));top=np.interp(a,stations,tops)
        w=float(smooth(edge/3.0)*smooth((z+.3)/2.8)*smooth((top-z)/3))
        fitted=np.interp(a,stations,fits[:,0])*z+np.interp(a,stations,fits[:,1])
        u=((dist*.67+z*.08-xs[0])/(xs[-1]-xs[0]))%2;u=u if u<=1 else 2-u
        v=((z-zs[0])/(zs[-1]-zs[0]))%2;v=v if v<=1 else 2-v
        ix=u*(len(xs)-1);iz=v*(len(zs)-1);j=min(int(ix),len(xs)-2);k=min(int(iz),len(zs)-2);tx=ix-j;tz=iz-k
        erosion=float((1-tx)*((1-tz)*field[j,k]+tz*field[j,k+1])+tx*((1-tz)*field[j+1,k]+tz*field[j+1,k+1]))
        phase=dist/8.7+.16*math.sin(dist/19)+z*.012;joint=math.exp(-((phase-round(phase))/.055)**2)
        target=.20*r+.80*fitted+.55*erosion+.45*math.sin(dist/10.7)-.45*joint
        # r derivative >= .2 at every fixed (angle,z), since weight is also
        # solely a function of angle,z. This carries old overhang depth in order.
        delta=w*3*math.tanh((target-r)/3)
        after[i,0]+=delta*math.cos(a);after[i,1]+=delta*math.sin(a);weights.append(w)
    assert np.array_equal(after[boundary],before[boundary])
    o=bpy.data.objects['SM_HomeEastGeology01'];o.data.vertices.foreach_set('co',after.ravel());o.data.update()
    out=H/'bounded';out.mkdir(exist_ok=False)
    np.savez_compressed(out/'geometry-comparison.npz',before=before,after=after,faces=faces,boundary=boundary,weights=weights)
    oldn=np.cross(before[faces[:,1]]-before[faces[:,0]],before[faces[:,2]]-before[faces[:,0]]);newn=np.cross(after[faces[:,1]]-after[faces[:,0]],after[faces[:,2]]-after[faces[:,0]])
    report=dict(result='SOURCE_CANDIDATE_REQUIRES_REVIEW',boundary_exact=True,z_exact=True,radial_derivative_lower_bound=.2,max_delta_m=float(np.linalg.norm(after-before,axis=1).max()),triangles_rotated_beyond_90deg=int(np.count_nonzero(np.einsum('ij,ij->i',oldn,newn)<0)),minimum_area_m2=float(np.linalg.norm(newn,axis=1).min()/2))
    (out/'source-candidate.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'HomeEastGeology.blend'))
    return report

def render():
    ns=runpy.run_path(str(H/'author.py'));fn=ns['render'];fn.__globals__['H']=H/'bounded';return fn()
