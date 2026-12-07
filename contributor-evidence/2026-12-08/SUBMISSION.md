# ANISE upstream submission pack — final review

Pinned upstream base: `d677715f3827dddf07f6bf7c64a6c49b6c998621`. Live upstream master matches this base at final review. All three production branches are ahead of it, with no qualification workflow changes in their diffs. The bodies follow the upstream PR template.

| Order | Issue | Title | Production head | Upstream PR form | Copy-ready body |
| --- | --- | --- | --- | --- | --- |
| 1 | #282 | Support both IEEE DAF byte orders directly and via CLI | `8f71b3172cfb2204897fc0043a04a566bb243f1f` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/282-daf-byte-order?expand=1) | [Body](PR-282.md) |
| 2 | #398 | Update DER to 0.8.3 with wire-format compatibility tests | `f1118f0b3f64150f611682dd63ac6e27864acab3` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/398-der-0.8?expand=1) | [Body](PR-398.md) |
| 3 | #892 | Add SANA orbit-relative frames and preserve legacy CCSDS tokens | `baa8d3dc2fc85e43d2a6df3fd5d0dc00d9568f3a` | [Open](https://github.com/nyx-space/anise/compare/master...metalogiclabs:anise:fix/892-sana-frames?expand=1) | [Body](PR-892.md) |

## Submission

Use the authenticated GitHub user to open three separate PRs, in the order above. Check that the base is nyx-space/anise:master, paste the exact title and corresponding body, and review the diff before creating. If the contribution is not already assigned, indicate intent on its existing issue per the upstream guidelines. No upstream PR has been created by the connector (external-repository write access returned HTTP 403).

## Final evidence

| Gate | DER #398 | DAF #282 | Frames #892 |
| --- | --- | --- | --- |
| Full Rust / SPICE validation | [PASS](https://github.com/metalogiclabs/anise/actions/runs/47926164309) | [PASS](https://github.com/metalogiclabs/anise/actions/runs/47941100877) | [PASS](https://github.com/metalogiclabs/anise/actions/runs/47934776310) |
| Windows x86/x64 and Intel macOS | PASS | PASS | PASS |
| Linux x86_64 Python | PASS | PASS | PASS |
| macOS ARM64 Python | PASS | Pre-checksum revision PASS; final cancelled | PASS |
| i686 Rust regression execution (including architecture guard) | 10/10 | 6/6 | 7/7 |
| manylinux2014 CPython 3.12 i686 and x86_64 wheel audit | PASS | PASS | PASS |
| Direct Python execution of audited i686 wheel | UNKNOWN | UNKNOWN | UNKNOWN |
| QEMU s390x + actual CLI round trips | — | PASS | — |
| Large-file native performance | — | PASS within measured cases | — |

Evidence links: [local-wheel matrix](https://github.com/metalogiclabs/anise/actions/runs/47941036607), [ARM64](https://github.com/metalogiclabs/anise/actions/runs/47938434083), [DER Linux](https://github.com/metalogiclabs/anise/actions/runs/47930820522), [i686 Rust](https://github.com/metalogiclabs/anise/actions/runs/47944760976), [i686 ABI](https://github.com/metalogiclabs/anise/actions/runs/47944863298), [x86_64 ABI](https://github.com/metalogiclabs/anise/actions/runs/47945128984), [DAF s390x](https://github.com/metalogiclabs/anise/actions/runs/47940674901), [DAF benchmark](https://github.com/metalogiclabs/anise/actions/runs/47940650543).

Ready for review with the declared limits, not an unconditional claim of universal platform coverage. Original i686 container package setup failure was reproduced on unmodified upstream. Separate successful builds preserve the original glibc 2.17 compatibility floor for the audited CPython 3.12 wheels. No physical big-endian host, full i686 Python runtime, or final-revision DAF ARM64 result is claimed. The user requested the polished submission links after these limitations were disclosed.

[Complete evidence and historical lineage](README.md).
