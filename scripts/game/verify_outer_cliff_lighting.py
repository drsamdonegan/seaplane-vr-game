"""Run the shared exact source/layout/export checks on the outer-cliff batch."""
from pathlib import Path
import sys
import verify_cove_lighting_source as shared

if __name__=='__main__':
    assert len(sys.argv)>1 and sys.argv[1] in ['nav','rear_l'],'Specify nav or rear_l, optionally --exports'
    group=sys.argv.pop(1)
    shared.OUT=Path(__file__).resolve().parents[2]/'artifacts/environment/outer-cliff-lighting-v1'/group
    shared.main()
