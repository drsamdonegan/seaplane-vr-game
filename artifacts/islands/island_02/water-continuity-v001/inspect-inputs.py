from pathlib import Path
import json
H=Path(__file__).parent;g=json.loads((H/'inspection.json').read_text())['graph']
for n in g['nodes']:
 if n['class'] in ('MaterialExpressionCustom','MaterialExpressionTextureObject','MaterialExpressionTextureSample','MaterialExpressionTransform','MaterialExpressionSceneDepth','MaterialExpressionPixelDepth','MaterialExpressionWorldPosition'):
  print(n['node'].split(':')[-1],json.dumps(dict(zip(n['input_pin_names'],[(v or '').split(':')[-1] for v in n['input_nodes_in_native_order']])),separators=(',',':')))
