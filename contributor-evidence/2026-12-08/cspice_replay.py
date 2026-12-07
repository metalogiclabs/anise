"""Usage: python cspice_replay.py /path/to/anise-cli /path/to/upstream/data"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import numpy as np
import spiceypy as spice

binary, data = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
fixtures = [
    ('gmat-hermite.bsp', 'big', 'be0e3585440d70fbba44dbba6ef6fff7fa50d3f16b007fe9edf26f4ed92191c3'),
    ('gmat-hermite-big-endian.bsp', 'little', '3db0d55ec61c9fb7e4beb0834f3e1b78a390628d45e6cee59f23827d19edeaaa'),
]

def replay(path):
    spice.kclear()
    handle = spice.dafopr(str(path))
    spice.dafbfs(handle)
    assert spice.daffna()
    doubles, integers = spice.dafus(spice.dafgs(), 2, 6)
    spice.dafcls(handle)
    spice.furnsh(str(path))
    states = [spice.spkgeo(int(integers[0]), float(epoch), 'J2000', int(integers[1]))[0]
              for epoch in np.linspace(doubles[0], doubles[1], 17)]
    spice.kclear()
    return np.array(states)

results = []
with tempfile.TemporaryDirectory() as directory:
    for name, order, expected_hash in fixtures:
        source, target = data/name, Path(directory)/name
        assert hashlib.sha256(source.read_bytes()).hexdigest() == expected_hash
        subprocess.run([str(binary), 'convert-daf', str(source), str(target), order], check=True)
        before, after = replay(source), replay(target)
        assert before.tobytes() == after.tobytes()
        results.append({'fixture': name, 'target_order': order, 'epochs': 17,
                        'components_per_state': 6, 'bit_identical': True,
                        'source_sha256': expected_hash})
print(json.dumps({'spiceypy': spice.__version__, 'cspice': spice.tkvrsn('TOOLKIT'),
                  'results': results}, indent=2))
