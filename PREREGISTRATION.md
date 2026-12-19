# PM-05 pre-registration: a cross-corpus generalisation map for machine-sound anomaly detection
Fixed 11 Dec 2026, **before any experiment was run**. Only the central directories of the Zenodo zips (file lists, sizes, CRC32) had been read, to size the subset. The local smoke test (a few clips, CPU) comes after this file and is not a result. Any change after this date goes in `DEVIATIONS.md`, with the reason.
Author: Jobin Varghese (sole author).

## 1. Claim (one primary question)
Unsupervised anomalous sound detection (ASD) is nearly always trained and tested inside one DCASE corpus. DCASE 2021–22 domain shift (dohi2022mimiidg, dohi2022dcase) and DCASE 2023 "first-shot" new machine types (dohi2023dcase) are still within-corpus. Reviews (wilkinghoff2025review, kim2026asdreview) and self-supervised studies (han2025ssl_asd) do the same.
**We ask: how much detection performance is lost when a detector meets the same machine type recorded in a different corpus, or a machine type it never saw? Does a measurable distribution shift (MMD) predict that loss, and which of three method families loses least?** The deliverable is a map with confidence intervals: target domain × transfer condition × method. No new detector and no SOTA claim.

Hypotheses:
- **H1 (cross-corpus drop).** For each method, AUC under cross-corpus transfer (CC) is credibly lower than in-corpus (IN) for the same target sections. Bayesian signed-rank test over target sections, ROPE ±0.01 AUC, "credibly lower" = P(IN > CC) > 0.95. Same test for leave-one-type-out (LOTO) vs IN.
- **H2 (shift predicts drop).** Across all (transfer condition, target section) cells, the AUC drop ΔAUC = AUC_IN − AUC_transfer rises with MMD² between source-training normals and target-test normals. Measured by Spearman ρ, with a 95 % CI from a cluster bootstrap over target domains. "Supported" = CI lower bound > 0, in the method-independent feature space (§5) **and** in at least 2 of the 3 pretrained-embedding spaces.
- **H3 (which family is most robust).** Frozen pretrained embeddings + kNN (family C) have a smaller ΔAUC than the AE (family A) and the ID classifier (family B). This is tested separately under CC and LOTO, paired over target sections (Bayesian signed-rank, ROPE 0.01). Family C "is more robust" if **at least 2 of its 3 models** are credibly better (P > 0.95) than **both** A and B. The opposite direction is reported the same way, and the test is two-sided in spirit: either outcome is a result.

## 2. Data (no full-corpus download; a fixed subset read with HTTP range requests)
| ID | Corpus (domain prefix) | Source used | Licence | Machine types used | Sections |
|---|---|---|---|---|---|
| D9 | **MIMII** (purohit2019mimii), 6 dB SNR only, channel 0 of 8 | Zenodo 10.5281/zenodo.3384388: `6_dB_{fan,pump,slider,valve}.zip` | CC BY-SA 4.0 | fan, pump, slider, valve | id_00, 02, 04, 06 (4 per type) |
| D10 | **MIMII DG** (dohi2022mimiidg), development set | Zenodo 10.5281/zenodo.6355122 (DCASE 2022 Task 2 dev): `dev_{fan,valve,slider,bearing,gearbox}.zip` (byte-identical to the MIMII DG record 10.5281/zenodo.6529888: same MD5s) | CC BY 4.0 | fan, valve, slider, bearing, gearbox | 00, 01, 02 |
| D11 | **ToyADMOS2** (harada2021toyadmos2), the part released in DCASE 2022 Task 2 dev | Zenodo 10.5281/zenodo.6355122: `dev_ToyCar.zip`, `dev_ToyTrain.zip` | CC BY 4.0 (this record). Note: the full ToyADMOS2 record 10.5281/zenodo.4580270 is "other-nc" and is **not** used (licence reading accepted by the author, 11 Dec 2026) | ToyCar, ToyTrain | 00, 01, 02 |

So there are **11 target domains** (corpus × type) and **37 target sections**: MIMII 4×4, MIMII DG 5×3, ToyADMOS2 2×3. "slider" in MIMII and MIMII DG is the same machine type (slide rail).

**Fixed subset per section.** File lists are sorted and then sampled with seed 20261211, before any model is run.
- MIMII: 300 normal clips for training; for test, 100 other normal + 100 abnormal clips (disjoint from training). Every MIMII ID has ≥ 90 abnormal clips, so where fewer than 100 exist, all are used, with the same number of normals.
- MIMII DG / ToyADMOS2: 300 of the 990 **source-domain** training normals. The test set is the official one: 50 normal + 50 anomalous clips from the source domain, and the same from the target domain. The 10 target-domain training clips per section are **not used**: few-shot adaptation is reserved for PM-15.
- All clips are 10 s, 16 kHz, 16-bit, mono (MIMII: channel 0). Training size per section is equal across corpora, so cross-corpus differences are not data-size differences.
- **Integrity:** every zip member is checked against the CRC32 in the Zenodo zip's central directory on read; a mismatch stops the run. `data/MANIFEST.csv` lists the members, sizes, CRC32s and source record. The zip-level MD5s from Zenodo are recorded in `data/SOURCES.md`; whole zips are not downloaded, so they cannot be re-checked. The notebook also writes a SHA-256 of the decoded int16 array per domain.

