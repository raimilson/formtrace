# Engineering document review

Run `formtrace-demo-v1` · mode **meko** · 12 decisions.

Shared context changed 1 verdict relative to the process check alone.

A release verdict applies to this synthetic document review. Manufacturing approval requires its own review.

Audit digest `cae1fa13dd38c721cc6f6f180b4fa25bf4d0b0a868b61c4957e9d514e39ea853`.

| Case | Revision | BOM | Process only | Final |
| --- | --- | --- | --- | --- |
| SYW-01 | C | release | release | release |
| SYW-02 | F | correct | human_review | human_review |
| SYW-03 | B | release | correct | correct |
| SYW-04 | D | release | release | release |
| SYW-05 | E | release | correct | correct |
| SYW-06 | B | human_review | human_review | human_review |
| SYW-07 | G | correct | correct | correct |
| SYW-08 | H | release | release | release |
| SYW-09 | B | release | correct | correct |
| SYW-10 | D | correct | human_review | human_review |
| SYW-11 | C | release | correct | correct |
| SYW-12 | F | correct | release | correct |

### SYW-01 · Sensor flag flat pattern

Document revision **C**. Final verdict **release**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-SF27-BOM/C item 20 part_number=SYN-SF27; SYN-SF27-DWG/C §2 part_number=SYN-SF27.
  - SYN-SF27-BOM/C item 20 part_revision=C; SYN-SF27-DWG/C §2 part_revision=C.
  - SYN-SF27-BOM/C item 20 material=SYN-ST1; SYN-SF27-DWG/C §2 material=SYN-ST1.
  - SYN-SF27-BOM/C item 20 stock_thickness_mm=1.35; SYN-SF27-DWG/C §2 stock_thickness_mm=1.35.
  - SYN-SF27-RT/C op 30 part_number=SYN-SF27; SYN-SF27-DWG/C §2 part_number=SYN-SF27.
  - SYN-SF27-RT/C op 30 part_revision=C; SYN-SF27-DWG/C §2 part_revision=C.
  - SYN-SF27-RT/C op 30 material=SYN-ST1; SYN-SF27-DWG/C §2 material=SYN-ST1.
  - SYN-SF27-RT/C op 30 stock_thickness_mm=1.35; SYN-SF27-DWG/C §2 stock_thickness_mm=1.35.
- Process verifier · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-SF27-PKT/C feature review against SYN-BEND-2: Single bend, tangent straight lengths and setup-specific synthetic coupon. Turn is the rotation from flat.
  - Context reference for method only: https://help.autodesk.com/cloudhelp/ENU/Fusion-Sheet-Metal/files/SM-RULES-REF.htm
  - Coupon CUP-73/C row 8 provides K=0.36; neutral arc = radians(73 deg) × (1.85 mm + K × 1.35 mm) = 2.976 mm.
  - Tangent straights 27.8 + 14.6 mm plus neutral arc = 45.376 mm; declared 45.380 mm; difference 0.004 mm vs. allowed 0.120 mm.
- Shared context · wrote `c6604163-90c1-4fbf-b084-94a759ff9caa`, retrieved `c6604163-90c1-4fbf-b084-94a759ff9caa`.
- Decision · Process check returned release; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-02 · Guard return flange reissued with outside dimensions

Document revision **F**. Final verdict **human_review**.

- BOM reviewer · **correct**. Reconcile the listed BOM or route fields with the controlled drawing and repeat review.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-GR64-BOM/F item 20 part_number=SYN-GR64; SYN-GR64-DWG/F §2 part_number=SYN-GR64.
  - SYN-GR64-BOM/F item 20 part_revision=F; SYN-GR64-DWG/F §2 part_revision=F.
  - SYN-GR64-BOM/F item 20 material=SYN-ST3; SYN-GR64-DWG/F §2 material=SYN-ST3.
  - SYN-GR64-BOM/F item 20 stock_thickness_mm=1.15; SYN-GR64-DWG/F §2 stock_thickness_mm=1.15.
  - SYN-GR64-RT/E op 30 part_number=SYN-GR64; SYN-GR64-DWG/F §2 part_number=SYN-GR64.
  - SYN-GR64-RT/E op 30 material=SYN-ST3; SYN-GR64-DWG/F §2 material=SYN-ST3.
  - SYN-GR64-RT/E op 30 stock_thickness_mm=1.15; SYN-GR64-DWG/F §2 stock_thickness_mm=1.15.
  - SYN-GR64-RT/E op 30 part_revision=E; SYN-GR64-DWG/F §2 part_revision=F.
