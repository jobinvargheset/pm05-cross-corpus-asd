# PM-05 deviations from PREREGISTRATION.md
No condition, detector, seed, setting or hypothesis was changed. The points below were written on 13 Dec 2026, after the results were seen, unless stated.

## Running
1. **Two Kaggle sessions instead of one.** Session 1 stopped at its 11 h time guard with 648 of 840 jobs done. Session 2 resumed from its output and ran the other 192. Same code and seeds; only the time guard differed (6 h). Decided before the final results.

## Analysis code that did not match the plan (corrected in `analysis_local/`)
2. **r3 (k = 5), H3:** the notebook left out the AE, which has no k. Corrected by reusing its single score. The verdict for CC changes from "3 of 3" to "0 of 3".
3. **r2:** the notebook also used the ToyADMOS2 source-domain clips. The plan says MIMII DG only. Corrected; verdicts unchanged.
4. **r2, H2:** MMD uses all normal test clips, not only source-domain ones. Not corrected; stated as a limit.
5. **Planned items missing from the notebook** (seed SD, harmonic means, Holm on the Friedman tests, the secondary regression) were computed locally.

## Flaw in the plan
6. **MMD permutation test:** 500 permutations with Holm over 95 tests per space cannot give a corrected p below 0.19. Uncorrected p-values are reported, with this reason.

## Added after seeing the results (post hoc)
7. Transfer AUC against chance, the split by target corpus, the domain-level bootstrap for H1, H2 within corpora, and the comparison of transferred scores for H3.
8. Added for Draft 2, after the review of Draft 1 (13 Dec 2026): the count of sections above and below the chance range, AUC after transfer against in-corpus AUC, the number of domains with a positive drop, and the share of the MIMII and MIMII DG gap that comes from AUC after transfer (`analysis_local/review_checks*.py`).

## Wording corrected in Draft 2
9. Draft 1 said that no clips of the target corpus were used. This was wrong: only the target domain (and in LOTO the target machine type) was excluded, as the plan states. The runs are not affected.

## Control run (post hoc)
10. Planned after the main results and the review were known, and before any control job: `CONTROL_PLAN.md` (13 Dec 2026). H1 to H3 do not change. Run on 19 Dec 2026 (Kaggle `pm05-control` v1, T4 x2, 6.6 h) exactly as planned: 712 of 712 jobs, no failure; reproduction check passed (largest kNN AUC difference 1.1e-16); the two repeated jobs matched the main run. Output: `kaggle_output_control/`; report: `manuscript/CONTROL_RESULTS_2026-12-19.md`. Added to the paper in Draft 3 (section 4.7, Table 7, Figure 6, Supplementary S10) on the author's "Yes, add them" (19 Dec 2026). Reported as post hoc and MIMII-only.
11. **PANNs-kNN, C2, on the decision threshold.** The Bayesian signed-rank test samples (50,000 draws): the run gave P = 0.951, a recomputation 0.949, and 20 × 200,000 draws gave 0.9500 (SD 0.0003; `analysis_local/control_check/mc_c2.txt`). The plan requires P above 0.95, so the result is counted as open, and the paper says that it lies on the boundary. Table 7 gives the C2 probabilities from 4 million draws for all detectors; no other call changes.
