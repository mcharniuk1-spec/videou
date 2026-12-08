"""Shared helpers for round-3 shot repairs. Existing renderers are exec'd from source, never edited."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path

R3 = Path(__file__).resolve().parent
SRC = R3.parents[1]
ART = SRC.parent


def patch_dir(n, shot):
    out = SRC / 'patch' / n / shot
    out.mkdir(parents=True, exist_ok=True)
    return out


def load(path, swaps, name='patched'):
    source = path.read_text()
    for old, new in swaps:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    ns = {'__file__': str(path), '__name__': name}
    sys.path.insert(0, str(path.parent))
    exec(compile(source, str(path), 'exec'), ns)
    return ns
