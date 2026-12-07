# ANISE maintenance delivery — 8 December 2026

Three independent changes based on upstream `d677715f3827dddf07f6bf7c64a6c49b6c998621`:

| Issue | Branch | Tested source commit |
| --- | --- | --- |
| #398 | fix/398-der-0.8 | 83acafad59b2923e2638e536d856aba7c61c4c8c |
| #892 | fix/892-sana-frames | f083cf725dfee8a47dbcd850d8350d20e5379665 |
| #282 | fix/282-daf-byte-order | 75a7ce1bfccd51190e0d8ba3973055b7048d15d8 |

## Verification boundary

21 targeted integration tests passed (DER: 9; frames: 6; byte order: 5; CLI: 1).
The checked-in tests were executed against the unchanged production crate sources through the three accompanying external Cargo manifests. This bypasses unrelated upstream dev-dependencies, notably CSPICE/Polars; it is not the full upstream test graph. Place the manifests in sibling directories alongside checkouts named `anise`, `anise-frames`, and `anise-endian`, matching their recorded paths. Cargo can run each named test directly using `--manifest-path`.

DER tests decode and re-encode hardcoded bytes produced before the dependency upgrade, and reject truncation/trailing bytes. Frame tests check independent analytical axes, handedness, transport terms, covariance round trips, singularities and OEM/OPM I/O. Byte-order tests independently encode both architectures, exercise linked summaries and binary PCK/SPK, preserve floating-point bit patterns and reject malformed containers. CLI tests exercise round trips and overwrite/invalid-input behavior.

Additional successful checks:
- DER: `cargo clippy -p anise --features python -- -D warnings`.
- Frames: `cargo check -j 1 -p anise --features python --lib`.
- All branches: `cargo fmt --all --check` and `git diff --check`.
- Uploaded Git trees were compared with the local staged trees and matched exactly.

Resource-limited attempts retained here: the native DER library-test build and frames Python clippy build were killed with SIGKILL. The later Python-enabled frame library check passed. Full workspace tests, upstream CI, and execution on an actual big-endian host remain unverified. Existing Cargo manifest warnings are retained in the logs.

## Independent CSPICE replay

The CLI converted the upstream little-endian Hermite fixture to big-endian and the upstream big-endian fixture to little-endian. CSPICE via SpiceyPy loaded each original and converted file independently; all six state components were bit-identical at 17 evenly spaced epochs across each segment's coverage in each direction (34 comparisons total). This verifies interoperability on this little-endian host, not all SPK segment types or a big-endian host.

Source fixture SHA-256 values were checked against upstream Git LFS pointers:
- gmat-hermite.bsp: be0e3585440d70fbba44dbba6ef6fff7fa50d3f16b007fe9edf26f4ed92191c3
- gmat-hermite-big-endian.bsp: 3db0d55ec61c9fb7e4beb0834f3e1b78a390628d45e6cee59f23827d19edeaaa

Fetch the actual Git LFS files before running tests. External harnesses use `ANISE_DAF_TEST_DATA_DIR` to locate them.

## Delivery residual

The code is committed on the fork. An upstream PR creation attempt returned HTTP 403, “Resource not accessible by integration”; the signed-in browser fallback repeatedly crashed/timed out. No upstream PR creation was confirmed. No payment request or outreach was sent.

Changes were implemented and checked with Codex. This evidence branch is separate from the three proposed upstream changes.
