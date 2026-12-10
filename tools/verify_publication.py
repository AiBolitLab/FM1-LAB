"""Verify shipped content only: no CPU tests, external inputs, network or devices."""
import ast, hashlib, json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
rows = json.loads((root/'RIGHTS.json').read_text(encoding='utf-8'))
expected = {r['path'] for r in rows} | {'RIGHTS.json', 'SHA256SUMS.txt'}
actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '.git' not in p.relative_to(root).parts and '__pycache__' not in p.parts}
assert actual == expected, (sorted(actual-expected), sorted(expected-actual))
for row in rows:
    p = root/row['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest() == row['sha256'], row['path']
    assert row['license'] and row['provenance']
    if p.suffix == '.py': ast.parse(p.read_text(encoding='utf-8'))
    if p.suffix == '.json': json.loads(p.read_text(encoding='utf-8'))
for line in (root/'SHA256SUMS.txt').read_text().splitlines():
    want, rel = line.split('  ',1)
    assert hashlib.sha256((root/rel).read_bytes()).hexdigest() == want, rel
print(f'OK: {len(expected)} shipped files; hashes, rights coverage and Python/JSON syntax. No firmware tests run.')
