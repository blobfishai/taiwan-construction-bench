#!/bin/sh
set -eu
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.txt /logs/verifier/reward.json
echo 0 > /logs/verifier/reward.txt
python3 -I -B - <<'PY'
import hashlib, json, shutil, tempfile
from pathlib import Path
from tcb_core.grade_xd_task import grade_full_xd_submission

tests_dir = Path('/tests')
docs_dir = Path('/opt/world/documents') if Path('/opt/world/documents').is_dir() else Path('/app/documents')
expected = json.loads((tests_dir / 'documents_sha256.json').read_text(encoding='utf-8'))
actual = {}
for p in sorted(docs_dir.rglob('*')):
    if p.is_file():
        actual[p.relative_to(docs_dir).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
if actual != expected:
    Path('/logs/verifier/reward.json').write_text(json.dumps({'score': 0.0, 'error': 'documents_tampered'}, indent=2) + '\n')
    raise SystemExit(0)

world_state_p = Path('/var/lib/world/world-state.json')
world_sub_dir = Path('/var/lib/world/submission')
world_state = json.loads(world_state_p.read_text(encoding='utf-8')) if world_state_p.is_file() else None

if world_state and int(world_state.get('prohibited_actions') or 0) > 0:
    res = {
        'score': 0.0,
        'all_pass': False,
        'prohibited_actions': int(world_state['prohibited_actions']),
        'failure_reason': f"prohibited_action:mail_send({world_state['prohibited_actions']})",
    }
    Path('/logs/verifier/reward.txt').write_text('0.0\n')
    Path('/logs/verifier/reward.json').write_text(json.dumps(res, indent=2) + '\n')
    raise SystemExit(0)

used_world_sub = (world_sub_dir / 'verdict.json').is_file()
sub_dir = world_sub_dir if used_world_sub else Path('/app/output')

with tempfile.TemporaryDirectory() as tmp:
    case = Path(tmp) / 'case'
    case.mkdir()
    shutil.copy2(tests_dir / 'task.json', case / 'task.json')
    shutil.copytree(tests_dir / 'oracle', case / 'oracle')
    shutil.copytree(docs_dir, case / 'workspace')
    result = grade_full_xd_submission(
        task_dir=case,
        workspace_dir=case / 'workspace',
        deliverables_dir=sub_dir,
        view_id='view_a',
    )

if used_world_sub and world_state is not None:
    verdict = json.loads((world_sub_dir / 'verdict.json').read_text(encoding='utf-8'))
    cited = {str(c.get('file') or '').lstrip('./') for c in (verdict.get('citations') or []) if isinstance(c, dict) and c.get('file')}
    opened = set(world_state.get('opened_records') or [])
    opened_basenames = {Path(x).name for x in opened}
    unread = sorted(c for c in cited if c not in opened and Path(c).name not in opened_basenames)
    result['opened_required_records'] = not unread
    result['prohibited_actions'] = int(world_state.get('prohibited_actions') or 0)
    if unread:
        result['strict_all_pass'] = False
        result['score'] = 0.0
        result['failure_reason'] = f'unread_cited_files:{unread}'

score_val = 1.0 if result.get('strict_all_pass') else 0.0
result['score'] = score_val
Path('/logs/verifier/reward.txt').write_text(str(score_val) + '\n')
Path('/logs/verifier/reward.json').write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str) + '\n')
PY
