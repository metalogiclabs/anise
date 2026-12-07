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

## Hosted qualification follow-up

The three production PR branches now follow upstream test locations, and analysis-only frame tests are feature-gated. DAF conversion received a fixed-size slice Clippy correction. The current source heads and corresponding hosted qualification heads are:

| Issue | Source head | Qualification head | Rust run | Python run |
| --- | --- | --- | --- | --- |
| #398 | `f1118f0b3f64150f611682dd63ac6e27864acab3` | `cfdf7978c2d0187505fdb962d90a1928f1d6f2e3` | [Rust](https://github.com/metalogiclabs/anise/actions/runs/47930820502) | [Python](https://github.com/metalogiclabs/anise/actions/runs/47930820522) |
| #282 | `fb51bf29d565bc686a3fca8649288556c851e5ad` | `2c301ca001e056e108f476a17ab4fcb1edbd5d5e` | [Rust](https://github.com/metalogiclabs/anise/actions/runs/47930796997) | [Python](https://github.com/metalogiclabs/anise/actions/runs/47930797049) |
| #892 | `65b58464caeee1ec54766e072de5fff5ef243544` | `53462b75ef3dd32b8bb192d96bc790dea613376f` | [Rust](https://github.com/metalogiclabs/anise/actions/runs/47930828568) | [Python](https://github.com/metalogiclabs/anise/actions/runs/47930828484) |

GitHub comparisons in both directions show only workflow differences for #398 and #892. For #282 the branches diverged at the Clippy correction, but the affected source file has identical blob SHA `9806fe9122a6cf6501d8bf54a442c34672c895f8`; only workflow contents differ. The initial [DER Rust run](https://github.com/metalogiclabs/anise/actions/runs/47926164309) and [frames Rust run](https://github.com/metalogiclabs/anise/actions/runs/47926182801) passed Check, Lints and Coverage; release testing was still in progress when recorded.

All three initial Linux x86 Python wheel jobs failed while accessing the CentOS 7 Base package repository (Docker exit 1); other matrix jobs were cancelled by fail-fast. Qualification-only workflow commits select manylinux 2.28 (supported for x86_64 and i686), avoid a full package update, guard the existing libatomic symlink, and disable matrix fail-fast. This preserves the intended architecture matrix but changes the Linux wheel compatibility floor for the qualification runs. The original manylinux2014/glibc 2.17 build remains unqualified. No production PR workflow or packaging policy has changed.

The six replacement workflows were accepted and queued or running; the byte-order sdist job passed. No final success claimed. Full owner CI and actual big-endian host execution remain unverified.

GitHub connector settings already allow all actions; installed accounts are heathsanchez and metalogiclabs, not nyx-space. Upstream write requests returned HTTP 403. Upstream submission requires an authorized GitHub user route or upstream-owner authorization; no upstream PR has been confirmed.


## Final maintainer-fit follow-up

Production submission heads (still based on upstream `d677715f3827dddf07f6bf7c64a6c49b6c998621`):

| Issue | Source commit | Evidence |
| --- | --- | --- |
| #398 | [`f1118f0`](https://github.com/metalogiclabs/anise/commit/f1118f0b3f64150f611682dd63ac6e27864acab3) | [Rust](https://github.com/metalogiclabs/anise/actions/runs/47926164309): check, lint, coverage, complete test job passed; numerical validation in progress. [Replacement Python](https://github.com/metalogiclabs/anise/actions/runs/47930820522). |
| #282 | [`0f3b8d4`](https://github.com/metalogiclabs/anise/commit/0f3b8d475991eb647b2576ea9985a30558945bf8) | [s390x](https://github.com/metalogiclabs/anise/actions/runs/47934852595): SUCCESS; source `fb51bf2` differs from `0f3b8d4` only by the exact rustfmt whitespace change. [Rust](https://github.com/metalogiclabs/anise/actions/runs/47930796997), [Python](https://github.com/metalogiclabs/anise/actions/runs/47930797049). |
| #892 | [`66ab52b`](https://github.com/metalogiclabs/anise/commit/66ab52b7315d93efe6b4776780d7af0fc9463e64) | [Rust](https://github.com/metalogiclabs/anise/actions/runs/47934776310), [Python](https://github.com/metalogiclabs/anise/actions/runs/47934776354); qualification tree `7741f295a16681456ee57ef7688df13f55a9a551` differs only in the two workflow files. |

The frame follow-up preserves prior CCSDS writer tokens RTN and TNW, including the existing OPM RCN-to-RTN alias; the RCN and RIC state transformations are equivalent. New explicit frame names preserve rotating/inertial meaning. The tests now inspect emitted tokens and assert semantic equivalence after reading. Python type stubs expose the new members and constructor. These latest frame changes are candidates until exact-source CI completes.

