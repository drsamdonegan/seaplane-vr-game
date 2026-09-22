"""Serial native captures and projection roundtrips, retaining exact responses."""
from pathlib import Path
import asyncio,json,base64,hashlib,sys,struct,gzip
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent;name=sys.argv[1];assert name in ('water','hidden','probes','depth450','depth450-clean')
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={});await session.call_tool('describe_toolset',arguments={'toolset_name':'EditorToolset.EditorAppToolset'})
   async def call(tool,args):
    r=await session.call_tool('call_tool',arguments={'toolset_name':'EditorToolset.EditorAppToolset','tool_name':tool,'arguments':args});payload=r.model_dump(mode='json',exclude_none=True);assert not payload.get('isError'),payload
    return json.loads(next(c['text'] for c in payload['content'] if c['type']=='text'))['returnValue']
   path=H/(name+'.json');assert not path.exists(),'Inspect prior run instead of repeating'
   if name!='probes':
    r=await call('CaptureViewport',{'captureTransform':None,'annotations':None,'bShowUI':False});raw=base64.b64decode(r.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n');(H/(name+'.png')).write_bytes(raw);r.update(sha256=hashlib.sha256(raw).hexdigest(),size=list(struct.unpack('>II',raw[16:24])));path.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
   else:
    p=H.with_name('shore-grade-native-v001');group=json.loads((p/'group.json').read_text());world=json.loads(gzip.decompress((p/'world-candidate.json.gz').read_bytes()));t=world['actors'][group['actor']]['components'][group['component']]['world_transform'];x,y,z,w=t[3:7];rot=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]];r=[]
    for row in json.loads((H/'rays.json').read_text())['samples']:
     if row['pixel'] not in [[500,400],[800,440],[800,450]]:continue
     v=[a*100 for a in row['local_m']];pos={c:t[i]+sum(rot[i][j]*v[j] for j in range(3)) for i,c in enumerate('xyz')};screen=await call('WorldPosToScreenCoords',{'position':pos});hit=await call('ScreenCoordsToWorld',{'coords':screen,'traceDistance':100000});r.append({'source_ray':row,'world_position_cm':pos,'native_screen':screen,'native_nearest_hit_cm':hit})
    path.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
asyncio.run(main())
