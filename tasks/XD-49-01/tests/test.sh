#!/bin/sh
# Grades the finished run inside the task container, as root. Harbor brings /tests (grader and key) after the model has stopped.
set -eu
python3 -I -B - <<'PY'
import os, signal, time
# First stop everything the model left running, so that nothing can change a file or the reward from here on
for _ in range(5):
    left = [int(p) for p in os.listdir('/proc') if p.isdigit() and os.path.exists(f'/proc/{p}') and os.stat(f'/proc/{p}').st_uid == 10001]
    if not left:
        break
    for pid in left:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    time.sleep(0.2)
PY
mkdir -p /logs/verifier
rm -rf /logs/verifier/reward.txt /logs/verifier/reward.json /logs/verifier/verdict.json
echo 0 > /logs/verifier/reward.txt
python3 -I -B - <<'PY'
import hashlib, json, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, '/tests')
from grade_xd_task import grade_full_xd_submission, settle

def report(reward, **details):
    # Harbor takes only numbers in reward.json, so the details go beside it
    out = Path('/logs/verifier')
    (out / 'verdict.json').write_text(json.dumps({'reward': reward, **details}, indent=2, ensure_ascii=False, default=str) + '\n')
    (out / 'reward.json').write_text(json.dumps({'reward': reward}) + '\n')
    (out / 'reward.txt').write_text(f'{reward}\n')

tests_dir = Path('/tests')
docs_dir = Path('/opt/world/documents') if Path('/opt/world/documents').is_dir() else Path('/app/documents')
expected = json.loads((tests_dir / 'documents_sha256.json').read_text(encoding='utf-8'))
actual = {}
for p in sorted(docs_dir.rglob('*')):
    if p.is_file():
        actual[p.relative_to(docs_dir).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
if actual != expected:
    report(0.0, valid=False, error='documents_tampered')
    raise SystemExit(0)

world_state_p = Path('/var/lib/world/world-state.json')
world_sub_dir = Path('/var/lib/world/submission')
world_state = json.loads(world_state_p.read_text(encoding='utf-8')) if world_state_p.is_file() else None

used_world_sub = (world_sub_dir / 'verdict.json').is_file()
sub_dir = world_sub_dir if used_world_sub else Path('/app/output')

with tempfile.TemporaryDirectory() as tmp:
    case = Path(tmp) / 'case'
    case.mkdir()
    shutil.copy2(tests_dir / 'task.json', case / 'task.json')
    shutil.copytree(tests_dir / 'oracle', case / 'oracle')
    shutil.copytree(docs_dir, case / 'workspace')
    if Path('/opt/world/ocr_sidecar.json').is_file():
        shutil.copy2('/opt/world/ocr_sidecar.json', case / 'ocr_sidecar.json')
    spec = json.loads((tests_dir / 'task.json').read_text(encoding='utf-8'))
    result = grade_full_xd_submission(
        task_dir=case,
        workspace_dir=case / 'workspace',
        deliverables_dir=sub_dir,
        view_id='view_a',
        world_state_path=world_state_p if world_state is not None else None,
        strict_v4=str(spec.get('world_version') or '').startswith('4'),
    )

try:
    verdict = json.loads((sub_dir / 'verdict.json').read_text(encoding='utf-8'))
except (OSError, ValueError):
    verdict = None
result = settle(result, verdict, world_state)
checks = result['verdict'].get('check_results') or {}
report(result['score'], answer_submitted=verdict is not None, checks=len(checks),
       checks_failed=[k for k, c in checks.items() if not c.get('passed')], **result)
PY
