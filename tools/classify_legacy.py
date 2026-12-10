"""Read-only static evidence for the seven selected projects; no network/build/device I/O.
Run from any directory: python tools/classify_legacy.py
Results: output/legacy/audit.json. Catalog labels are recorded, not trusted as verdicts.
"""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    'zen': ('zen-1', 'v1.2'),
    'fart': ('Fart-Machine-One', 'V1.1.0'),
    'cs1': ('CS-1', None),
    'golana': ('Golana', 'golana-v1.3'),
    'orbit': ('orbit', 'v1.0.1B'),
    'minitone': ('Mini-Tone', 'minitone-1.0.5'),
    'maku': ('maku', 'maku-v1.0'),
}
PATTERN = r'856014|[bB]36014|FL_JEDEC_OK|ldr_flash_known'

def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args],
                                   encoding='utf-8', errors='replace').strip()

def audit():
    catalog = json.loads((ROOT/'research/catalog.json').read_text(encoding='utf-8'))
    selected = {x['id']: x for x in catalog['firmwares'] if x['id'] in PROJECTS}
    rows = []
    for key, (directory, tag) in PROJECTS.items():
        repo = ROOT/'upstream'/directory
        row = dict(id=key, repo=directory, head=git(repo, 'rev-parse', 'HEAD'),
                   catalog=selected[key], refs={})
        for ref in dict.fromkeys(['HEAD'] + ([tag] if tag else [])):
            hits = []
            proc = subprocess.run(['git', '-C', str(repo), 'grep', '-n', '-I', '-E',
                                   PATTERN, ref, '--', 'firmware', 'tools/fm1_rescue.py'],
                                  capture_output=True, encoding='utf-8', errors='replace')
            if proc.returncode not in (0, 1):
                raise RuntimeError(proc.stderr)
            for hit in proc.stdout.splitlines():
                _, name, n, line = hit.split(':', 3)
                if name.endswith(('.c', '.h')) or name == 'tools/fm1_rescue.py':
                    hits.append(dict(file=name, line=int(n), text=line.strip()))
            row['refs'][ref] = dict(commit=git(repo, 'rev-parse', ref+'^{commit}'), hits=hits)
        binaries = []
        for name in git(repo, 'ls-files').splitlines():
            path = repo/name
            if path.suffix.lower() not in ('.fwsc', '.bin', '.elf', '.zip') or not path.is_file():
                continue
            raw = path.read_bytes()
            binaries.append(dict(file=name, size=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                                 last_commit=git(repo, 'log', '-1', '--format=%H', '--', name)))
        row['local_binaries'] = binaries
        header = git(repo, 'show', 'HEAD:firmware/hal/fm1_flash.h')
        start = header.index('{', header.index('fl_jedec_ram(void)'))
        end, depth = start+1, 1
        while depth:
            depth += (header[end] == '{') - (header[end] == '}')
            end += 1
        body = header[start:end]
        normalized = re.sub(r'/\*.*?\*/|//[^\n]*', '', body, flags=re.S)
        normalized = re.sub(r'\s+', '', normalized)
        row['jedec_reader'] = dict(body=body, normalized_body_sha256=
                                  hashlib.sha256(normalized.encode()).hexdigest())
        row['licensing_text'] = git(repo, 'show', 'HEAD:LICENSING.md').splitlines()[:8]
        row['build_entrypoints'] = [p for p in ('build.sh', 'tools/build.py') if (repo/p).exists()]
        rows.append(row)
    out = ROOT/'output/legacy'
    out.mkdir(parents=True, exist_ok=True)
    (out/'audit.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    for r in rows:
        print(r['id'], r['head'][:12],
              {ref: len(x['hits']) for ref, x in r['refs'].items()},
              'local binaries', len(r['local_binaries']))

if __name__ == '__main__':
    audit()
