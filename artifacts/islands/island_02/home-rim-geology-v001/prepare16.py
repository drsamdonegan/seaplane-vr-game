from pathlib import Path
H=Path(__file__).parent
s=(H/'author15.py').read_text(encoding='utf-8-sig').replace('Limestone15','Limestone16').replace('Lower15','Lower16').replace('geometry15','geometry16').replace('source15.json','source16.json').replace('lip-deformation15','lip-deformation16')
a=s.index(' steps=np.unique');b=s.index(' faces.extend(newfaces)',a)
s=s[:a]+''' steps=np.linspace(0,1,1201);tv=np.column_stack([np.interp(steps,tp,topv[:,k]) for k in range(3)]);bv=np.column_stack([np.interp(steps,bp,bottomv[:,k]) for k in range(3)])
 kernel=np.exp(-.5*(np.arange(-36,37)/12)**2);kernel/=kernel.sum()
 def fair(points):return np.column_stack([np.convolve(np.pad(points[:,k],36,mode='edge'),kernel,mode='valid') for k in range(3)])
 ft,fbot=fair(tv),fair(bv);vertices=v.tolist();new_ids=[];rings=[(bp,bottom)];nz=49;scan=np.load(H/'limestone-relief-source.npz');xs,zs,field=scan['xs'],scan['zs'],scan['field']
 for j,w in enumerate(np.linspace(0,1,nz)[1:-1],1):
  row=[]
  for q,t in enumerate(steps):
   if q==0:row.append(chain[0]);continue
   if q==len(steps)-1:row.append(chain[-1]);continue
   p=(1-w)*bv[q]+w*tv[q];weight=float(smooth(w/.06)*smooth((1-w)/.06));p=p*(1-weight)+((1-w)*fbot[q]+w*ft[q])*weight;a=math.atan2(p[1]-195.25,p[0]);s=a*260;z=p[2];u=((s*.78+.15*z-xs[0])/(xs[-1]-xs[0]))%2;u=min(u,2-u);r=((z*.92-zs[0])/(zs[-1]-zs[0]))%2;r=min(r,2-r);x=u*(len(xs)-1);y=r*(len(zs)-1);i=min(int(x),len(xs)-2);k=min(int(y),len(zs)-2);tx=x-i;ty=y-k;erosion=(1-tx)*((1-ty)*field[i,k]+ty*field[i,k+1])+tx*((1-ty)*field[i+1,k]+ty*field[i+1,k+1]);relief=.82*math.tanh(erosion*1.25)+.18*math.sin(s/9.7+z*.17)+.14*math.sin(s/3.8)+(.035+.075*(.5+.5*math.sin(s/9)))*math.cos(z*3.1+.9*math.sin(s/8)+.5*math.sin(s/3))+.045*math.cos(z*5.2+.8*math.sin(s/5));p+=weight*relief*np.array([math.cos(a),math.sin(a),0]);row.append(len(vertices));new_ids.append(len(vertices));vertices.append(p.tolist())
  rings.append((steps,row))
 rings.append((tp,chain));newfaces=[]
 def append_face(ids):
  if len(set(ids))<3:return
  p=np.array([vertices[k] for k in ids]);n=np.cross(p[1]-p[0],p[2]-p[0])
  if np.linalg.norm(n)<1e-9:return
  if math.atan2(topv[-1,1]-195.25,topv[-1,0])<math.atan2(topv[0,1]-195.25,topv[0,0]):ids[1],ids[2]=ids[2],ids[1]
  newfaces.append(ids)
 # Join unequal edge samples once; no duplicated column or T junction.
 for (a,ar),(b,br) in zip(rings,rings[1:]):
  i=j=0
  while i<len(ar)-1 or j<len(br)-1:
   if i<len(ar)-1 and (j==len(br)-1 or a[i+1]<=b[j+1]):append_face([ar[i],ar[i+1],br[j]]);i+=1
   else:append_face([ar[i],br[j+1],br[j]]);j+=1
''' + s[b:]
# Existing cliff-side remnants use stone; retain upward-facing wooded soil.
s=s.replace("material_indices[original_faces:rock_end]=1;mesh.polygons.foreach_set", "material_indices[original_faces:rock_end]=1;fn=np.cross(v[f[:original_faces,1]]-v[f[:original_faces,0]],v[f[:original_faces,2]]-v[f[:original_faces,0]]);fn/=np.maximum(np.linalg.norm(fn,axis=1)[:,None],1e-20);near=np.isin(f[:original_faces],changed).any(axis=1);material_indices[np.flatnonzero(near & (fn[:,2]<.65))]=1;mesh.polygons.foreach_set")
(H/'author16.py').write_text(s)
r=(H/'render15.py').read_text(encoding='utf-8-sig').replace('Limestone15','Limestone16').replace('clay15','clay16');(H/'render16.py').write_text(r)
print('Prepared bounded edge stitching and stone/soil transition.')
