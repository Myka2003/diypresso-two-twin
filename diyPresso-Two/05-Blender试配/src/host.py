# Runs in a fresh isolated Blender GUI, never in a user's session.
import bpy,runpy,pathlib
module=runpy.run_path('/mcp/blender_mcp/bundled/addon.py',run_name='diy_mcp')
bridge=module['BlenderMCPServer']('127.0.0.1',9876)
bridge.start()
if not bridge.running:raise RuntimeError('addon startup failed')
def close_if_done():
    if pathlib.Path('/tmp/end').exists():
        bridge.stop();bpy.ops.wm.quit_blender();return None
    return .2
bpy.app.timers.register(close_if_done,persistent=True)
pathlib.Path('/tmp/ready').touch()
