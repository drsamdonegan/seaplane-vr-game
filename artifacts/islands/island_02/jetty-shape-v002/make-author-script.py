from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
t=(R/'scripts/game/author_new_island_jetty.py').read_text()
t=t[:t.index('\ndef preview():')]
t=t.replace('ROOT=Path(__file__).resolve().parents[2]',"ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')\nH=Path(__file__).parent")
t=t.replace("cfg=ROOT/'scripts/game/new_island_jetty.json'","cfg=H/'authoring-config.json'")
t=t.replace("if out.exists() or bpy.data.filepath or bpy.data.is_dirty:","if (out/'manifest.json').exists() or bpy.data.filepath or bpy.data.is_dirty:")
t=t.replace('out.mkdir(parents=True)','out.mkdir(parents=True,exist_ok=True)')
t=t.replace("    (out/'authoring-config.json').write_bytes(cfg.read_bytes())",'    board_records=[]')
# Irregular extruded silhouettes, with cracks cut into plank ends. Mesh still solid/manifold.
at=t.index("    deck=p['deck'];")
t=t[:at]+'''    def battered_board(name,y,nominal_width,top,group,index,deck_end=False):
        # Explicit seeded geometry: weathered end splinters and deep edge splits.
        left=-1.2+rng.uniform(-.20,.32);right=1.2+rng.uniform(-.32,.20)
        if index%9==3:left=-rng.uniform(.67,.86)
        if index%11==5:right=rng.uniform(.68,.88)
        b=nominal_width/2;shear=rng.uniform(-.035,.035)
        z=top+rng.uniform(-.014,.014);slope=rng.uniform(-.018,.018)
        # Staggered jagged ends; narrow splits stop outside the central 1.12m path.
        outline=[(left,-b),(right-.06,-b+rng.uniform(-.009,.009)),
          (right+.04,-b*.64),(right-.15,-b*.32),
          (max(.57,right-rng.uniform(.20,.43)),-b*.13),(right-.04,b*.05),
          (right+.02,b*.45),(right-.10,b),(.35,b+rng.uniform(-.006,.006)),
          (left+.03,b),(left-.04,b*.58),(min(-.57,left+rng.uniform(.19,.40)),b*.16),
          (left+.04,-b*.03),(left-.02,-b*.55)]
        verts=[]
        for dz in (-.04,0):
          for x,v in outline:verts.append((x,y+v+shear*x,z+dz+slope*x))
        n=len(outline);faces=[tuple(reversed(range(n))),tuple(n+j for j in range(n))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        obj=mesh(name,verts,faces,'wood',group)
        board_records.append(dict(name=name,centre_y_m=y,top_m=z,endpoints_m=[left,right],shear=shear,slope=slope,central_intact_width_m=1.12))
        return obj
''' + t[at:]
a=t.index('    for i in range(count):\n');b=t.index("    for i,x in enumerate(beam['longitudinal_x_m'])",a)
t=t[:a]+'''    for i in range(count):
        y=-deck['length_m']/2+actual_width/2+i*(actual_width+deck['plank_gap_m'])
        battered_board(f'DeckPlank_{i:03}',y,actual_width-rng.uniform(.002,.020),deck['top_m'],g,i)
''' + t[b:]
a=t.index("    for i in range(count):",t.index("link=p['shore_link']"));b=t.index("    for i,x in enumerate(beam['longitudinal_x_m'])",a)
t=t[:a]+'''    for i in range(count):
        y=-(i+.5)*link['length_m']/count
        battered_board(f'LinkPlank_{i:03}',y,link['length_m']/count-deck['plank_gap_m']-rng.uniform(.002,.018),0,g,i)
''' + t[b:]
# Preserve curved smoothing exactly according to established accepted normal rules.
at=t.index('        meshdata=obj.data;')
t=t[:at]+'''        import runpy
        components=runpy.run_path(str(H.with_name('jetty-finish-v001')/'source.py'))['components']
        labels,parts_idx=components(obj.data);axes={};vv=np.array([v.co[:] for v in obj.data.vertices])
        for k,ids in enumerate(parts_idx):
            _,sing,basis=np.linalg.svd(vv[ids]-vv[ids].mean(axis=0),full_matrices=False)
            if len(sing)>1 and sing[1]<sing[0]*.2:axes[k]=basis[0]
        for face in obj.data.polygons:
            role=obj.data.materials[face.material_index].name.removeprefix('Island02Jetty_')
            if role=='wood':smooth=False
            elif role in ('blue_barrel','pale_barrel'):smooth=abs(face.normal.y)<.9999
            elif role=='rubber':smooth=abs(face.normal.z)<.9999
            elif role=='rust':smooth=True
            else:
                axis=axes.get(int(labels[face.vertices[0]]));smooth=axis is None or abs(float(np.dot(face.normal,axis)))<.9999
            face.use_smooth=smooth
        obj.data.update()
''' + t[at:]
t=t.replace("material_indices=np.array([f.material_index for f in meshdata.polygons],np.int32))","material_indices=np.array([f.material_index for f in meshdata.polygons],np.int32),uv=np.array([u.uv[:] for u in meshdata.uv_layers.active.data],np.float32),corner_normals=np.array([n.vector[:] for n in meshdata.corner_normals],np.float32))")
t=t.replace("blend=out/'DriftwoodCove_BarrelJetty.blend'","(out/'board-recipe.json').write_text(json.dumps(board_records,indent=2))\n    blend=out/'DriftwoodCove_RicketyJetty02.blend'")
(H/'source.py').write_text(t)
print('Prepared deterministic source recipe')
