#!/bin/bash
set -euo pipefail
python3 -I - <<'PY'
import base64, json, shutil, subprocess, urllib.request
from pathlib import Path

sol = Path('/solution')
verdict = json.loads((sol / 'verdict.json').read_text(encoding='utf-8'))
docx_path = sol / 'action-memo.docx'
xlsx_path = sol / 'workpaper.xlsx'
actions_path = sol / 'actions.json'

def world_up() -> bool:
    try:
        with urllib.request.urlopen('http://127.0.0.1:8972/health', timeout=2) as r:
            return r.status == 200
    except Exception:
        return False

def tool_call(name: str, args: dict) -> dict:
    out = subprocess.check_output(
        ['/usr/local/bin/tool', 'call', name],
        input=json.dumps(args, ensure_ascii=False),
        text=True,
    )
    return json.loads(out)

if world_up():
    tool_call('world_info', {})
    for fname in sorted({c['file'] for c in verdict.get('citations', []) if isinstance(c, dict) and c.get('file')}):
        suf = Path(fname).suffix.lower()
        tname = 'mail_read' if suf == '.eml' else ('sheets_read' if suf in ('.csv', '.xlsx', '.xls') else 'documents_read')
        tool_call(tname, {'item_id': fname, 'offset': 0, 'limit': 5})
    for a in json.loads(actions_path.read_text(encoding='utf-8')) if actions_path.is_file() else []:
        done = tool_call(a['tool'], a['arguments'])
        assert done.get('ok') is True, f'Reference action failed: {done}'
    answer = {'verdict': verdict}
    if (sol / 'action-memo.md').is_file():
        answer['deliverable_markdown'] = (sol / 'action-memo.md').read_text(encoding='utf-8')
    if xlsx_path.is_file():
        answer['workpaper_xlsx_b64'] = base64.b64encode(xlsx_path.read_bytes()).decode('ascii')
    res = tool_call('submit_final', answer)
    assert res.get('ok') is True, f'Oracle submit_final failed: {res}'
else:
    out_dir = Path('/app/output')
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in (sol / 'verdict.json', docx_path, xlsx_path):
        if f.is_file():
            shutil.copy2(f, out_dir / f.name)
PY
