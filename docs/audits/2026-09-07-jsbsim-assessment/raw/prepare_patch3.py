from pathlib import Path
import json, re, shutil

root = Path(__file__).absolute().parent
dest = root / 'plugin-source-3'
assert not dest.exists()
shutil.copytree(root / 'plugin-source-2', dest)
changes = []
for name in ('FDMTypes.h', 'JSBSimMovementComponent.h'):
    path = dest / 'Source/JSBSimFlightDynamicsModel/Public' / name
    data = path.read_bytes()
    count = [0]
    def category(match):
        if b'Category' in match[0]:
            return match[0]
        count[0] += 1
        # Existing declarations are single-line, including Blueprint metadata.
        return match[0].replace(b'(', b'(Category = "JSBSim", ', 1)
    updated = re.sub(rb'U(?:PROPERTY|FUNCTION)\([^\r\n]*\)', category, data)
    assert count[0] > 0
    path.write_bytes(updated)
    changes.append({'path': str(path.relative_to(dest)), 'category_additions': count[0]})
(root / 'plugin-patch-3.json').write_text(json.dumps(changes, indent=2), encoding='utf-8')
print(json.dumps(changes))
