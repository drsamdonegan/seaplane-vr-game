from pathlib import Path
import asyncio,json,base64,sys,hashlib
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/sys.argv[1]
async def main():
 assert not out.exists();out.mkdir()
 async with streamablehttp_client('http://127.0.0.1:8000/mcp') as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize()
   result=await session.call_tool('call_tool',arguments=dict(toolset_name='EditorToolset.EditorAppToolset',tool_name='CaptureViewport',arguments=dict(bShowUI=False,captureTransform=None,annotations=None)))
   payload=result.model_dump(mode='json',exclude_none=True);assert not payload.get('isError'),payload
   frame=json.loads(next(c['text'] for c in payload['content'] if c['type']=='text'))['returnValue']
   if isinstance(frame,str):frame=json.loads(frame)
   raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n');(out/'viewport.png').write_bytes(raw)
   frame.update(sha256=hashlib.sha256(raw).hexdigest());(out/'capture.json').write_text(json.dumps(frame,indent=2)+'\n');print(str(out/'viewport.png'))
asyncio.run(main())
