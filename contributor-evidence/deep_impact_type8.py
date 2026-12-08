"""Deep Impact Type 8 comparison requested in ANISE PR #939."""
import json
import sys
from pathlib import Path

import numpy as np
import spiceypy as spice

root = Path("/tmp/deep-impact")
receipt = root / "receipt.json"
original = root / "original.bsp"
little = root / "little.bsp"
epochs = [173686107.0, 173728849.0, 173771592.0]
target, center, frame = -140, 1000093, 1

if sys.argv[1] == "reference":
    with original.open("rb") as f:
        assert f.read(96)[88:96] == b"BIG-IEEE"
    with little.open("rb") as f:
        assert f.read(96)[88:96] == b"LTL-IEEE"
    spice.furnsh(str(little))
    rows = []
    for et in epochs:
        _, segment = spice.spksfs(target, et, 256)[:2]
        _, descriptor = spice.dafus(segment, 2, 6)
        assert list(descriptor[:4]) == [target, center, frame, 8]
        expected, _ = spice.spkgeo(target, et, "J2000", center)
        rows.append({"et": et, "expected": expected.tolist()})
    spice.kclear()
    result = {"source": "di_finalenc_nav_v1.bsp", "target": target,
              "center": center, "frame": frame, "type": 8, "rows": rows,
              "status": "reference"}
else:
    from anise import Almanac
    from anise.astro import Frame
    from anise.time import Epoch

    result = json.loads(receipt.read_text())
    for path in (original, little):
        almanac = Almanac(str(path))
        for row in result["rows"]:
            orbit = almanac.translate_geometric(
                Frame(target, frame), Frame(center, frame),
                Epoch.from_et_seconds(row["et"]))
            observed = np.concatenate([orbit.radius_km(), orbit.velocity_km_s()])
            expected = np.array(row["expected"])
            error = np.abs(observed - expected)
            tolerance = 8 * np.finfo(float).eps * np.maximum(np.abs(expected), 1.0)
            row[path.stem] = {"observed": observed.tolist(), "abs_error": error.tolist(),
                              "pass": bool(np.all(error <= tolerance))}
    result["tolerance"] = "8 float64 eps * max(abs(reference), 1)"
    result["status"] = ("pass" if all(row[name]["pass"] for row in result["rows"]
                                      for name in ("original", "little")) else "fail")
receipt.write_text(json.dumps(result, indent=2) + "\n")
print(receipt.read_text(), flush=True)
assert result["status"] in ("reference", "pass")
