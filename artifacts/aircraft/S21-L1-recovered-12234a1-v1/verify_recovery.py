"""Independent persisted FBX recovery controls, with no Blender/Unreal calls.

Bind the protected memory/save/reopen signatures and original committed audit.
Original lost FBX byte identity and baseline-diff checks cannot be re-established.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'scripts/aircraft'))
import verify_secondary_fbx as base
import verify_cockpit_fbx as cockpit


def verify():
    paths=[HERE/'S21_L1_cockpit_recovered.fbx',HERE/'S21_L1_cockpit_recovered.blend',
           HERE/'S21_L1_cockpit_recovered.json',HERE/'Aircraft_Preview_Memory_Recovery.blend',
           HERE/'source-signatures.json',HERE/'reopened-signatures.json',HERE/'recover_aircraft.py',
           Path(__file__),ROOT/'docs/audits/2026-09-05-aircraft-cockpit/candidate.json']
    report={'result':'FAIL','acceptance_eligible':False,'checks':[],
            'bindings':{str(p.relative_to(ROOT)):base._hash(p) for p in paths},
            'limits':['New recovered binaries; original binary identity was not restored.',
                      'No old-baseline geometry diff is claimed because the baseline exports were lost.',
                      'Recovery is asset-source evidence only; no runtime or visual gate is promoted.']}
    def check(name,condition,**facts):
        report['checks'].append({'name':name,'result':'PASS' if condition else 'FAIL',**facts})
        assert condition,name
    try:
        original=base._json(paths[-1]);sidecar=base._json(paths[2])
        recovered=base._json(paths[4]);reopened=base._json(paths[5])
        parser=base._parser();data=base._read_fbx(paths[0],parser)
        indices=cockpit._material_indices(paths[0],parser)
        check('saved_reopened_signatures_exact',recovered==reopened)
        check('canonical_45_objects_33_meshes',set(data['models'])==set(recovered)==set(original['origins_m'])
              and set(data['geometry'])==set(original['mesh_audit']))
        check('four_original_material_names',data['material_nodes']==base.MATERIALS)
        check('centimetre_fbx_units',all(abs(data['global'][k][0]-1)<1e-7 for k in ('UnitScaleFactor','OriginalUnitScaleFactor')))
        check('recovery_binaries_bound',sidecar['recovery']['files']=={'blend':base._hash(paths[1]),'fbx':base._hash(paths[0])})
        for name,expected in original['source_hashes'].items():
            check('committed_source_'+name,base._hash(ROOT/'scripts/aircraft'/name)==expected)
        check('old_sidecar_byte_identity',base._hash(paths[-1])=='80f3633db53c1557bde9aad06172fee9f396da58d2a49f0af990a284df026866')
        for name,source in sorted(recovered.items()):
            model=data['models'][name]
            rotation=[0,0,-90] if name=='S21_Root' else [math.degrees(v) for v in source['rotation_rad']]
            check(name+'_pivot_hierarchy_scale',model['parent']==source['parent']
                  and base._max_error([model['Lcl Translation']],[source['location_cm']])<1e-5
                  and base._max_error([model['Lcl Scaling']],[source['scale']])<1e-6
                  and base._max_error([model['Lcl Rotation']],[rotation])<1e-4)
            if source['type']!='MESH':continue
            geometry=data['geometry'][name]
            check(name+'_saved_vertices_faces_smoothing_materials',
                  base._max_error([geometry['raw_vertices_cm']],[[x for row in source['vertices_cm'] for x in row]])<1e-5
                  and geometry['faces']==[tuple(f) for f in source['faces']]
                  and geometry['smoothing']['values']==list(map(int,source['smooth']))
                  and data['materials'][name]==source['material_names'])
            layer=indices[name]
            if layer is not None and layer['mapping']=='ByPolygon':
                mapped=layer['indices']
            elif layer is not None and layer['mapping']=='AllSame':
                mapped=layer['indices']*len(source['faces'])
            else:
                mapped=[]
            check(name+'_per_face_material_roles',mapped==source['material_indices'] if source['material_names'] else not mapped)
            measured=base._measure(geometry);old=original['mesh_audit'][name]
            check(name+'_closed_original_dimensions_counts',
                  all(measured[k]==old[k] for k in ('vertices','faces','triangles','boundary_edges','nonmanifold_edges','degenerate_faces'))
                  and measured['winding_mismatches']==0 and measured['signed_volume_m3']>0
                  and base._max_error(measured['local_bounds_m'],old['local_bounds_m'])<1e-6
                  and base._valid_normals(geometry))
        visual=base._json(ROOT/'scripts/aircraft/l1_cockpit_visual.json')
        check('glyph_orientation_readable_from_seat',cockpit.glyph_r_reads_from_seat(data['geometry']['Panel']['vertices'],
              original['cockpit_metrics']['glyph_vertex_ranges'],visual['panel_gauges']))
        total=sum(base._measure(data['geometry'][n])['triangles'] for n in base.RENDER)
        check('retained_47840_render_triangles',total==47840,total=total)
        check('all_input_bytes_stable',report['bindings']=={str(p.relative_to(ROOT)):base._hash(p) for p in paths})
        report['result']='PASS'
    except Exception as exc:
        report['error']=str(exc)
    report['passed']=sum(x['result']=='PASS' for x in report['checks'])
    report['failed']=sum(x['result']=='FAIL' for x in report['checks'])
    return report


if __name__=='__main__':
    report=verify()
    (HERE/'export-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('result','passed','failed')}))
    if report.get('error'):print(report['error'])
    raise SystemExit(0 if report['result']=='PASS' else 1)
