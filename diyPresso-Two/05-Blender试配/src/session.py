import sys,asyncio,os,subprocess,json,hashlib
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def session():
    p=StdioServerParameters(command=sys.executable,args=['-m','blender_mcp'],env=dict(os.environ))
    async with stdio_client(p) as (read,write), ClientSession(read,write) as s:
        init=await s.initialize();available=[t.name for t in (await s.list_tools()).tools]
        assert 'execute_blender_code' in available
        info={'server':init.serverInfo.name,'package':'mcp-for-blender 2.6.5','protocol':init.protocolVersion,'calls':[]}
        print('MCP:',info,flush=True)
        async def call(name,code):
            result=await s.call_tool('execute_blender_code',{'code':code})
            text=' '.join(getattr(c,'text','') for c in result.content)
            if result.isError or 'Code executed successfully:' not in text:raise RuntimeError(text[:2600])
            print(text[:500],flush=True);info['calls'].append({'tool':'execute_blender_code','step':name,'sha256':hashlib.sha256(code.encode()).hexdigest(),'message':text[:800]})
        await call('connect','import bpy;print(bpy.app.version_string, bpy.context.scene.name)')
        if '--test' not in sys.argv:
            await call('build',Path('/work/scene/build_scene.py').read_text())
            await call('validate',Path('/work/scene/check_scene.py').read_text())
            Path('out/mcp-log.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))

async def main():
    with open('out/host.log','w') as log:
        proc=subprocess.Popen([sys.argv[1],'--factory-startup','-noaudio','-t','3','--python-exit-code','21','--python','/work/src/host.py'],stdout=log,stderr=log)
        try:
            for k in range(240):
                if Path('/tmp/ready').exists():break
                if proc.poll() is not None:raise RuntimeError('see out/host.log')
                await asyncio.sleep(.1)
            else:raise TimeoutError('Blender initialization')
            await asyncio.wait_for(session(),timeout=165)
        finally:
            Path('/tmp/end').touch()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=5)
asyncio.run(main())
