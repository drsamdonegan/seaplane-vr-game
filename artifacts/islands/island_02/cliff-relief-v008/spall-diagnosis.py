"""Quantify the new finite cuts against the identical V7 base field."""
from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v007')
a=np.load(OLD/'wall-field.npz');b=np.load(H/'wall-field.npz')
for name in ('u_m','z_m','filtered_radius_m','retained_radius_m','boundaries_u_m','top_samples'):assert np.array_equal(a[name],b[name]),name
delta=b['relief_m']-a['relief_m'];assert delta.min()>-1e-8
m=json.loads((H/'manifest.json').read_text());cuts=json.loads((H/'fragment-layout.json').read_text())['fracture_cuts']
r=dict(result='FINITE_FRACTURE_FIELD_DIFFERENCE_MEASURED',source_sha256=m['source_sha256'],cuts=len(cuts),identical_base_chart_and_filtered_surface=True,
    sampled_field_size=list(delta.shape),nonnegative_recess=True,maximum_additional_recess_m=float(delta.max()),coverage_over2cm_fraction=float((delta>.02).mean()),coverage_over20cm_fraction=float((delta>.2).mean()),
    scope='Radial field samples before canonical source fades/composition; not rendered coverage, a physical-contact bound or an art pass.')
(H/'spall-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
