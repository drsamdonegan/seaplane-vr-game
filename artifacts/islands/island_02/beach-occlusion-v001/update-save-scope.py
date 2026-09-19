from pathlib import Path
import ast
p=Path(__file__).with_name('native-pilot.py');s=p.read_text()
a='material_overrides=3,all_other_observed_fields_exact=True';b="material_overrides=7 if s.get('stone_enabled') else 3,stone_enabled=s.get('stone_enabled',False),stone_material=s.get('stone_material'),all_other_observed_fields_exact=True"
assert s.count(a)==1;s=s.replace(a,b);ast.parse(s);p.write_text(s)