- Process verifier · **human_review**. Obtain tangent dimensions or an explicitly approved conversion.
  - SYN-GR64-PKT/F feature review against SYN-BEND-2: Single bend, tangent straight lengths and setup-specific synthetic coupon. Turn is the rotation from flat.
  - Context reference for method only: https://help.autodesk.com/cloudhelp/ENU/Fusion-Sheet-Metal/files/SM-RULES-REF.htm
  - Dimension reference is outside_intersection; the rule requires straight lengths to tangency.
- Shared context · wrote `5625d2c6-acd0-4578-b5ff-65b92397268a`, retrieved `5625d2c6-acd0-4578-b5ff-65b92397268a`.
- Decision · Process check returned human_review; same-revision BOM review returned correct. The more restrictive verdict governs.

### SYW-03 · Optical stop pocket with a floor-fillet callout

Document revision **B**. Final verdict **correct**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-OP13-BOM/B item 20 part_number=SYN-OP13; SYN-OP13-DWG/B §2 part_number=SYN-OP13.
  - SYN-OP13-BOM/B item 20 part_revision=B; SYN-OP13-DWG/B §2 part_revision=B.
  - SYN-OP13-BOM/B item 20 material=SYN-AL4; SYN-OP13-DWG/B §2 material=SYN-AL4.
  - SYN-OP13-BOM/B item 20 stock_thickness_mm=7.6; SYN-OP13-DWG/B §2 stock_thickness_mm=7.6.
  - SYN-OP13-RT/B op 30 part_number=SYN-OP13; SYN-OP13-DWG/B §2 part_number=SYN-OP13.
  - SYN-OP13-RT/B op 30 part_revision=B; SYN-OP13-DWG/B §2 part_revision=B.
  - SYN-OP13-RT/B op 30 material=SYN-AL4; SYN-OP13-DWG/B §2 material=SYN-AL4.
  - SYN-OP13-RT/B op 30 stock_thickness_mm=7.6; SYN-OP13-DWG/B §2 stock_thickness_mm=7.6.
- Process verifier · **correct**. Revise the in-plane internal radius or specify a smaller qualified cutter in the route.
  - SYN-OP13-PKT/B feature review against SYN-MILL-4: Concave wall corner in the plane normal to an axially approaching cutter.
  - Context reference for method only: https://www.protolabs.com/services/cnc-machining/cnc-milling/design-guidelines/
  - Minimum in-plane corner radius = 2.96 − 0.11 = 2.850 mm; maximum cutter radius = 2.850 mm; rule requires 3.030 mm with radial reserve. Floor fillet is outside this calculation.
- Shared context · wrote `b79664b2-3606-436c-814b-22c06143b808`, retrieved `b79664b2-3606-436c-814b-22c06143b808`.
- Decision · Process check returned correct; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-04 · Guide pocket with independent wall and floor radii

Document revision **D**. Final verdict **release**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-GP81-BOM/D item 20 part_number=SYN-GP81; SYN-GP81-DWG/D §2 part_number=SYN-GP81.
  - SYN-GP81-BOM/D item 20 part_revision=D; SYN-GP81-DWG/D §2 part_revision=D.
  - SYN-GP81-BOM/D item 20 material=SYN-AL2; SYN-GP81-DWG/D §2 material=SYN-AL2.
  - SYN-GP81-BOM/D item 20 stock_thickness_mm=9.5; SYN-GP81-DWG/D §2 stock_thickness_mm=9.5.
  - SYN-GP81-RT/D op 30 part_number=SYN-GP81; SYN-GP81-DWG/D §2 part_number=SYN-GP81.
  - SYN-GP81-RT/D op 30 part_revision=D; SYN-GP81-DWG/D §2 part_revision=D.
  - SYN-GP81-RT/D op 30 material=SYN-AL2; SYN-GP81-DWG/D §2 material=SYN-AL2.
  - SYN-GP81-RT/D op 30 stock_thickness_mm=9.5; SYN-GP81-DWG/D §2 stock_thickness_mm=9.5.
