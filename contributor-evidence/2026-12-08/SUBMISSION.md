# ANISE upstream submission pack

Pinned upstream base: `d677715f3827dddf07f6bf7c64a6c49b6c998621`. All three production branches descend from this base; the live upstream master matched it at this checkpoint. No qualification-only workflow changes are present in the production diffs. The following text follows the upstream PR template. Review the live CI links before marking ready; do not replace an outstanding result with a passing claim.

| Priority | Issue | Title | Production head | Open comparison | Copy-ready body |
| --- | --- | --- | --- | --- | --- |
| 1 | #282 | Support both IEEE DAF byte orders directly and via CLI | `8f71b3172cfb2204897fc0043a04a566bb243f1f` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/282-daf-byte-order?expand=1) | [Body](PR-282.md) |
| 2 | #398 | Update DER to 0.8.3 with wire-format compatibility regressions | `f1118f0b3f64150f611682dd63ac6e27864acab3` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/398-der-0.8?expand=1) | [Body](PR-398.md) |
| 3 | #892 | Add SANA orbit-relative frames and preserve legacy CCSDS tokens | `baa8d3dc2fc85e43d2a6df3fd5d0dc00d9568f3a` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/892-sana-frames?expand=1) | [Body](PR-892.md) |

## Submission

In each existing issue, indicate intent to contribute if not already assigned. Chris's direct invitation informs this ordering. Create separate draft PRs from the links above via your authenticated GitHub user. Copy the corresponding title and body, confirm the base is nyx-space/anise:master, then create the PR. Hold submission until the final qualification gates below are resolved or the maintainer/user explicitly accepts the declared infrastructure limits. The integration is installed on the fork but upstream PR creation returned HTTP 403; no upstream PR is claimed.

## Remaining verification boundaries

- [DER full Rust qualification including numerical validation](https://github.com/metalogiclabs/anise/actions/runs/47926164309): SUCCESS.
- [DAF final exact-source Rust and numerical validation](https://github.com/metalogiclabs/anise/actions/runs/47941100877): checks, lint, coverage, debug/release and embedded builds passed; no-default-features and numerical validation pending.
- [DAF final performance and native regressions](https://github.com/metalogiclabs/anise/actions/runs/47940650543): SUCCESS; upstream native loading performance preserved in measured cases.
- [DAF final s390x replay](https://github.com/metalogiclabs/anise/actions/runs/47940674901): SUCCESS.
- [Frame integrated Rust](https://github.com/metalogiclabs/anise/actions/runs/47934776310): check, lint, coverage and tests passed; numerical validation pending.
- [Exact-source Python wheel execution](https://github.com/metalogiclabs/anise/actions/runs/47941036607): Windows x86/x64 and Linux x86_64 verified for all three (DER Linux from its earlier local-wheel run); Intel macOS verified for all three. [ARM64](https://github.com/metalogiclabs/anise/actions/runs/47938434083): frames passed; DER selectively restarted and running; final DAF ARM64 selectively restarted and queued in artifact-only matrix. Earlier published-wheel pytest results are superseded.
- [Untouched upstream i686 control](https://github.com/metalogiclabs/anise/actions/runs/47937718143) reproduced the original CentOS 7 metadata failure before compilation; alternate mirrors and host-network retry also failed. No successful i686 wheel is claimed.
- [Debian i386 runtime attempt](https://github.com/metalogiclabs/anise/actions/runs/47943481812): failed before compilation due to package repository DNS.
- [Host-side i686 Rust execution](https://github.com/metalogiclabs/anise/actions/runs/47944760976): DER 10/10 and DAF 6/6 (each includes architecture guard); frames pending.
- [Original manylinux2014 i686 wheel audit](https://github.com/metalogiclabs/anise/actions/runs/47944863298) and [x86_64 wheel audit](https://github.com/metalogiclabs/anise/actions/runs/47945128984): pending; actual wheel packaging compatibility remains distinct from already-passing runtime regressions.
- Big-endian execution is QEMU-emulated, not physical hardware.

[Complete evidence and lineage](README.md).
