"""Evaluate the unchanged source008 relief at new chart coordinates."""
from pathlib import Path
import numpy as np,json,runpy,importlib.util
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
class Surface:
    def __init__(self):
        A=H.with_name('cliff-topology-v008');self.q=q=json.loads((A/'config.json').read_text());self.field=runpy.run_path(str(H.with_name('cliff-panel-v005')/'fracture-field.py'));self.distance=runpy.run_path(str(A/'prototype.py'))['distances']
        env=np.load(A/'parent-envelope.npz');self.heights=heights=env['heights'];self.angles=angles=env['angles'];raw=env['raw'];filled=raw.copy()
        for i in range(len(raw)):
            good=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[good],raw[i,good])
        blur=self.field['blur'];self.base=blur(blur(filled,q['base_filter_m'][1]/(heights[1]-heights[0]),1),q['base_filter_m'][0]/(np.radians(angles[1]-angles[0])*66),0)
        inspect=np.load(A/'inspection.npz');selected=np.load(A/'selected-patch.npz');boundary=inspect['chart'][selected['boundary']];offsets=np.r_[0,np.cumsum(selected['ring_sizes'])];self.loops=[boundary[a:b] for a,b in zip(offsets[:-1],offsets[1:])]
        d=np.load(H.with_name('cliff-topology-v007')/'candidate.npz');self.tree=BVHTree.FromPolygons([Vector(x) for x in d['vertices']],d['triangles'].tolist(),all_triangles=True)
        spec=importlib.util.spec_from_file_location('_edge_scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':q['scan']});self.tex=scan.FIELD
        guard=q['actual_root_clearance'];samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');foot=samples['points'][samples['plant_ids']==guard['plant']];xy=foot[:,:2]*[1,-1]-q['center_native_m'];a=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360
        self.floor=float(np.linalg.norm(xy,axis=1).max())+guard['radial_margin_m'];self.lo=float(a.min())-guard['angular_full_margin_degrees'];self.hi=float(a.max())+guard['angular_full_margin_degrees']
    def distance_to_boundary(self,p):return np.minimum.reduce([self.distance(p,loop) for loop in self.loops])
    def evaluate(self,p):
        q=self.q;ramp=self.field['ramp'];angle=np.degrees(p[:,0]/66);z=p[:,1];target=self.field['sample'](self.base,self.angles,self.heights,angle,z);weights=ramp(self.distance_to_boundary(p)/q['seam_blend_m'])
        keep=ramp((angle-9)/8)*ramp((60-angle)/8)*ramp((z-3)/4)*ramp((33-z)/4);vary=1-keep;su=p[:,0]+vary*(.65*np.sin(p[:,0]*.06)+.4*np.sin(z*.17));sz=z+vary*.5*np.sin(p[:,0]*.047+.8)
        sector=ramp((angle-90)/18);su+=sector*(5.7+.012*(p[:,0]-125)*(z-25)/20+.8*np.sin(p[:,0]*.071+z*.09));sz+=sector*(3.9+1.4*np.sin(p[:,0]*.052+.7)+.06*(p[:,0]-135))
        flank=ramp((angle-172)/28);su+=flank*(4.1+.06*(z-25)+.7*np.sin(p[:,0]*.041));sz+=flank*(-2.6+.045*(p[:,0]-220)+1.1*np.sin(p[:,0]*.057+.4))
        tex=self.tex;tx=(su/q['scan']['scan_width_m']%1)*tex.shape[1];tz=(sz/q['scan']['scan_height_m']%1)*tex.shape[0];ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
        target-=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*q['scan']['scan_relief_m']
        guard=q['actual_root_clearance'];fade=guard['angular_falloff_degrees'];gw=ramp((angle-self.lo+fade)/fade)*ramp((self.hi+fade-angle)/fade);out=[]
        for i,(u,h) in enumerate(p):
            a=u/66;direction=Vector((np.cos(a),-np.sin(a),0));hit,_,_,radius=self.tree.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],h)),direction,150);assert hit is not None
            rr=radius+(target[i]-radius)*weights[i]
            if h>guard['above_height_m'] and gw[i]>0:
                soft=guard['softness_m'];rr+=(self.floor+soft*np.logaddexp(0,(rr-self.floor)/soft)-rr)*gw[i]
            out.append([rr*np.cos(a)+q['center_native_m'][0],-rr*np.sin(a)-q['center_native_m'][1],h])
        return np.array(out)
