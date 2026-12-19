# Do machine-sound anomaly detectors transfer? A test across corpora and machine types with MIMII, MIMII DG and ToyADMOS2

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25417061.svg)](https://doi.org/10.5281/zenodo.25417061)

This repository holds the code, the analysis plans, the clip list, the per-run results and the result tables. Author: Jobin Varghese (Villa College).

Anomalous sound detectors for machines are usually trained and tested within one corpus, with normal clips of the test machine available. This study measures how much detection performance is lost when there are no normal clips from the target domain. It compares six detectors:
- a dense autoencoder (AE);
- a classifier with outlier exposure (CLF-OE);
- nearest-neighbour scoring on three frozen pre-trained embeddings (PANNs, AST and CLAP);
- a band-statistics reference (STAT-kNN).

None of them uses level matching or adaptation. Each detector is trained under three conditions:
- **IN:** normal training clips from the target domain itself;
- **CC:** clips of the same machine type from the other corpus (MIMII ↔ MIMII DG);
- **LOTO:** clips of all other machine types from three corpora.

The study covers 37 machine sections with ten seeds, which comes to 840 jobs. A post hoc control (**UNIT**) trains on the other machine units of the same type within MIMII.

## Main results
| Question | Result |
|---|---|
| H1 (primary): is AUC lower after transfer? | **Yes, for all six detectors.** Mean drops were 0.22–0.37 across corpora (CC) and 0.21–0.28 with the machine type left out (LOTO). Mean AUC after transfer was 0.46–0.52, but single results ranged from 0.02 to 0.99, and about a quarter were clearly below chance. |
| Post hoc control (UNIT) | Within MIMII, a new machine unit of the same type already caused most of the cross-corpus loss. |
| H2: does maximum mean discrepancy (MMD) predict the drop? | **Criterion not met** in the planned spectral feature space. |
| H3: do pre-trained embeddings lose less? | **Criterion not met.** They did not credibly lose less AUC than both trained detectors. On partial AUC most did, but they started lower. |

## Contents
| Path | What it is |
|---|---|
| `PREREGISTRATION.md` | Analysis plan, fixed on 11 December 2026 before any run. It was **not** filed in a public registry, so it is best called a pre-specified plan. In this copy the author line was shortened (an acknowledgement and two internal references were removed); nothing else was changed. |
| `CONTROL_PLAN.md` | Plan of the post hoc machine-unit control, written on 13 December 2026 before any control job was run, but after the main results were known |
| `DEVIATIONS.md` | Deviations from the plan and corrections to the analysis code |
| `kaggle/pm05_asd.py` | Main experiment: reads the clip subset from Zenodo with range requests and CRC32 checks; log-mel, STAT, PANNs, AST and CLAP features; the 840 jobs; analysis (Bayesian signed-rank tests, MMD, Friedman/Nemenyi, robustness checks r1–r4). `pm05_asd.ipynb` is the same script as a notebook. |
| `kaggle/pm05_control.py` | The control run (UNIT condition, MIMII fan, slider and valve) |
| `kaggle/make_notebook.py`, `kaggle/make_control_notebook.py`, `kaggle/push_*` | Build the notebooks; the notebook versions and metadata that were pushed to Kaggle |
| `kaggle/HOW_TO_RUN.md` | How to rerun on Kaggle, with the checks made before the run |
| `kaggle_output_s2/` | **Results of record** of the main run: `results/SUMMARY.md`, `results/analysis/` (map, hypothesis tables, MMD, every metric row in `runs_long.csv.gz`), `results/runs/` (one `metrics.json` per job), `results/cache/` (exact clip list with Zenodo zip, member, size and CRC32), logs |
| `kaggle_output_s1/results_pm05.zip` | Output of the first session, which stopped at its time guard after 648 of 840 jobs (DEVIATIONS 1). It is interim, must not be cited, and is kept only because `analysis_local/verify_results.py` compares it with the final output. |
| `kaggle_output_control/` | Results of the control run (`results/CONTROL_SUMMARY.md`, `results/analysis/`, per-job runs, logs) |
| `analysis_local/` | Analyses recomputed outside the notebook: the corrected H1 and H3 tables (DEVIATIONS 2–3), independent checks (`verify_results.py`, `review_checks*.py`, `control_check/`), the redrawn MMD scatter, and the numbers behind the 3D figures (`fig3d_stats.csv`) |
| `code/make_figures.py`, `code/make_fig6_control.py`, `code/make_figures_d4.py` | Figures of the paper (write to `manuscript/figures/`) |
| `literature/` | Literature search script, hits and log (13 December 2026) |
| `data/SOURCES.md` | Data and model sources, licences and checksums |

Figure files → figures in the paper:
| File | Figure |
|---|---|
| `fig1_design` | 1 |
| `fig2_arch` | 2 |
| `fig2_map` | 3 |
| `fig3_sections` | 4 |
| `fig4_drop_by_corpus` | 5 |
| `fig5_mmd` | 6 |
| `fig6_control` | 7 |
| `fig8_drop3d` | 8 |
| `fig9_unit3d` | 9 |

`fig1_design_draft3` is an earlier design figure that is not used in the paper.

Notes on reading the plans and logs:
1. Labels such as PM-05 and PM-15 are the author's project names. PM-15 is a separate study that uses the same MIMII DG and toy-machine sections, and the paper says so. `analysis_local/review_pm15_overlap.py` reads that study's files, so it runs only on the author's PC; its output is in `review_pm15_overlap.txt`.
2. Words such as "review of Draft 1" in the plans and logs refer to an internal, AI-assisted check of a draft, not to journal peer review.
3. The files mention working files that are not part of this release (the manuscript, `RESULTS_SUMMARY.md`) and folders on the author's PC.

## Data
No audio is stored here. The following data and models are public:
- **MIMII:** https://doi.org/10.5281/zenodo.3384388, CC BY-SA 4.0.
- **DCASE 2022 Task 2 development set:** https://doi.org/10.5281/zenodo.6355122, CC BY 4.0. It holds MIMII DG and the toy car and toy train sections of ToyADMOS2.
- **Pre-trained models:**
  - PANNs CNN14 weights: https://doi.org/10.5281/zenodo.3987831, CC BY 4.0.
  - AST: Hugging Face `MIT/ast-finetuned-audioset-10-10-0.4593`, BSD-3-Clause.
  - CLAP: Hugging Face `laion/clap-htsat-unfused`, Apache-2.0.

The notebook reads only the selected clips and checks each one against the CRC32 in the zip's directory. The full ToyADMOS2 record (non-commercial licence) is not used.

## Check the results (no training, no download)
```
pip install -r requirements.txt
python analysis_local/verify_results.py
python analysis_local/review_checks.py
python analysis_local/review_checks2.py
python analysis_local/control_check/check_control.py kaggle_output_control/results
python code/make_figures.py
python code/make_fig6_control.py
python code/make_figures_d4.py
```
Run these from the repository root.

## Rerun the experiment
See `kaggle/HOW_TO_RUN.md`. The main run needs a Kaggle GPU session (T4 × 2) and took two sessions; the control run is in `kaggle/pm05_control.py`.

## Licence
The code is under MIT (`LICENSE`). The result files are derived from CC BY 4.0 and CC BY-SA 4.0 recordings. If you use them, cite the dataset papers and Zenodo records.

## Versions
- **1.0.0**: first release.
