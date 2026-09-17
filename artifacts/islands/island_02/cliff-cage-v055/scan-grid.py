"""Sample an already licensed rock displacement onto the proven conforming grid."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,time,os
H=Path(__file__).parent;R=H.parents[3];S=H.with_name('cliff-cage-v053');SOURCE=S/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,x):(H/name).write_text(json.dumps(x,indent=2)+'\n')

def run():
    q=json.loads((H/'config.json').read_text());sq=json.loads((H/'scan-config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve() and sha(SOURCE)==q['source_sha256'];assert not (H/'scan-grid-result.json').exists()
    path=R/sq['displacement'];provenance=json.loads((path.parent/'displacement-provenance.json').read_text());assert sha(path)==provenance['sha256']
    try:
        image=bpy.data.images.load(str(path),check_existing=False);image.colorspace_settings.name='Non-Color';pixels=np.empty(len(image.pixels),np.float32);image.pixels.foreach_get(pixels);field=pixels.reshape(image.size[1],image.size[0],4)[:,:,0].astype(float);del pixels
        y0,y1=q['grid']['y'];z0,z1=q['grid']['z'];h=q['grid']['step'];ny=round((y1-y0)/h);nz=round((z1-z0)/h);yy,zz=np.meshgrid(y0+np.arange(ny+1)*h,z0+np.arange(nz+1)*h,indexing='ij')
        fy=np.fft.fftfreq(field.shape[0])[:,None];fx=np.fft.rfftfreq(field.shape[1])[None,:];sx=sq['filter_m']/(y1-y0)*field.shape[1];sz=sq['filter_m']/(z1-z0)*field.shape[0];field=np.fft.irfft2(np.fft.rfft2(field)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sz)**2)),s=field.shape)
        u=(yy.ravel()-y0)/(y1-y0);t=(zz.ravel()-z0)/(z1-z0);px=(.01+.98*u)*(field.shape[1]-1);pz=(.01+.98*t)*(field.shape[0]-1);ix=np.floor(px).astype(int);iz=np.floor(pz).astype(int);a=px-ix;b=pz-iz
        sample=(1-a)*(1-b)*field[iz,ix]+a*(1-b)*field[iz,ix+1]+(1-a)*b*field[iz+1,ix]+a*b*field[iz+1,ix+1];center=float(np.median(sample));relief=-sq['relief_scale_m']*(sample-center)
        y=yy.ravel();z=zz.ravel();aa=(y-188)/30;bb=(z-22)/20;macro=np.c_[np.ones(len(y)),aa,bb,aa*aa,aa*bb,bb*bb,aa**3,aa*aa*bb,aa*bb*bb,bb**3]@q['macro_coefficients'];target=macro+relief-.1;pts=np.c_[np.zeros(len(y)),-y,z]
        old=H.with_name('cliff-cage-v054');oldq=json.loads((old/'previous-field-config.json').read_text());previous=runpy.run_path(str(old/'previous-target.py'))['field'](oldq,pts,'fractured');distance=np.minimum.reduce([y-y0,y1-y,z-z0,z1-z]);fade=np.clip(distance/q['fade_m'],0,1);grid=((target-previous)*fade*q['strength']).reshape(ny+1,nz+1);grid[[0,-1],:]=0;grid[:,[0,-1]]=0
        data=np.load(H/'grid2-union.npz');v=data['reference_vertices'];f=data['triangles'];nv=v.copy();y=-v[:,1].astype(float);z=v[:,2].astype(float);ids=np.flatnonzero((y>=y0-2e-5)&(y<=y1+2e-5)&(z>=z0-2e-5)&(z<=z1+2e-5));gx=np.clip((y[ids]-y0)/h,0,ny);gz=np.clip((z[ids]-z0)/h,0,nz);iy=np.minimum(np.floor(gx).astype(int),ny-1);iz=np.minimum(np.floor(gz).astype(int),nz-1);u=gx-iy;t=gz-iz;a=grid[iy,iz];b=grid[iy+1,iz];c=grid[iy,iz+1];d=grid[iy+1,iz+1];delta=np.where(u+t<=1,a+(b-a)*u+(c-a)*t,d+(c-d)*(1-u)+(b-d)*(1-t));nv[ids,0]=(v[ids,0].astype(float)+delta).astype(np.float32)
        np.savez_compressed(H/'scan-union.npz',vertices=nv,reference_vertices=v,triangles=f,source_faces=data['source_faces'],source_barycentric=data['source_barycentric'],original_vertices=data['original_vertices'],original_triangles=data['original_triangles'],grid=grid,sampled_scan=sample.reshape(ny+1,nz+1))
        result=dict(result='LICENSED_SCAN55_GRID_SAMPLED_NOT_QUALIFIED',pid=os.getpid(),provenance=provenance,parameters=sq,scan_sample_range=[float(sample.min()),float(sample.max())],scan_median=center,relief_range_m=[float(relief.min()),float(relief.max())],maximum_delta_m=float(abs(nv[:,0]-v[:,0]).max()),triangles=len(f),source53_unchanged=True,native_accepted=False)
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(SOURCE)==q['source_sha256']
    write('scan-grid-result.json',result);return result
