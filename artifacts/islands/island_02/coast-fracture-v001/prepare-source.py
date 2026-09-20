from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coast-transition-v001')
s=(P/'source.py').read_text(encoding='utf-8').replace('_aaa70_coast','_aaa71_coast').replace('CoastShelf02','CoastShelf03')
start=s.index('            # Continuous shallow');end=s.index('            points.append',start)
s=s[:start]+'''            # Larger stone domains form a connected basement, not floating boulders.
            # Vary how far each headland's submerged limestone bench projects.
            reach=.13+.20*(.5+.5*np.sin(a*7+.75*np.sin(a*3)+.8))
            if u<=reach:base=-1.6-2.9*(u/reach)**1.25
            else:base=-4.5-41.5*((u-reach)/(1-reach))**1.10
            edge=min(max((width*u-2)/3,0),1)*min(max((1-u)/.10,0),1)
            # World-anchored, irregular Voronoi fractures with metre-wide deep joints.
            qx=x/8.5+.30*np.sin(y*.065);qy=y/8.5+.25*np.cos(x*.075)
            ix,iy=int(np.floor(qx)),int(np.floor(qy));near=[]
            def h(ax,ay,k):
                z=np.sin(ax*127.1+ay*311.7+k*74.7)*43758.5453
                return z-np.floor(z)
            for ox in (-1,0,1):
                for oy in (-1,0,1):
                    cx,cy=ix+ox,iy+oy;sx=cx+.15+.70*h(cx,cy,1);sy=cy+.15+.70*h(cx,cy,2)
                    near.append(((qx-sx)**2+(qy-sy)**2,cx,cy,sx,sy))
            near.sort();d0,cx,cy,sx,sy=near[0];d1,_,_,tx,ty=near[1]
            boundary=max(0,(d1-d0)/(2*max(np.hypot(tx-sx,ty-sy),.001)))*8.5
            joint=1-np.clip((boundary-.20)/1.20,0,1);joint=joint*joint*(3-2*joint)
            stone=h(cx,cy,3);pocket=1-np.clip((stone-.12)/.20,0,1)
            tilt=.35*(qx-sx)-.22*(qy-sy)
            cap=.55*(stone-.5)+tilt
            cracks=(1.5+2.5*h(cx,cy,4))*joint
            depression=3.6*pocket
            fine=.13*np.sin(x*1.1-y*.7)+.10*np.cos(y*1.3+x*.43)
            depth=base+edge*(cap-cracks-depression+fine)
            z=-46+(depth+46)*strength
'''+s[end:]
(H/'source.py').write_text(s,encoding='utf-8')
G=R/'gates/mcp/aaa71-coast-fracture-source-1'
for action in ['inspect','author','close']:
 (G/(action+'-request.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code='import runpy\nresult=runpy.run_path('+repr(str(H/'source.py'))+')['+repr(action)+']()'))),encoding='utf-8')