**Leakage rules.** No anomalous clip is ever used for training, banks, normalisation or model selection. No target-domain clip of any kind is used in a transfer condition. In LOTO, no clip of the target machine type from any corpus is used, including as an auxiliary class.

## 3. Transfer conditions (train/test pairing)
For target domain d = (corpus c, type t), the test set is always d's test clips. The source normals S are:
| Condition | Source normals S | Applies to |
|---|---|---|
| **IN** (in-corpus reference) | d's own training normals | all 11 domains |
| **CC** (cross-corpus, same type) | the same type t from the **other** corpus: MIMII ↔ MIMII DG | fan, slider, valve → 6 directed pairs, 21 target sections |
| **LOTO** (cross-type, all corpora) | training normals of every domain whose type ≠ t (other corpora included) | all 11 domains |

For MIMII DG and ToyADMOS2 targets, AUC is reported separately on the official source-domain and target-domain test clips. Under IN, "source → target" is DCASE's own within-corpus shift, the scale against which cross-corpus loss is judged. The headline number per section uses all of its test clips (source + target), as in DCASE 2022.

## 4. Methods: three families, six detectors, the same budget for all
All detectors use the same audio front end where they need one: log-mel, 128 mel bands, n_fft 1024, hop 512, 16 kHz (the DCASE baseline, koizumi2020dcase).
| Family | Detector | Trained on | Anomaly score |
|---|---|---|---|
| A | **AE**: DCASE 2020 baseline dense autoencoder (640 → 128×4 → 8 → 128×4 → 640, BN + ReLU) on 5 consecutive log-mel frames | S | mean reconstruction MSE over the clip's frames |
| B | **CLF-OE**: ID classifier with auxiliary-class outlier exposure (giri2020selfsup, primus2020proxy, hendrycks2019oe). 4-block CNN (32-64-128-256 channels) → 128-d embedding → cosine-softmax (scale 16) over section classes | Classes = sections in S **plus** auxiliary sections from every domain whose type ≠ t (the outlier-exposure pool; never type t) | kNN (k = 1) cosine distance from the clip embedding to the embeddings of S (wilkinghoff2023design) |
| C | **PANNs-kNN**: CNN14 16 kHz (kong2020panns), frozen, 2048-d clip embedding | no training | kNN (k = 1) cosine distance to S |
| C | **AST-kNN**: AST AudioSet 10-10 (gong2021ast), frozen, mean of the last hidden layer over tokens, 768-d | no training | same |
| C | **CLAP-kNN**: LAION CLAP HTSAT-unfused (wu2023clap), frozen, 512-d audio projection, 48 kHz resampled input | no training | same |
| ref | **STAT-kNN**: per-band mean and SD of log-mel (256-d, z-scored with statistics of S) | no training | same; trivial reference, also the MMD space |

- **Equal tuning budget = zero label-based tuning for every detector.** There are no anomalies to tune on, and target-label tuning is the flaw this study avoids. Hyperparameters are fixed from the cited baselines and are the same for every condition.
- **Fixed step budgets:** AE 10 000 steps, batch 1024 frame-vectors, Adam lr 1e-3. CLF-OE 3 000 steps, batch 64 clips (random 256-frame crops), AdamW lr 1e-3 with cosine decay, AMP. The last step is evaluated (no checkpoint selection).
- **Pretrained weights.** All are licensed for research use and downloadable on Kaggle:
  - PANNs: Zenodo 10.5281/zenodo.3987831, `Cnn14_16k_mAP=0.438.pth`, CC BY 4.0; model code MIT (qiuqiangkong/audioset_tagging_cnn).
  - AST: Hugging Face `MIT/ast-finetuned-audioset-10-10-0.4593`, BSD-3-Clause.
  - CLAP: Hugging Face `laion/clap-htsat-unfused`, Apache-2.0.
  - **BEATs was considered and dropped:** its official checkpoints are only on OneDrive share links (microsoft/unilm README) and cannot be fetched reliably by script; unofficial mirrors are not used.
  - All three are AudioSet-pretrained (gemmeke2017audioset). None was trained on MIMII, MIMII DG or ToyADMOS2.
- **Seeds 0–9 (10).** A seed sets (i) a random 90 % subsample of S, used as both the training set and the kNN bank, and (ii) network initialisation and batch order. The pretrained detectors and STAT-kNN vary only through (i).

