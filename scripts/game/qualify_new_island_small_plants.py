"""Pin the reviewed small-plant trial before source/native retention."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
BASE = Path('D:/SeaplaneVR-Authoring/new-island')
OUT = BASE / 'aaa05-small-plants-source-1'
NATIVE = BASE / 'art-native'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    paths = [ROOT / 'scripts/game' / name for name in (
        'new_island_small_plants_v1.json', 'new_island_small_plants_native_v1.json',
        'new_island_small_plants_runtime_v1.json', 'verify_new_island_tree_prototypes.py',
        'tree_triangle_correspondence.py', 'test_tree_triangle_correspondence.py')]
    imported = NATIVE / 'aaa05-small-plants-import-1'
    proof = read(imported / 'host-verification.json')
    assert proof['result'] == 'TREE_SOURCE_NATIVE_PASS' and len(proof['rows']) == 12
    for row in proof['rows']:
        assert len(row['oriented_triangle_proofs']) == 3 and row['normals_pass']
        assert all(p['winding'] == 'preserved' for p in row['oriented_triangle_proofs'])
    paths += [imported / name for name in ('host-verification.json',
        'host-verification-sorted-corners.json', 'oriented-triangle-verification.json')]
    for suffix in ('views-1', 'motion-1', 'cost-aerial-1'):
        folder = NATIVE / ('aaa05-small-plants-' + suffix)
        result, reload = read(folder / 'result.json'), read(folder / 'reload.json')
        assert result['result'] == 'TREE_RUNTIME_RESTORED_PENDING_RELOAD'
        assert not result['error'] and not result['restore_errors']
        assert result['changed_instances'] == 589 and result['unchanged_instances'] == 233
        assert result['visible_plants'] == 822 and result['hidden_neighbour_groups'] == 0
        assert reload['result'] == 'TREE_RUNTIME_RELOAD_VERIFIED' and not reload['dirty_after']
        assert reload['source_receipt_sha256'] == sha(folder / 'result.json')
        paths += [folder / name for name in ('result.json', 'reload.json', 'native-config.json', 'review-config.json')]
    performance = NATIVE / 'aaa05-small-plants-cost-aerial-1/performance.json'
    cost = read(performance)
    assert cost['bounds_qualified'] and cost['changed_instances'] == 589
    paths.append(performance)
    views = sorted((NATIVE / 'aaa05-small-plants-views-1').glob('*/*.png'))
    assert len(views) == 8
    motion = NATIVE / 'aaa05-small-plants-motion-1'
    assert len(list(motion.glob('native-*.png'))) == 56
    frames = [motion / ('native-' + n + '.png') for n in ('000', '018', '036', '055')]
    review = dict(result='LIMITED_SMALL_PLANT_VISUAL_REVIEW', reviewed_frames=[str(p) for p in views + frames],
        findings='All remaining bulky small-tree lobes become fine leaves, branching stems and irregular silhouettes. All8 matched native views reviewed. Four of56 sparse moving frames reviewed: small crowns retain broadly consistent colour and branching as distance and angle change. Their thinner silhouettes expose more ground than the coarse originals.',
        limitations='Sparse monoscopic captures do not establish smooth motion, stereo or exhaustive LOD acceptance. Regular bowl/cliff repetition, pale bare shoulders, water-edge joins, jetty detail and lighting remain. Three deformations of one species are not three species. Desktop cost does not prove headset or full-scene90Hz performance.',
        user_direction='User said: Yes these are much better, please replace all of the original low poly bulky trees.',
        decision='Retain all589 remaining coarse small plants as SmallPlants_V1, preserving233 improved crowns and all822 placements. Continue NI-AAA; this is approval of the tree replacement, not final environment acceptance.')
    review_path = OUT / 'visual-review.json'
    assert not review_path.exists()
    review_path.write_text(json.dumps(review, indent=2) + '\n')
    paths += views + frames + [review_path, motion / 'capture-times.json']
    target = OUT / 'qualification.json'
    assert not target.exists()
    target.write_text(json.dumps(dict(result='BOUGH_PILOT_QUALIFIED', changed_instances=589,
        native='SmallPlants_V1', evidence={str(p): sha(p) for p in paths}, decision=review['decision'],
        gpu_deltas_ms=[r['GPUTime'] for r in cost['candidate_minus_baseline']], remaining=review['limitations']), indent=2) + '\n')
    print(json.dumps(dict(qualification=str(target), evidence_files=len(paths))))


if __name__ == '__main__':
    main()
