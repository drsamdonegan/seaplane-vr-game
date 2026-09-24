from pathlib import Path
import asyncio,json,subprocess,sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa34-twig-rollout-1';PY='C:/Users/User/AppData/Local/Programs/Python/Python312/python.exe'
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=180) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={});desc=await session.call_tool('describe_toolset',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools'));assert not desc.isError
   async def call(mode,run):
    raw=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_TWIG_CONTINUITY1_'+mode,run_id=run)));data=raw.model_dump(mode='json',exclude_none=True);(C/(run+'-mcp.json')).write_text(json.dumps(data,indent=2)+'\n');assert not data.get('isError'),run;value=json.loads(json.loads(next(x['text'] for x in data['content'] if x['type']=='text'))['returnValue']);assert value['result']!='FAIL',value;return value
   print(json.dumps(await call('CHECK_BASELINE' if '--resume' in sys.argv else 'LOAD_BASELINE','aaa34-rollout-resume-1' if '--resume' in sys.argv else 'aaa34-rollout-load-1')),flush=True)
   for spec in json.loads((H/'variants.json').read_text())['variants']:
    name=spec['name'];folder=H/name
    if (folder/'native-import.json').exists():assert (folder/'native-verification.json').exists();continue
    run='aaa34-import-'+name.lower().replace('sm_island02_','').replace('_','-')+'-1';result=await call('IMPORT_'+name,run);print(json.dumps(dict(name=name,result=result['result'])),flush=True)
    with (C/(run+'-verify.log')).open('w') as log:verify=subprocess.run([PY,'-X','utf8','-B',str(H/'verify-native.py'),name],stdout=log,stderr=subprocess.STDOUT,cwd=R)
    assert verify.returncode==0,str(C/(run+'-verify.log'));print(json.dumps(dict(name=name,result='SOURCE_NATIVE_VERIFIED')),flush=True)
asyncio.run(main())
