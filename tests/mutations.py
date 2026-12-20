"""Require a concrete witness for each deliberate bug in a temporary copy."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import z3

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'proof'))
from verify import obligations

source = (root / 'usage/src/lib.rt').read_text()
header, body = source.split('\n{\n')
bugs = [
    ('admission', 'stream == 0 || ', ''),
    ('admission', 'source != stream || ', ''),
    ('finality', 'sealed != 0 || ', ''),
    ('admission', 'finish > 1', 'finish > 2'),
    ('replay', 'seq > last', 'seq >= last'),
    ('missing_return_or_overflow', 'reading >= total', 'reading <= total'),
    ('history_step', 'reading - total', 'reading'),
    ('commit', 'reading, finish,', 'reading, 0,'),
    ('rejection', 'last, total, sealed,', 'last, total, 0,'),
]
with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    Path('usage/src').mkdir(parents=True)
    for prop, old, new in bugs:
        if body.count(old) != 1:
            raise RuntimeError(old)
        Path('usage/src/lib.rt').write_text(header + "\n{\n" + body.replace(old, new, 1))
        subprocess.run([root / 'compile.sh'], check=True)
        s = z3.Solver()
        s.add(obligations()[prop])
        if s.check() != z3.sat:
            raise RuntimeError(f'No counterexample for {prop} after changing {old}')
        print('Detected', prop, old.strip(), '=>', new.strip() or '[removed]')
    os.chdir(root)