- Process verifier · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-GP81-PKT/D feature review against SYN-MILL-4: Concave wall corner in the plane normal to an axially approaching cutter.
  - Context reference for method only: https://www.protolabs.com/services/cnc-machining/cnc-milling/design-guidelines/
  - Minimum in-plane corner radius = 3.18 − 0.15 = 3.030 mm; maximum cutter radius = 2.850 mm; rule requires 3.030 mm with radial reserve. Floor fillet is outside this calculation.
- Shared context · wrote `8aac39c7-709e-43d7-9bf2-340aad955d8f`, retrieved `8aac39c7-709e-43d7-9bf2-340aad955d8f`.
- Decision · Process check returned release; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-05 · Texture added to reader cover rib

Document revision **E**. Final verdict **correct**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-RC44-BOM/E item 20 part_number=SYN-RC44; SYN-RC44-DWG/E §2 part_number=SYN-RC44.
  - SYN-RC44-BOM/E item 20 part_revision=E; SYN-RC44-DWG/E §2 part_revision=E.
  - SYN-RC44-BOM/E item 20 material=SYN-P7; SYN-RC44-DWG/E §2 material=SYN-P7.
  - SYN-RC44-BOM/E item 20 stock_thickness_mm=2.25; SYN-RC44-DWG/E §2 stock_thickness_mm=2.25.
  - SYN-RC44-RT/E op 30 part_number=SYN-RC44; SYN-RC44-DWG/E §2 part_number=SYN-RC44.
  - SYN-RC44-RT/E op 30 part_revision=E; SYN-RC44-DWG/E §2 part_revision=E.
  - SYN-RC44-RT/E op 30 material=SYN-P7; SYN-RC44-DWG/E §2 material=SYN-P7.
  - SYN-RC44-RT/E op 30 stock_thickness_mm=2.25; SYN-RC44-DWG/E §2 stock_thickness_mm=2.25.
- Process verifier · **correct**. Revise draft or select an approved finish, then rescreen, including the pull direction.
  - SYN-RC44-PKT/E feature review against SYN-MOLD-3: Straight-pull signed draft, measured along the declared pull direction. Finish-specific limits are fictional.
  - Context reference for method only: https://www.protolabs.com/resources/design-tips/improving-part-moldability-with-draft/
  - Signed draft to +Z at rib face F12 = 2.93 − 0.23 = 2.700 deg worst case; fine_texture requires 2.800 deg under this synthetic rule.
- Shared context · wrote `ea5fef30-ed29-47fd-8ad2-ab0a069ffe76`, retrieved `ea5fef30-ed29-47fd-8ad2-ab0a069ffe76`.
- Decision · Process check returned correct; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-06 · Cover draft drawing omits finish on one face

Document revision **B**. Final verdict **human_review**.

- BOM reviewer · **human_review**. Confirm the active baseline and complete the missing document fields.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-PC02-BOM/B item 20 part_number=SYN-PC02; SYN-PC02-DWG/B §2 part_number=SYN-PC02.
  - SYN-PC02-BOM/B item 20 part_revision=B; SYN-PC02-DWG/B §2 part_revision=B.
  - SYN-PC02-BOM/B item 20 stock_thickness_mm=1.7; SYN-PC02-DWG/B §2 stock_thickness_mm=1.7.
  - SYN-PC02-RT/B op 30 part_number=SYN-PC02; SYN-PC02-DWG/B §2 part_number=SYN-PC02.
  - SYN-PC02-RT/B op 30 part_revision=B; SYN-PC02-DWG/B §2 part_revision=B.
  - SYN-PC02-RT/B op 30 material=SYN-P4; SYN-PC02-DWG/B §2 material=SYN-P4.
  - SYN-PC02-RT/B op 30 stock_thickness_mm=1.7; SYN-PC02-DWG/B §2 stock_thickness_mm=1.7.
  - SYN-PC02-BOM/B item 20 has no material.
- Process verifier · **human_review**. Obtain the missing or revised evidence from the responsible engineer.
  - SYN-PC02-PKT/B feature review against SYN-MOLD-3: Straight-pull signed draft, measured along the declared pull direction. Finish-specific limits are fictional.
  - Context reference for method only: https://www.protolabs.com/resources/design-tips/improving-part-moldability-with-draft/
  - Process check has incomplete or invalid evidence: 'surface_finish'.
- Shared context · wrote `f26af79e-539b-4999-8b82-f3bf9cb870db`, retrieved `f26af79e-539b-4999-8b82-f3bf9cb870db`.
- Decision · Process check returned human_review; same-revision BOM review returned human_review. The more restrictive verdict governs.

