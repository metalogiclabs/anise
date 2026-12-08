"""Diagnostic only: separate time representation from DAF byte order."""
import json
from pathlib import Path

import numpy as np
import spiceypy as spice
from anise import Almanac
from anise.astro import Frame
from anise.time import Epoch

root = Path("/tmp/deep-impact")
receipt = root / "receipt.json"
reference = json.loads(receipt.read_text())
target, center, frame = (reference[k] for k in ("target", "center", "frame"))
original = Almanac(str(root / "original.bsp"))
native = Almanac(str(root / "little.bsp"))
spice.furnsh(str(root / "little.bsp"))
rows = []
for row in reference["rows"]:
    et = row["et"]
    epoch = Epoch.from_et_seconds(et)
    returned_et = epoch.to_et_seconds()
    handle, segment = spice.spksfs(target, et, 256)[:2]
    _, descriptor = spice.dafus(segment, 2, 6)
    assert list(descriptor[:4]) == [target, center, frame, 8]
    first_et, step, degree, count = spice.dafgda(handle, int(descriptor[-1]) - 3, int(descriptor[-1]))
    roundtrip_first_et = Epoch.from_et_seconds(float(first_et)).to_et_seconds()
    effective_et = returned_et - (roundtrip_first_et - first_et)
    expected, _ = spice.spkgeo(target, et, "J2000", center)
    shifted, _ = spice.spkgeo(target, returned_et, "J2000", center)
    effective, _ = spice.spkgeo(target, effective_et, "J2000", center)
    def state(almanac):
        orbit = almanac.translate_geometric(Frame(target, frame), Frame(center, frame), epoch)
        return np.concatenate([orbit.radius_km(), orbit.velocity_km_s()])
    observed = state(native)
    delta = observed - expected
    velocity = expected[3:]
    inferred = np.dot(delta[:3], velocity) / np.dot(velocity, velocity)
    rows.append({
        "requested_et": et, "roundtrip_et": returned_et, "query_roundtrip_delta_s": returned_et - et,
        "first_et": first_et, "first_et_roundtrip": roundtrip_first_et,
        "first_et_roundtrip_delta_s": roundtrip_first_et - first_et,
        "step": step, "degree": degree, "count": count,
        "inferred_delta_s": inferred,
        "position_error_mm": float(np.linalg.norm(delta[:3]) * 1e6),
        "transverse_error_mm": float(np.linalg.norm(delta[:3] - inferred * velocity) * 1e6),
        "position_error_at_roundtrip_mm": float(np.linalg.norm((observed-shifted)[:3]) * 1e6),
        "position_error_at_effective_et_mm": float(np.linalg.norm((observed-effective)[:3]) * 1e6),
        "native_foreign_exact": bool(np.array_equal(observed, state(original))),
        "state": observed.tolist(),
        "reference": expected.tolist(),
        "reference_at_roundtrip": shifted.tolist(),
        "reference_at_effective_et": effective.tolist()
    })
spice.kclear()
receipt.write_text(json.dumps({"status": "diagnostic", "rows": rows}, indent=2) + "\n")
print(receipt.read_text(), flush=True)
assert all(r["native_foreign_exact"] for r in rows)
