# Notes before submitting to HardwareX

Questions for Hicham, to settle before the bench run or before submission.

1. **Hardware licence.** The HardwareX guide for authors (checked 2026-12-04) states that all designs
   must be submitted under an open hardware licence. The repository is MIT, which covers the
   firmware, software and documentation. The wiring and build design would usually also carry an
   open-hardware licence such as CERN-OHL-P-2.0 (permissive, closest to MIT). Decide whether to add
   one for the hardware design files; the Specifications table says "to confirm" until then.
2. **Acceptance threshold.** The kit README proposes ≤5% error on every portion; the validation page
   proposes bench MAPE ≤2.5%. Pick one before collecting data. The paper reports measured values
   either way.
3. **Calibration point reused.** 12.88 mS/cm is both the low calibration point and one of the five
   test standards. Keep it (it shows calibration fit), but do not count it as independent accuracy.
4. **Template.** HardwareX asks for its own manuscript template. manuscript.md follows the template's
   section order; move the text into the template at submission.
5. **Data deposit.** HardwareX encourages depositing data (for example Mendeley Data or Zenodo). Plan
   to deposit the three assembly CSVs and the reference-meter logs with the Zenodo release.
6. **Competing interest.** Confirm the wording of the competing-interest statement.
7. **Author identity.** An ORCID is needed for the CITATION.cff files and the submission.
