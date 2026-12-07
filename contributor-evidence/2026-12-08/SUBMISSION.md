# ANISE upstream submission pack

Pinned upstream base: `d677715f3827dddf07f6bf7c64a6c49b6c998621`. All three production branches descend from this base; the live upstream master matched it at this checkpoint. No qualification-only workflow changes are present in the production diffs. The following text follows the upstream PR template. Review the live CI links before marking ready; do not replace an outstanding result with a passing claim.

| Priority | Issue | Title | Production head | Open comparison | Copy-ready body |
| --- | --- | --- | --- | --- | --- |
| 1 | #282 | Support both IEEE DAF byte orders directly and via CLI | `0f3b8d475991eb647b2576ea9985a30558945bf8` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/282-daf-byte-order?expand=1) | [Body](PR-282.md) |
| 2 | #398 | Update DER to 0.8.3 with wire-format compatibility regressions | `f1118f0b3f64150f611682dd63ac6e27864acab3` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/398-der-0.8?expand=1) | [Body](PR-398.md) |
| 3 | #892 | Add SANA orbit-relative frames and preserve legacy CCSDS tokens | `baa8d3dc2fc85e43d2a6df3fd5d0dc00d9568f3a` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/892-sana-frames?expand=1) | [Body](PR-892.md) |

## Submission

In each existing issue, indicate intent to contribute if not already assigned. Chris's direct invitation informs this ordering. Create separate draft PRs from the links above via your authenticated GitHub user. Copy the corresponding title and body, confirm the base is nyx-space/anise:master, then create the PR. A draft is appropriate while the outstanding numerical/architecture checks are running. The integration is installed on the fork but upstream PR creation returned HTTP 403; no upstream PR is claimed.

## Remaining verification boundaries

- [DER numerical validation](https://github.com/metalogiclabs/anise/actions/runs/47926164309).
- [DAF numerical validation](https://github.com/metalogiclabs/anise/actions/runs/47935816561).
- [Frame full integrated Rust](https://github.com/metalogiclabs/anise/actions/runs/47934776310) and [Python](https://github.com/metalogiclabs/anise/actions/runs/47934776354).
- [Remaining platform matrix](https://github.com/metalogiclabs/anise/actions/runs/47938434083), pinned to final source heads, including macOS ARM64 and the original Linux i686 packaging configuration with a runner networking experiment. Do not claim i686 as qualified from a changed manylinux compatibility floor.
- [Untouched upstream i686 control](https://github.com/metalogiclabs/anise/actions/runs/47937718143) reproduced the same CentOS 7 metadata failure before compilation. Distinguish shared runner failure from source qualification. 
- Big-endian execution is QEMU-emulated, not physical hardware.

[Complete evidence and lineage](README.md).