### SYW-07 · Boss section screened with worst-case wall thickness

Document revision **G**. Final verdict **correct**.

- BOM reviewer · **correct**. Reconcile the listed BOM or route fields with the controlled drawing and repeat review.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-BH51-BOM/G item 20 part_number=SYN-BH51; SYN-BH51-DWG/G §2 part_number=SYN-BH51.
  - SYN-BH51-BOM/G item 20 part_revision=G; SYN-BH51-DWG/G §2 part_revision=G.
  - SYN-BH51-BOM/G item 20 stock_thickness_mm=2.65; SYN-BH51-DWG/G §2 stock_thickness_mm=2.65.
  - SYN-BH51-RT/G op 30 part_number=SYN-BH51; SYN-BH51-DWG/G §2 part_number=SYN-BH51.
  - SYN-BH51-RT/G op 30 part_revision=G; SYN-BH51-DWG/G §2 part_revision=G.
  - SYN-BH51-RT/G op 30 material=SYN-P3; SYN-BH51-DWG/G §2 material=SYN-P3.
  - SYN-BH51-RT/G op 30 stock_thickness_mm=2.65; SYN-BH51-DWG/G §2 stock_thickness_mm=2.65.
  - SYN-BH51-BOM/G item 20 material=SYN-P2; SYN-BH51-DWG/G §2 material=SYN-P3.
- Process verifier · **correct**. Revise the junction geometry or obtain an approved exception for this section before rescreening.
  - SYN-BH51-PKT/G feature review against SYN-MOLD-7: Normal section at a molded wall-to-boss junction. Section ratio is an internal screening threshold.
  - Context reference for method only: https://www.protolabs.com/en-gb/resources/design-tips/design-essentials-for-injection-moulding/
  - SYN-BH51-DWG/G section A-A: junction max 3.790 mm / wall min 2.500 mm = 1.516; limit 1.450.
  - The ratio screens local section growth; resin, cooling and cosmetic behavior require separate review.
- Shared context · wrote `8c243bd2-bebf-4d20-84b7-7f7b27348946`, retrieved `8c243bd2-bebf-4d20-84b7-7f7b27348946`.
- Decision · Process check returned correct; same-revision BOM review returned correct. The more restrictive verdict governs.

### SYW-08 · Core relief with a consistent part packet

Document revision **H**. Final verdict **release**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-VL06-BOM/H item 20 part_number=SYN-VL06; SYN-VL06-DWG/H §2 part_number=SYN-VL06.
  - SYN-VL06-BOM/H item 20 part_revision=H; SYN-VL06-DWG/H §2 part_revision=H.
  - SYN-VL06-BOM/H item 20 material=SYN-P5; SYN-VL06-DWG/H §2 material=SYN-P5.
  - SYN-VL06-BOM/H item 20 stock_thickness_mm=2.65; SYN-VL06-DWG/H §2 stock_thickness_mm=2.65.
  - SYN-VL06-RT/H op 30 part_number=SYN-VL06; SYN-VL06-DWG/H §2 part_number=SYN-VL06.
  - SYN-VL06-RT/H op 30 part_revision=H; SYN-VL06-DWG/H §2 part_revision=H.
  - SYN-VL06-RT/H op 30 material=SYN-P5; SYN-VL06-DWG/H §2 material=SYN-P5.
  - SYN-VL06-RT/H op 30 stock_thickness_mm=2.65; SYN-VL06-DWG/H §2 stock_thickness_mm=2.65.
- Process verifier · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-VL06-PKT/H feature review against SYN-MOLD-7: Normal section at a molded wall-to-boss junction. Section ratio is an internal screening threshold.
  - Context reference for method only: https://www.protolabs.com/en-gb/resources/design-tips/design-essentials-for-injection-moulding/
  - SYN-VL06-DWG/H section D-D: junction max 3.570 mm / wall min 2.500 mm = 1.428; limit 1.450.
  - The ratio screens local section growth; resin, cooling and cosmetic behavior require separate review.
- Shared context · wrote `0d07b2d1-a914-44ee-857c-0fa6928c02cf`, retrieved `0d07b2d1-a914-44ee-857c-0fa6928c02cf`.
- Decision · Process check returned release; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-09 · Cup worksheet counts the feed annulus twice

