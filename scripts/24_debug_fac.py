"""Render the bedding ramp's Fac input straight to screen as greyscale.

If the wall comes back a flat mid-grey, the per-bed tone is not reaching the
ramp and no amount of tuning colour stops will produce banded rock.
"""
import bpy, sys, os, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC

argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="renders/iterations/dbgfac")
ap.add_argument("--node", default="bedding")     # node LABEL to tap
ap.add_argument("--socket", default="Fac")
ap.add_argument("--output", action="store_true",
                help="tap the node's first OUTPUT instead of an input link")
A = ap.parse_args(argv)

m = bpy.data.materials["MAT_Limestone_Layered"]
nt = m.node_tree
ramp = next(n for n in nt.nodes if n.label == A.node)
src = ramp.outputs[0] if A.output else ramp.inputs[A.socket].links[0].from_socket
em = nt.nodes.new("ShaderNodeEmission"); em.location = (1400, -600)
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
nt.links.new(src, em.inputs["Color"])
nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
sc = bpy.context.scene
sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = 0.0
BC.setup_render(samples=16)
BC.render_camera("CAM_REF_03_INTERIOR_UPWARD", A.out, samples=16)
print("DEBUG_FAC_DONE", A.out)
