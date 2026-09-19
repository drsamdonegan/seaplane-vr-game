from pathlib import Path
H=Path(__file__).parent
work=H/'guarded-40mm';work.mkdir(exist_ok=False)
s=(H/'source.py').read_text().replace("H=Path(__file__).parent;R=", "H=Path(__file__).parent;WORK=H/'guarded-40mm';R=")
s=s.replace("def write(name,value):(H/name)","def write(name,value):(WORK/name)")
s=s.replace("np.savez_compressed(H/'", "np.savez_compressed(WORK/'").replace("out=H/'pilot-A01'", "out=WORK/'pilot-A01'")
s=s.replace("np.load(H/'intermediate-source-arrays.npz')", "np.load(WORK/'intermediate-source-arrays.npz')").replace("(H/'simplification.json').read_text()", "(WORK/'simplification.json').read_text()")
s=s.replace("(H/'pilot-A01/authoring-config.json'", "(WORK/'pilot-A01/authoring-config.json'")
s=s.replace('Transition01','Transition02')
s=s.replace("f=faces[ids].copy();original=f.copy();verts=", "f=faces[ids].copy();original=f.copy();survivors=np.arange(len(f));verts=")
s=s.replace("old=unique[f[keep]];new=unique[tf];on=", "old=unique[original[survivors[keep]]];new=unique[tf];on=")
needle="if np.any(np.linalg.norm(nn,axis=1)<1e-10) or np.any((on*nn).sum(1)<=0):continue"
assert needle in s
s=s.replace(needle,needle+"\n     ua=uv[original[survivors[keep]]];ub=uv[tf];a=ua[:,1]-ua[:,0];b=ua[:,2]-ua[:,0];va=a[:,0]*b[:,1]-a[:,1]*b[:,0];a=ub[:,1]-ub[:,0];b=ub[:,2]-ub[:,0];vb=a[:,0]*b[:,1]-a[:,1]*b[:,0]\n     if np.any(va*vb<=0):continue")
s=s.replace("f=tf;members[dst]", "f=tf;survivors=survivors[keep];members[dst]")
s=s.replace("wood_position_uv_normal_exact=True,uv_vertex_spread", "original_triangle_geometry_and_uv_orientation_guard=True,wood_position_uv_normal_exact=True,uv_vertex_spread")
(H/'source2.py').write_text(s)
c=(H/'source-client.py').read_text().replace('aaa38-foliage-source-1','aaa38-foliage-source-2').replace("H/'source.py'", "H/'source2.py'")
(H/'source-client2.py').write_text(c)
verify=(H/'verify-source.py').read_text().replace("H=Path(__file__).parent;R=", "H=Path(__file__).parent;WORK=H/'guarded-40mm';R=")
verify=verify.replace("(H/'pilot-A01/", "(WORK/'pilot-A01/").replace("(H/'collapse-plan.npz')", "(WORK/'collapse-plan.npz')").replace("(H/'source-verification.json')", "(WORK/'source-verification.json')")
verify += "\nassert r['final_triangle_geometry_flips']==0 and r['final_triangle_uv_flips']==0\n"
(H/'verify-source2.py').write_text(verify)
print('Prepared guarded source correction and independent source audit; no asset mutations.')
