## v0.3.0

Released 28 December 2026 by Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech. Changes since v0.2.0:

- Enclosure and probe holder, CAD revision 3, with new STL files and a parts check (CAD only, not printed or fit-checked)
- Open Know-How manifest (okh.toml), REUSE licence metadata, security, contributing and AI-use notes

- One test rule for every check: three fresh portions, ten repeat readings in each, each portion's mean within 5% of the reference meter. Written out and justified in kit/bench_protocol.md; kit/kit_check.py scores a check
- Bench protocol moved from paper/ to kit/, so it is in the kit download
- Clock: Raspberry Pi 5 RTC battery in the parts list; the logger refuses to log when the clock reads earlier than 2026
- Auto-restart: kit/service/ installs a systemd service (start at boot, Restart=on-failure); logger gains --output-dir and --count
- Parts list: every price now from a US supplier in US dollars (checked 2026-12-17); the check standard and supplies are itemised and priced

Clock and service are not yet tried on hardware. No accuracy results are included.

## Earlier releases

# SalinityEye v0.2.0

Released 17 December 2026 by Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech.

- 3D-printable enclosure and probe holder: OpenSCAD source and STL (CAD only, not printed or fit-checked)
- List of open and third-party parts in the README
- Licences: MIT (software), CERN-OHL-P-2.0 (hardware), CC BY 4.0 (documentation)
- Virtual build: firmware emulator and bench Monte Carlo on synthetic values
- The kit documents the Raspberry Pi build only; the Jetson option is removed
- Prices in US dollars; bench acceptance criteria and paper draft revised

Research prototype: not yet built or bench-tested. No accuracy results are included.

# SalinityEye v0.1.0

Released 4 December 2026 by Hicham Haddad (ORCID 0009-0006-3958-1190), Oasis Agritech.

First archived release: firmware, logger, kit documentation, citation metadata (CITATION.cff) and the HardwareX manuscript draft with bench protocol and analysis. Physical bench validation is still pending; no accuracy results are included.

## Citing this release

Use the metadata in [CITATION.cff](CITATION.cff). DOI listed there: 10.5281/zenodo.24847210 (confirm it resolves on Zenodo before citing).

## Status

Research prototype. No field or bench validation results are included in this release.
