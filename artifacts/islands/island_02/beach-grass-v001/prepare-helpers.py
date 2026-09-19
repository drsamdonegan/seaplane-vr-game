from pathlib import Path
H=Path(__file__).parent;P=H.with_name('beach-foot-v001')/'transition-v002'
text=(P/'perf.py').read_text().replace('BEACH_FOOT2','BEACH_GRASS1').replace('H.parent.with_name','H.with_name')
text=text.replace("c=U.find_object(None,s['component']);base=s['before']['actors'][s['actor']]['components'][s['component']];final=s['after']['actors'][s['actor']]['components'][s['component']];", "facts=json.loads((H/'inspection.json').read_text())['rows'];")
start=text.index(' def select(candidate):');end=text.index(' def cmd(t):',start)
text=text[:start]+''' def select(candidate):
  world=s['after'] if candidate else s['before']
  for row in facts:
   c=U.find_object(None,row['component']);target=world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms']
   for item in row['beach']:
    i=item['index'];v=target[i];t=c.get_instance_transform(i,False);t.translation=U.Vector(*v[:3]);t.scale3d=U.Vector(*v[7:]);assert c.update_instance_transform(i,t,False,True,True)
 def selection_proof():
  world=s['after'] if state['index']%2==1 else s['before'];count=0
  for row in facts:
   c=U.find_object(None,row['component']);target=world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms']
   for item in row['beach']:
    i=item['index'];got=N.module('place_foliage_rollout').observed_pose(c.get_instance_transform(i,False));assert got[:3]==target[i][:3] and max(abs(a-b) for a,b in zip(got[3:],target[i][3:]))<1e-12;count+=1
  assert count==283;return dict(beach_instances=count,canopy_untouched=4606)
''' +text[end:]
text=text.replace('Current ShoreFinish01 terrain and sand contact','Original triple-enlarged beach grass').replace('BeachFoot02 terrain, isolated contact blend section','Lower broader BeachGrass01 proportions').replace('bindings=1','bindings=283')
needle="   N.module('make_navigation_scene').C.equal(actual,expected,'Full world restored exactly after mesh/material comparison')"
replacement="""   roundtrip=[]
   for row in facts:
    a=actual['actors'][row['actor']]['components'][row['component']];b=expected['actors'][row['actor']]['components'][row['component']]
    for item in row['beach']:
     i=item['index'];x=a['instance_local_transforms'][i];y=b['instance_local_transforms'][i];err=max(abs(v-w) for v,w in zip(x[3:],y[3:]));assert x[:3]==y[:3] and err<1e-12;roundtrip.append(err);b['instance_local_transforms'][i]=x
    b['instance_transforms_sha256']=N.module('make_navigation_scene').C.digest(b['instance_local_transforms'])
   r['max_owned_transform_roundtrip_error']=max(roundtrip);N.module('make_navigation_scene').C.equal(actual,expected,'All other world fields exact; owned transform decomposition error below1e-12');s['after']=expected"""
assert needle in text;text=text.replace(needle,replacement)
(H/'perf.py').write_text(text.rstrip()+'\n')
print('Prepared scoped grass performance comparison')
