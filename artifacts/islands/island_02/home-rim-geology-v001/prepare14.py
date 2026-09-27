from pathlib import Path
H=Path(__file__).parent
s=(H/'author11.py').read_text().replace('Limestone11','Limestone14').replace('Lower11','Lower14').replace('geometry11','geometry14').replace('source11.json','source14.json').replace("'blender-owner.json'","'blender-final-owner.json'")
s=s.replace("tp=parameters(topv);bp=parameters(bottomv);steps=", """tp=parameters(topv);bp=parameters(bottomv)
 # Reconstruct an ordered lip; the previous contour doubled back into itself.
 # Its displacement fades into the retained soil over six metres.
 original_v=v.copy();original_top=topv.copy();regular_top=np.linspace(0,1,1801)
 radius=np.linalg.norm(topv[:,:2]-[0,195.25],axis=1);angle=np.arctan2(topv[:,1]-195.25,topv[:,0]);kernel_top=np.exp(-.5*(np.arange(-30,31)/10)**2);kernel_top/=kernel_top.sum()
 def filtered(values):
  y=np.interp(regular_top,tp,values);y=np.convolve(np.pad(y,30,mode='edge'),kernel_top,mode='valid');return np.interp(tp,regular_top,y)
 rr=filtered(radius);zz=filtered(topv[:,2]);aa=angle[0]+tp*(angle[-1]-angle[0]);target=np.column_stack([rr*np.cos(aa),195.25+rr*np.sin(aa),zz]);edgefade=smooth(tp/.015)*smooth((1-tp)/.015);target=topv+(target-topv)*edgefade[:,None];displacement=target-topv
 kd=KDTree(len(chain))
 for i,p in enumerate(original_top):kd.insert(Vector(p),i)
 kd.balance();changed=[]
 for i in np.unique(np.array(faces)):
  _,j,distance=kd.find(Vector(v[i]))
  if distance<6:
   v[i]+=displacement[j]*float(smooth(1-distance/6));changed.append(int(i))
 v[chain]=target;topv=v[chain];changed=np.unique(np.r_[changed,chain]);np.savez_compressed(H/'lip-deformation14.npz',indices=changed,before=original_v[changed],after=v[changed])
 steps=""")
s=s.replace("if np.dot(n,mid)<0:ids[1],ids[2]=ids[2],ids[1]", "if topv[-1,1]>topv[0,1]:ids[1],ids[2]=ids[2],ids[1]")
s=s.replace("normals[d['boundary']]=oldnorm[d['boundary']]", "normals[changed]=calculated[changed]")
s=s.replace("source_vertices_unchanged=True", "source_vertices_unchanged=False,lip_vertices_adjusted=len(changed),maximum_lip_displacement_m=float(np.linalg.norm(v[changed]-original_v[changed],axis=1).max())")
(H/'author14.py').write_text(s)
r=(H/'render11.py').read_text().replace('Limestone11','Limestone14').replace('clay11','clay14').replace('resolution_percentage=110','resolution_percentage=100').replace("['root_outer_wide','rim_coast']","['rim_top','root_outer_wide','rim_coast']")
(H/'render14.py').write_text(r)
print('Prepared explicit ordered-lip source and three review views.')
