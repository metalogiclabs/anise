"""Separate the raw DAF interval from duration quantization on a real Type 8 segment."""
import json
from pathlib import Path

import numpy as np
import spiceypy as spice
from anise.time import Duration, Epoch
from anise import Almanac
from anise.astro import Frame

root = Path("/tmp/deep-impact")
receipt = root / "receipt.json"
reference = json.loads(receipt.read_text())
target, center, frame = (reference[k] for k in ("target", "center", "frame"))
almanac = Almanac(str(root / "little.bsp"))
spice.furnsh(str(root / "little.bsp"))

def neville(xs, ys, x):
    # Same arithmetic recurrence as ANISE lagrange_eval.
    work = list(map(float, ys))
    for j in range(1, len(xs)):
        for i in range(len(xs) - j):
            xi, xij = xs[i], xs[i+j]
            work[i] = ((x - xij) * work[i] + (xi - x) * work[i+1]) / (xi - xij)
    return work[0]

rows = []
for row in reference["rows"]:
    et = row["et"]
    handle, segment = spice.spksfs(target, et, 256)[:2]
    _, descriptor = spice.dafus(segment, 2, 6)
    assert list(descriptor[:4]) == [target, center, frame, 8]
    raw = spice.dafgda(handle, int(descriptor[-2]), int(descriptor[-1]))
    first, step, degree, count = map(float, raw[-4:])
    degree, count = int(degree), int(count)
    assert len(raw[:-4]) == count * 6
    values = raw[:-4].reshape(count, 6)
    qstep = Duration.from_seconds(step).to_seconds()
    expected, _ = spice.spkgeo(target, et, "J2000", center)
    orbit = almanac.translate_geometric(Frame(target, frame), Frame(center, frame), Epoch.from_et_seconds(et))
    native = np.concatenate([orbit.radius_km(), orbit.velocity_km_s()])
    def window(h):
        return max(0, min(count - degree - 1, int(np.floor((et-first)/h)) - degree//2))
    def evaluate(h, mode):
        start = window(h)
        ii = range(start, start + degree + 1)
        data = values[start:start + degree + 1]
        if mode == "absolute":
            xs = [first + i*h for i in ii]
            return np.array([neville(xs, data[:, k], et) for k in range(6)])
        if mode == "relative":
            xs = [float(i) for i in range(degree + 1)]
            x = (et - (first + start*h)) / h
            return np.array([neville(xs, data[:, k], x) for k in range(6)])
        return np.array([spice.lgresp(degree+1, first+start*h, h, data[:,k].copy(), et) for k in range(6)])
    variants = {"native": native, "quantized_absolute": evaluate(qstep, "absolute"),
                "raw_absolute": evaluate(step, "absolute"), "raw_relative": evaluate(step, "relative"),
                "spice_equal_step": evaluate(step, "spice")}
    tol = 8*np.finfo(float).eps*np.maximum(np.abs(expected),1.0)
    rows.append({"et": et, "raw_step_s": step, "duration_step_s": qstep,
                 "step_difference_ns": (step-qstep)*1e9,
                 "quantized_matches_native": bool(np.array_equal(variants["quantized_absolute"], native)),
                 "predicted_shift_s": (et-first)/step*(step-qstep),
                 "variants": {k: {"max_pos_error_mm": float(np.max(np.abs(v[:3]-expected[:3]))*1e6),
                                  "max_vel_error_km_s": float(np.max(np.abs(v[3:]-expected[3:]))),
                                  "within_bound": bool(np.all(np.abs(v-expected)<=tol))} for k,v in variants.items()}})
spice.kclear()
result = {"status":"diagnostic","rows":rows}
receipt.write_text(json.dumps(result, indent=2)+"\n")
print(receipt.read_text(),flush=True)
assert all(row["raw_step_s"] != row["duration_step_s"] for row in rows)
