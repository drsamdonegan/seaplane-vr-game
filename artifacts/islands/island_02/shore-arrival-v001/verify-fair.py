"""Verify the final offline candidate independently; do not alter the Blender source."""
from pathlib import Path
import hashlib,json,numpy as np
H=Path(__file__).parent;P=H.with_name('beach-remesh-v001')
p=np.load(H/'proposal.npz');b=np.load(H/'terrain-before.npz');q=np.load(H/'retreat-patch.npz');old=b['vertices'];new=p['vertices'];faces=b['faces']
assert np.array_equal(faces,p['faces']) and np.array_equal(b['materials'],p['materials'])
assert np.array_equal(old[:,:2],new[:,:2]) and np.all(new[:,2]<=old[:,2])
changed=np.flatnonzero(np.any(old!=new,axis=1));affected=np.flatnonzero(np.isin(faces,changed).any(axis=1))
assert np.array_equal(changed,p['changed_vertices']) and np.array_equal(affected,p['affected_faces'])
x=np.abs(old[:,0]);y=-old[:,1];protected=(x<=5)|(x>=32)|(y<=218.5)|(y>=234)
assert np.array_equal(old[protected],new[protected])
assert np.isin(b['materials'][affected],[1,3]).all()
patch=np.load(P/'patch-proposal.npz');assert np.array_equal(q['original_vertices'][patch['boundary_vertices']],q['vertices'][patch['boundary_vertices']])
assert np.array_equal(old[q['mapping']],q['original_vertices']) and np.array_equal(new[q['mapping']],q['vertices'])
tri=q['vertices'][q['faces']];rect=json.loads((P/'berth-design.json').read_text())['protected_sediment_rectangle_m'];tx=tri[:,:,0];ty=-tri[:,:,1]
cross=(tx.min(1)<=rect[1][0])&(tx.max(1)>=rect[0][0])&(ty.min(1)<=rect[1][1])&(ty.max(1)>=rect[0][1]);top=float(tri[cross,:,2].max());assert top<=-3.001+1e-6
sha=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest();assert sha==json.loads((H/'fair-review.json').read_text())['proposal_sha256']
contacts=json.loads((H/'contact-review.json').read_text());support=contacts['other_props_with_changed_support'];stones=json.loads((H/'stone-contact-proposal.json').read_text())
r=dict(result='FAIR_CANDIDATE_INVARIANTS_PASS',proposal_sha256=sha,changed_vertices=len(changed),affected_faces=len(affected),maximum_lowering_m=float((old[:,2]-new[:,2]).max()),topology_materials_xy_exact=True,no_raised_vertices=True,protected_centre_link_camp_and_outside_exact=True,patch_boundary_exact=True,berth_rectangle_maximum_z_m=top,stone_objects_checked=contacts['stone_objects_checked'],stones_requiring_reseat=contacts['moved_stones'],other_props_requiring_reseat=len(support),other_prop_families=sorted(set(x['name'].rsplit('_',1)[0] for x in support)),maximum_prop_support_change_m=contacts['maximum_other_prop_support_delta_m'],source_authored=False,native_promoted=False,whole_goal_accepted=False)
(H/'fair-invariants.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
