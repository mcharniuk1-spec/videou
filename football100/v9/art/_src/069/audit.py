"""Audit exact canonical input names and distinct file hashes for video 069."""
import hashlib
import json
from pathlib import Path

src=Path(__file__).parent
canon=src.parents[1]/'069'
plan=json.loads((src.parents[2]/'plan.json').read_text())['069']
shots=[sh for scene in plan['scenes'] for sh in scene['shots']]
seen={}
rows=[]
for sh in shots:
    d=canon/sh['id']
    expected=[f'f{i:04}.png' for i in range(1,sh['frames']+1)]
    found=sorted(p.name for p in d.iterdir() if p.is_file())
    if found != expected:
        raise ValueError(f'{sh["id"]}: planned filename set mismatch')
    for f in expected:
        p=d/f
        with p.open('rb') as stream:
            digest=hashlib.file_digest(stream,'sha256').hexdigest()
        if digest in seen:
            raise ValueError(f'duplicate {p.relative_to(canon)} and {seen[digest]}')
        seen[digest]=p.relative_to(canon)
        rows.append(f'{digest}  {p.relative_to(canon)}')
    print(f'{sh["id"]}: {len(expected)} exact distinct files',flush=True)
assert len(shots)==22 and len(rows)==len(seen)==948
(src/'hash-audit.txt').write_text('\n'.join(rows)+'\n')
print(f'{len(shots)} shots, {len(rows)} exact names, {len(seen)} unique SHA-256 values',flush=True)