Document revision **B**. Final verdict **correct**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-CP24-BOM/B item 20 part_number=SYN-CP24; SYN-CP24-DWG/B §2 part_number=SYN-CP24.
  - SYN-CP24-BOM/B item 20 part_revision=B; SYN-CP24-DWG/B §2 part_revision=B.
  - SYN-CP24-BOM/B item 20 material=SYN-ST6; SYN-CP24-DWG/B §2 material=SYN-ST6.
  - SYN-CP24-BOM/B item 20 stock_thickness_mm=0.73; SYN-CP24-DWG/B §2 stock_thickness_mm=0.73.
  - SYN-CP24-RT/B op 30 part_number=SYN-CP24; SYN-CP24-DWG/B §2 part_number=SYN-CP24.
  - SYN-CP24-RT/B op 30 part_revision=B; SYN-CP24-DWG/B §2 part_revision=B.
  - SYN-CP24-RT/B op 30 material=SYN-ST6; SYN-CP24-DWG/B §2 material=SYN-ST6.
  - SYN-CP24-RT/B op 30 stock_thickness_mm=0.73; SYN-CP24-DWG/B §2 stock_thickness_mm=0.73.
- Process verifier · **correct**. Correct the ideal study diameter without counting the annulus twice.
  - SYN-CP24-PKT/B feature review against SYN-FORM-8: Ideal mid-surface area balance for a thin unflanged cylindrical cup, excluding corner radius and trim.
  - Context reference for method only: https://akbis.gantep.edu.tr/yonetim/upload/files/148576-2617.pdf#page=30
  - Ideal mid-surface area gives blank diameter sqrt(43.5² + 4 × 43.5 × 9.25) = 59.176 mm; wall area is supplied from the annulus outside the bottom footprint.
  - The screen omits corner and trim geometry, thinning, draw ratio limits and tooling; it cannot qualify a tooling or production blank.
  - Reported 71.490 mm differs by 12.314 mm; allowed arithmetic error is 0.200 mm.
- Shared context · wrote `f50b2a0d-c60d-4715-a06d-f1bcd668ed83`, retrieved `f50b2a0d-c60d-4715-a06d-f1bcd668ed83`.
- Decision · Process check returned correct; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-10 · Ideal blank entered for tooling release

Document revision **D**. Final verdict **human_review**.

- BOM reviewer · **correct**. Reconcile the listed BOM or route fields with the controlled drawing and repeat review.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-TC09-BOM/D item 20 part_number=SYN-TC09; SYN-TC09-DWG/D §2 part_number=SYN-TC09.
  - SYN-TC09-BOM/D item 20 part_revision=D; SYN-TC09-DWG/D §2 part_revision=D.
  - SYN-TC09-BOM/D item 20 material=SYN-ST2; SYN-TC09-DWG/D §2 material=SYN-ST2.
  - SYN-TC09-BOM/D item 20 stock_thickness_mm=0.88; SYN-TC09-DWG/D §2 stock_thickness_mm=0.88.
  - SYN-TC09-RT/D op 30 part_number=SYN-TC09; SYN-TC09-DWG/D §2 part_number=SYN-TC09.
  - SYN-TC09-RT/D op 30 part_revision=D; SYN-TC09-DWG/D §2 part_revision=D.
  - SYN-TC09-RT/D op 30 material=SYN-ST2; SYN-TC09-DWG/D §2 material=SYN-ST2.
  - SYN-TC09-RT/D op 30 stock_thickness_mm=0.83; SYN-TC09-DWG/D §2 stock_thickness_mm=0.88.
- Process verifier · **human_review**. Replace the manufacturing value with a process-engineer-reviewed blank study.
  - SYN-TC09-PKT/D feature review against SYN-FORM-8: Ideal mid-surface area balance for a thin unflanged cylindrical cup, excluding corner radius and trim.
  - Context reference for method only: https://akbis.gantep.edu.tr/yonetim/upload/files/148576-2617.pdf#page=30
  - Ideal mid-surface area gives blank diameter sqrt(38.25² + 4 × 38.25 × 7.2) = 50.642 mm; wall area is supplied from the annulus outside the bottom footprint.
  - The screen omits corner and trim geometry, thinning, draw ratio limits and tooling; it cannot qualify a tooling or production blank.
- Shared context · wrote `ef236872-d5e0-4899-94f1-d5eef4a994b6`, retrieved `ef236872-d5e0-4899-94f1-d5eef4a994b6`.
- Decision · Process check returned human_review; same-revision BOM review returned correct. The more restrictive verdict governs.