## 5. Metrics
- Per target section: **AUC** and **pAUC** (FPR ≤ 0.1, mcclish1989pauc, as in DCASE), computed from seed s's scores. DCASE-style harmonic means over sections are given in addition.
- **Shift: MMD²** (gretton2012mmd): unbiased estimate, Gaussian kernel, bandwidth by the median heuristic, between S (training normals) and the target section's **normal** test clips. Anomalous clips are not used, so shift is measured without labels.
  - Computed in (a) the method-independent STAT space (§4), the **primary** space, and (b) each pretrained embedding space.
  - A permutation p-value (500 permutations) tells whether the shift is detectable at all.
  - The IN value is the "no shift" reference.

## 6. Statistics
- Unit of analysis: the **target section**. Seed-averaged AUC / pAUC per (condition, section, detector); mean ± SD over seeds; 95 % bootstrap CI over sections (2 000 resamples).
- **Friedman** over sections, with **Nemenyi** critical-difference diagrams (demsar2006stats), for the 6 detectors under IN, CC and LOTO separately.
- **Bayesian signed-rank** (benavoli2017bayes, `baycomp`, ROPE 0.01) for H1 and H3, as defined in §1.
- **Effect sizes:** mean paired ΔAUC with bootstrap CI; probability of superiority from the Bayesian posterior.
- **H2:** Spearman ρ(MMD², ΔAUC) over cells, pooled over detectors and per detector, with a cluster bootstrap over the 11 target domains (2 000 resamples). Secondary: OLS of ΔAUC on log MMD² with detector fixed effects and domain-clustered bootstrap CI.
- Multiple comparisons: Holm correction is applied to the frequentist p-values (Friedman, permutation MMD) within each family of tests. Bayesian results are reported as posteriors.
- **Pre-specified robustness checks:** (r1) pAUC instead of AUC for H1–H3; (r2) H1–H3 on MIMII DG source-domain test clips only (removes DCASE's built-in shift); (r3) kNN with k = 5; (r4) H2 without the ToyADMOS2 targets.

## 7. Compute plan
Kaggle notebook, GPU T4 ×2, resumable (`kaggle/HOW_TO_RUN.md`). The run has 28 training conditions (11 IN + 6 CC + 11 LOTO) × 10 seeds × (AE, CLF-OE) = 560 GPU jobs, plus 280 cheap kNN jobs (the four kNN detectors share one job per condition × seed). Embeddings are extracted once. This CPU-only PC runs only smoke tests (≤ 2 threads, low priority).

## 8. What this paper will not claim
No new detector, and no claim of best-in-class AUC: hyperparameters are not tuned, so absolute AUCs are below DCASE leaderboards. The claims are about **relative** loss under transfer and its link to measured shift. The subset (6 dB MIMII only, the DCASE 2022 part of ToyADMOS2) limits generality; this is stated as a limitation.

## Implementation notes (11 Dec 2026, written while building the notebook, before any result)
None of these changes a condition, detector, endpoint or test.
1. **Log-mel** is computed in torch: Hann STFT, power spectrum, triangular mel filters (HTK mel scale, 0–8 kHz), 10·log10(· + 1e-10). There is no librosa dependency.
2. **Normalisation** for AE and CLF-OE: per-mel-band mean and SD over the training clips of that job (S, plus the auxiliary pool for CLF-OE). Never target or test clips.
3. **The 90 % seed subsample** is drawn per (domain, section), so every section keeps its share. The auxiliary pool of CLF-OE is subsampled the same way.
4. **kNN.** All kNN scores use L2-normalised embeddings (cosine). For k = 5 the score is 1 − the mean of the 5 largest similarities. STAT features are z-scored with S statistics before kNN.
5. **CLF-OE** trains on random 256-frame crops (≈ 8 s) and embeds the full clip (the network is fully convolutional with global mean pooling).
6. **Model inputs.** CLAP gets 16 kHz audio resampled to 48 kHz (polyphase, ×3). AST uses its own Hugging Face feature extractor. PANNs uses the STFT and mel kernels stored in its checkpoint (as torchlibrosa stores them).
7. **MMD** uses at most 500 source normals per cell (fixed seed 0) to bound the cost. Embeddings are L2-normalised before MMD; STAT features are z-scored with source statistics.
8. **Zenodo access.** Members are fetched in coalesced byte spans (≤ 384 MB; members ≤ 48 MB apart are merged), at ≤ 100 requests/min (Zenodo's limit is 133/min). Inflated members are checked against the central-directory CRC32.

## 9. Outputs
`RESULTS_SUMMARY.md` (map figure: domain × condition × detector heat map with CIs; CD diagrams; MMD-vs-ΔAUC scatter), per-run JSON, `analysis/` CSVs. Code: GitHub `jobinvargheset/pm05-cross-corpus-asd` + Zenodo DOI (scripts, manifest and checksums only; no audio).
