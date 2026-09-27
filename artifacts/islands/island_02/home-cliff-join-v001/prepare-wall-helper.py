from pathlib import Path
H=Path(__file__).absolute().parent
assert not (H/'prepare-wall.py').exists(), 'Historical generator: final prepare-wall.py includes the accepted smooth 2m limit. Do not overwrite it.'
s=(H/'prepare.py').read_text().replace('join-','wall-').replace('stations=np.linspace(8,27,191)','stations=np.linspace(-56,82,1381)')
s=s.replace("ids=np.flatnonzero((abs(a-angle)<.35)&(((z>12)&(z<15.5))|((z>21)&(z<25))));assert len(ids)>40,(angle,len(ids));fits.append(np.polyfit(z[ids],r[ids],1))","eligible=np.flatnonzero(((z>12)&(z<15.5))|((z>21)&(z<25)));ids=eligible[abs(a[eligible]-angle)<.35]\n if len(ids)<40:ids=eligible[np.argsort(abs(a[eligible]-angle))[:80]]\n fits.append(np.polyfit(z[ids],r[ids],1))")
s=s.replace('smooth((a-10)/4)*smooth((25-a)/4)','smooth((a+56)/4)*smooth((82-a)/4)')
old="tx=np.clip((a-10)/15,0,1)*1023;tz=np.clip((z-12)/13,0,1)*191;relief=map_coordinates(field,[tz,tx],order=1,mode='nearest');delta=w*.75*(base-r+.12*relief);nv=v.copy();nv[:,:2]+=xy/np.maximum(r[:,None],1)*delta[:,None];return nv.astype(np.float32)"
new="""relief=np.zeros(len(v));total=np.zeros(len(v))
 for i,center in enumerate(np.arange(-55,91,14)):
  local=(a-center)/20+.5;blend=smooth(local/.18)*smooth((1-local)/.18);x=np.clip(local,0,1)
  if i%2:x=1-x
  x=x*(.82+(i%3)*.07)+(i%3)*.015;zz=np.clip((z-12)/13,0,1);zz=zz*(.84+(i%4)*.045)+(i%3)*.015;relief+=blend*map_coordinates(field,[zz*191,x*1023],order=1,mode='nearest');total+=blend
 relief/=np.maximum(total,1e-9);delta=w*.75*(base-r+.12*relief);nv=v.copy();nv[:,:2]+=xy/np.maximum(r[:,None],1)*delta[:,None];return nv.astype(np.float32)"""
assert old in s;s=s.replace(old,new).replace('JOINED_CLIFF_SECTION_PROPOSED','JOINED_CLIFF_WALL_PROPOSED').replace('One connected upper/lower cliff section','Connected upper/lower cliff wall').replace('angle_range_deg=[10,25]','angle_range_deg=[-56,82]').replace('core_angle_range_deg=[14,21]','core_angle_range_deg=[-52,78]')
(H/'prepare-wall.py').write_text(s)