### SYW-11 · Service socket clears its wall but misses reserve

Document revision **C**. Final verdict **correct**.

- BOM reviewer · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-SA83-BOM/C item 20 part_number=SYN-SA83; SYN-SA83-DWG/C §2 part_number=SYN-SA83.
  - SYN-SA83-BOM/C item 20 part_revision=C; SYN-SA83-DWG/C §2 part_revision=C.
  - SYN-SA83-BOM/C item 20 material=SYN-AL7; SYN-SA83-DWG/C §2 material=SYN-AL7.
  - SYN-SA83-BOM/C item 20 stock_thickness_mm=4.15; SYN-SA83-DWG/C §2 stock_thickness_mm=4.15.
  - SYN-SA83-RT/C op 30 part_number=SYN-SA83; SYN-SA83-DWG/C §2 part_number=SYN-SA83.
  - SYN-SA83-RT/C op 30 part_revision=C; SYN-SA83-DWG/C §2 part_revision=C.
  - SYN-SA83-RT/C op 30 material=SYN-AL7; SYN-SA83-DWG/C §2 material=SYN-AL7.
  - SYN-SA83-RT/C op 30 stock_thickness_mm=4.15; SYN-SA83-DWG/C §2 stock_thickness_mm=4.15.
- Process verifier · **correct**. Revise the wall offset or specify a smaller qualified tool envelope and repeat the clearance check.
  - SYN-SA83-PKT/C feature review against SYN-ASSY-5: Straight axial insertion near one flat parallel wall; ignore handle swing, angular access, and torque.
  - Context reference for method only: Synthetic plane-cylinder geometry: closest wall distance minus maximum tool radius.
  - Minimum axis-to-wall distance 9.480 mm − maximum socket radius 9.100 mm = 0.380 mm; reserve 0.550 mm. Positive clearance below reserve.
- Shared context · wrote `2deeb3a3-dbd0-47c9-be17-ae9aecf793a2`, retrieved `2deeb3a3-dbd0-47c9-be17-ae9aecf793a2`.
- Decision · Process check returned correct; same-revision BOM review returned release. The more restrictive verdict governs.

### SYW-12 · Service plate receives a fastener-axis offset

Document revision **F**. Final verdict **correct**.

- BOM reviewer · **correct**. Reconcile the listed BOM or route fields with the controlled drawing and repeat review.
  - SYN-DOC-1: drawing is the baseline for part, revision, material and stock thickness (mm).
  - SYN-AC63-BOM/E item 20 part_number=SYN-AC63; SYN-AC63-DWG/F §2 part_number=SYN-AC63.
  - SYN-AC63-BOM/E item 20 material=SYN-AL6; SYN-AC63-DWG/F §2 material=SYN-AL6.
  - SYN-AC63-BOM/E item 20 stock_thickness_mm=4.8; SYN-AC63-DWG/F §2 stock_thickness_mm=4.8.
  - SYN-AC63-RT/F op 30 part_number=SYN-AC63; SYN-AC63-DWG/F §2 part_number=SYN-AC63.
  - SYN-AC63-RT/F op 30 part_revision=F; SYN-AC63-DWG/F §2 part_revision=F.
  - SYN-AC63-RT/F op 30 material=SYN-AL6; SYN-AC63-DWG/F §2 material=SYN-AL6.
  - SYN-AC63-RT/F op 30 stock_thickness_mm=4.8; SYN-AC63-DWG/F §2 stock_thickness_mm=4.8.
  - SYN-AC63-BOM/E item 20 part_revision=E; SYN-AC63-DWG/F §2 part_revision=F.
- Process verifier · **release**. Proceed to the next documentation gate within this review scope.
  - SYN-AC63-PKT/F feature review against SYN-ASSY-5: Straight axial insertion near one flat parallel wall; ignore handle swing, angular access, and torque.
  - Context reference for method only: Synthetic plane-cylinder geometry: closest wall distance minus maximum tool radius.
  - Minimum axis-to-wall distance 9.750 mm − maximum socket radius 9.100 mm = 0.650 mm; reserve 0.550 mm. Clearance meets reserve.
- Shared context · wrote `836a2531-aec4-48d3-ade2-c25670ef91e7`, retrieved `836a2531-aec4-48d3-ade2-c25670ef91e7`.
- Decision · Process check returned release; same-revision BOM review returned correct. The more restrictive verdict governs.
