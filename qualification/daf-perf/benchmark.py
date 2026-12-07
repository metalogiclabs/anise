import hashlib, json, pathlib, random, statistics, subprocess, zlib, sys

root = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
out.mkdir(exist_ok=True, parents=True)
rng = random.Random(282)
assert sys.byteorder == "little"
print("Host:", subprocess.check_output(["uname", "-a"], text=True).strip(), flush=True)
raw = []
fixtures = []
for name in ["de440s", "de440"]:
    native = root / f"{name}.bsp"
    foreign = root / f"{name}.big.bsp"
    subprocess.run([root / "post", "convert", native, foreign], check=True)
    subprocess.run([root / "post", "equivalence", native, foreign], check=True)
    n = native.read_bytes()
    f = foreign.read_bytes()
    assert n[88:96] == b"LTL-IEEE" and f[88:96] == b"BIG-IEEE"
    assert len(n) == len(f)
    checksums = {"native": zlib.crc32(n), "foreign": zlib.crc32(f)}
    fixtures.append({"name": name, "bytes": len(n), "native_sha256": hashlib.sha256(n).hexdigest(), "foreign_sha256": hashlib.sha256(f).hexdigest()})
    del n, f
    cases = [(variant, "native", mode) for variant in ("base", "pre", "post") for mode in ("parse", "checked", "load", "load-checked")]
    cases += [(variant, "foreign", mode) for variant in ("pre", "post") for mode in ("parse", "checked", "load", "load-checked")]
    for rep in range(8):
        rng.shuffle(cases)
        for variant, order, mode in cases:
            source = native if order == "native" else foreign
            # Separate process per observation; internal monotonic duration
            # excludes preparation of checksum and parse-only input buffer.
            result = subprocess.run(
                ["/usr/bin/time", "-f", "%M", str(root / variant), mode, str(source), str(checksums[order])],
                check=True, capture_output=True, text=True,
            )
            measurement = json.loads(result.stdout.strip())
            row = dict(fixture=name, revision=variant, order=order, mode=mode, repetition=rep, peak_rss_kib=int(result.stderr.strip().splitlines()[-1]), **measurement)
            raw.append(row)
        print(f"{name}: completed repetition {rep}", flush=True)
summary = []
for fixture in fixtures:
    name = fixture["name"]
    keys = sorted({(r["revision"], r["order"], r["mode"]) for r in raw if r["fixture"] == name})
    for variant, order, mode in keys:
        rows = [r for r in raw if r["fixture"] == name and (r["revision"], r["order"], r["mode"]) == (variant, order, mode) and r["repetition"] != 0]
        ms = [r["elapsed_ns"] / 1e6 for r in rows]
        rss = [r["peak_rss_kib"] / 1024 for r in rows]
        summary.append(dict(fixture=name, revision=variant, order=order, mode=mode, n=len(rows), median_ms=statistics.median(ms), min_ms=min(ms), max_ms=max(ms), median_peak_rss_mib=statistics.median(rss)))
report = dict(fixtures=fixtures, observations=raw, summary=summary)
(out / "benchmark.json").write_text(json.dumps(report, indent=2) + "\n")
for row in summary:
    print(json.dumps(row), flush=True)
