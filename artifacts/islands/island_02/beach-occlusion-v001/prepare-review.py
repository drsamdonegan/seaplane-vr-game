from pathlib import Path
import ast
H=Path(__file__).parent;P=H.with_name('shore-contact-v002');T=H.with_name('tree-breeze-v001')
for name in ('motion.py','capture-motion.py'):
 text=(P/name).read_text().replace('SHORE_CONTACT2','BEACH_OCCLUSION1')
 ast.parse(text);(H/name).write_text(text)
text=(T/'perf.py').read_text().replace("wanted=s['selected']","wanted=s['selected']=='ContactAO01'").replace('TREE_BREEZE1','BEACH_OCCLUSION1').replace('for all 1162 plants','for seven sand and dry-stone overrides').replace('Canopy timing','Beach timing')
ast.parse(text);(H/'perf.py').write_text(text)
