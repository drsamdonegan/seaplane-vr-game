from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];failed=R/'gates/journey-package/build-new-island-shore-release-1'
assert failed.exists() and not list(failed.iterdir())
r=dict(result='PRE_BUILD_LAUNCH_FAILURE',reason='Windows PowerShell5.1 lacks System.IO.Path.IsPathFullyQualified. Wrapper stopped before prepare-build or any build process. Retry unique run2 using PowerShell7.',native_build_started=False,whole_goal_accepted=False)
(failed/'launch-failure.json').write_text(json.dumps(r,indent=2)+'\n');(H/'package-launch-recovery.json').write_text(json.dumps(r,indent=2)+'\n')
for name in ['build-owned.ps1','capture-runtime.ps1','summarize-runtime.py','verify-cook.py','reverify-package.py','select-build.py']:
 p=H/name;t=p.read_text().replace('new-island-shore-release-1','new-island-shore-release-2');p.write_text(t)
