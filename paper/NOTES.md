# Notes before submitting to HardwareX

Questions for Hicham, to settle before the bench run or before submission.

1. **Hardware licence. Decided 2026-12-04:** the hardware design (wiring and build instructions in
   kit/README.md, and kit/BOM.csv) is licensed CERN-OHL-P-2.0 (LICENSE-HARDWARE.txt), the permissive
   open-hardware licence closest to MIT, as HardwareX requires an open hardware licence for designs.
   Firmware, software and other documentation stay MIT (LICENSE).
2. **Acceptance threshold. Decided 2026-12-04:** both figures apply, because they measure different
   things: bench MAPE ≤2.5% across the matrix and every portion within 5% of the reference.
   analysis.py reports both. The paper reports measured values whether or not they pass.
3. **Calibration point reused.** 1.413 and 12.88 mS/cm are both calibration points and two of the five
   test standards. Keep them (they show calibration fit), but do not count them as independent accuracy.
4. **Template.** HardwareX asks for its own manuscript template. manuscript.md follows the template's
   section order; move the text into the template at submission.
5. **Data deposit.** HardwareX encourages depositing data (for example Mendeley Data or Zenodo). Plan
   to deposit the three assembly CSVs and the reference-meter logs with the Zenodo release.
6. **Competing interest.** Confirm the wording of the competing-interest statement.
7. **Author identity.** An ORCID is needed for the CITATION.cff files and the submission.