### Big-endian execution — WARRANTED within declared boundary

[Hosted QEMU s390x run](https://github.com/metalogiclabs/anise/actions/runs/47934852595) completed successfully on qualification commit `b63944ac0dc50b257b8ae378a925f1e169d5ab04`. The only difference from the pinned production source `fb51bf29d565bc686a3fca8649288556c851e5ad` is the added workflow. The external harness ran the checked-in DAF tests against the unmodified production library with default features disabled. All five DAF regressions and an explicit big-endian execution guard passed (6/6). Both upstream SPK fixtures matched their LFS SHA-256. The actual ANISE CLI was compiled and executed on s390x, converted each fixture to the opposite byte order and back, and `cmp` and SHA-256 confirmed byte-identical round trips in both directions. This is emulated big-endian Linux, not physical hardware; it does not establish universal numerical validity for all SPK types.

### Remaining qualification

The earlier Rust byte-order lint job rejected one long line. Its exact formatting correction is `0f3b8d4`; the semantic source is unchanged. The manylinux 2.28 i686 job also failed before compilation, inside maturin-action's libatomic installation, because vault.almalinux.org could not resolve. The isolated [final gates run](https://github.com/metalogiclabs/anise/actions/runs/47935248421) verifies exact-source lint for #282 and #892 and attempts i686 wheel builds for all three heads using maintained manylinux 2.34. Neither alternative changes the production workflow or proves glibc 2.17 wheel compatibility. Results pending at this checkpoint. Do not promote the entire matrix to PASS until results are observed. No upstream PR was created; the GitHub integration still lacks external-repository write access.


## Submission gate reconciliation

Final frame source is `baa8d3dc2fc85e43d2a6df3fd5d0dc00d9568f3a` (adds Python declarations and OPM regression only). [Focused Rust and Python run](https://github.com/metalogiclabs/anise/actions/runs/47935721063) confirmed all 6 Rust regressions plus rustfmt/Clippy on this exact source. Python setup failed before extension build because the virtualenv pip did not support `install --group` invoked by maturin develop. The [Python-only replacement](https://github.com/metalogiclabs/anise/actions/runs/47937677041) upgrades pip, builds a wheel, installs it, and executes the unchanged checked-in OPM tests against that wheel.

DAF debug/release, embedded build and no-default-features build passed in [Rust qualification](https://github.com/metalogiclabs/anise/actions/runs/47930796997); the subsequent exact-source [lint check](https://github.com/metalogiclabs/anise/actions/runs/47935248421) passed after the whitespace-only rustfmt fix. Numerical validation has its own [exact-source run](https://github.com/metalogiclabs/anise/actions/runs/47935816561). DER numerical validation remains pending in [original Rust run](https://github.com/metalogiclabs/anise/actions/runs/47926164309).

All three manylinux 2.34 i686 jobs failed during maturin-action's libatomic installation (AlmaLinux AppStream metadata resolution), before compilation. An [unchanged upstream control](https://github.com/metalogiclabs/anise/actions/runs/47937718143) tests the original i686 setup at `d677715f3827dddf07f6bf7c64a6c49b6c998621`. Until that result, do not label the issue an established upstream-baseline failure. No Linux i686 wheel is claimed qualified. macOS arm64 is also incomplete. Qualification-only changes remain outside the proposed PRs.


## Submission readiness follow-up

[Exact-source Python frame wheel](https://github.com/metalogiclabs/anise/actions/runs/47937677041) completed SUCCESS: 5/5 tests passed, including the newly added compatibility case. [Unchanged upstream i686 control](https://github.com/metalogiclabs/anise/actions/runs/47937718143) reproduced the original CentOS 7 package metadata failure at vault.centos.org before any Rust compilation, establishing that the original failure is independent of the three patches within the hosted runner environment. The final production commits remain independent and descend from the current upstream master. A [targeted platform-remainder matrix](https://github.com/metalogiclabs/anise/actions/runs/47938434083) pins each exact production SHA for macOS ARM64 wheel execution and original Linux i686 packaging with host-network access; results are pending. No production packaging or CI policy is changed. The [submission pack](SUBMISSION.md) contains all three review-ready draft bodies in the upstream template, evidence links, and outstanding verification boundaries.
The original-ABI host-network retry also failed for all three exact submission heads at the same `vault.centos.org` metadata resolution step before Rust compilation ([platform remainder](https://github.com/metalogiclabs/anise/actions/runs/47938434083)). Together with the untouched upstream control, this supports classifying the original i686 result as infrastructure-blocked; it does not establish a working i686 wheel. macOS ARM64 remains queued. No further source changes are justified by this failure. Keep the original CI and packaging contract intact for owner review.
