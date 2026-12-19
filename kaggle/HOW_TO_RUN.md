# PM-05: how to run on Kaggle

Notebook: `pm05_asd.ipynb`, built from `pm05_asd.py` by `make_notebook.py`. Rebuild it after editing the script: `python make_notebook.py`.
Design: `../PREREGISTRATION.md` (fixed 11 Dec 2026, before any run). Data and model sources and licences: `../data/SOURCES.md`.

## No dataset to attach
The notebook reads its fixed subset straight from Zenodo:
- MIMII 6 dB: fan, pump, slider, valve
- the DCASE 2022 Task 2 development set: MIMII DG plus the CC BY 4.0 part of ToyADMOS2

It uses HTTP range requests and checks every clip against the zip's CRC32. Only **Internet: On** is needed. The pretrained weights also download inside the notebook:
- PANNs from Zenodo (MD5 checked)
- AST and CLAP from Hugging Face

None needs a login or token.

## Steps
1. Kaggle → **New Notebook** → File → **Import Notebook** → `pm05_asd.ipynb`.
2. *(Optional, saves about 1 h of GPU quota.)* Right panel: **Accelerator: None**, **Internet: On** → **Save Version → Save & Run All (Commit)**. This CPU session only downloads the data and computes log-mel features, about 1–2 h depending on Zenodo speed. The later cells do nothing in a CPU session. When it has finished, go to step 3 and attach this version's output.
3. Right panel: **Accelerator: GPU T4 x2**, **Internet: On**. If you did step 2: **Add Input → Your Work → this notebook → its latest output**. Then **Save Version → Save & Run All (Commit)**.
4. When it finishes, open the **Output** tab, download **`results_pm05.zip`** (a few MB) and send it to me. Leave the output itself on Kaggle: it holds the ~8 GB cache that a resumed run needs.

## Expected time (GPU T4 x2)
| Stage | Wall time | Notes |
|---|---|---|
| Data (skipped if step 2 was done) | 30–90 min | ≈ 38 GB read from Zenodo in ≈ 150 large requests (Zenodo allows 133 requests/min; the notebook stays ≤ 100). Only ≈ 6 GB of int16 audio is kept. Speed depends on Zenodo |
| Log-mel + STAT features | 5–10 min | 18,500 clips of 10 s |
| Embeddings (PANNs, AST, CLAP) | 20–40 min | one model per GPU, then the third |
| 840 jobs | 4–6 h | 280 kNN (cheap) + 280 AE (≈ 0.5 min each) + 280 CLF-OE (≈ 1–2 min each), on both GPUs |
| Analysis | 10–20 min | statistics, MMD permutation tests, figures |

**Total ≈ 6–8 h of wall time in one GPU session**, i.e. about 6–8 h of your weekly GPU quota. If Kaggle bills each GPU separately it is up to 12–16 h; I have assumed this worst case before, as in Papers 12–18. PM-04 also uses Kaggle GPU quota (about 22–24 h), so **run PM-05 in the week after PM-04, or after PM-04's first session**, so that the two together stay within your 30 h/week.

My job-time estimates are not measured on a T4 (this PC is CPU-only). The launcher prints `N/840 runs done` every 5 minutes, so you can see the real rate within the first half hour.

## While it runs
- The prepare cell prints, per domain: clips selected, CRC32 ok, number of range requests, GB transferred, and a SHA-256 of the kept audio. It ends with a table of clips per domain, split and label. Expected: MIMII 4 IDs × (300 train + up to 100 + 100 test); MIMII DG / ToyADMOS2 3 sections × (300 train + 200 test).
- The embedding cell ends with `embeddings panns/ast/clap: (18xxx, d)` lines.
- The launcher prints progress every 5 minutes and, at the end, the failed jobs (should be `none`).

## If the session stops early (12 h limit, error, or quota)
Workers stop starting new jobs after 11 h. To resume:
1. Open the notebook.
2. **Add Input → Your Work → this notebook's latest output**.
3. Run All again.

Cached audio, log-mel, embeddings and finished runs are copied and skipped. If a Zenodo download fails part-way, the same procedure resumes it domain by domain.

## What is in `results_pm05.zip`
| File | What |
|---|---|
| `SUMMARY.md` | the map, the condition tables, Friedman/Nemenyi, H1–H3 and robustness checks r1–r4 |
| `analysis/map_auc.csv` | mean AUC per target domain × condition × detector (the "map") |
| `analysis/section_seedmean.csv` | seed-averaged AUC/pAUC per section (all, source, target test clips; kNN k = 1 and 5) |
| `analysis/mmd.csv` | MMD² and permutation p (Holm-adjusted) per condition × target section × feature space |
| `analysis/h_*_H1/H2/H3.csv` | hypothesis tables (primary, r1 pAUC, r2 source-domain only, r3 k = 5, r4 H2 without ToyADMOS2) |
| `analysis/runs_long.csv.gz` | every metric row of every run |
| `figures/` | heat-map of the map, critical-difference plots, MMD-vs-drop scatter |
| `cache/MANIFEST.csv`, `cache/clips.csv` | exact clip list with Zenodo zip, member name, size and CRC32 |
| `runs/<job>/metrics.json`, `run_log.txt`, `stdout_*.txt` | per-run results and logs |

## Checks already done (11 Dec 2026, local CPU, `P05_SMOKE=1`, 2 threads, below-normal priority)
The final `pm05_asd.py` (byte-identical to the notebook's script cell) was run on a tiny **real** subset: 6 domains (MIMII fan/valve, MIMII DG fan/valve/bearing, ToyCar), 2 sections each, 6 train + 3–4 test clips per class, 2 seeds, 60 AE / 20 CLF steps.
- **Data from Zenodo** by range requests: 160 clips, all CRC32 ok, 18–24 requests per domain. Per-domain resume after interruption works.
- **Log-mel, STAT features and jobs.json:** 96 jobs = 16 conditions (6 IN, 4 CC, 6 LOTO) × 2 seeds × 3.
- **PANNs CNN14-16k** downloaded, MD5 ok, loaded with no missing keys. My re-implementation predicts sensible AudioSet classes: valves "Tick-tock", ToyCar "Vehicle/Car", fan includes "Mechanical fan".
- **CLAP:** embeddings (160, 512) after a fix for the transformers-5 output object.
- **AST:** weights load and the forward pass runs, but the full 160-clip embedding was **not completed** locally: too slow on a shared CPU. The worker and analysis smoke therefore ran with `P05_PRETRAINED=panns,clap`.
- **Worker:** 96/96 jobs (AE, CLF-OE, kNN), 0 failures; stop/resume works.
- **Analysis:** SUMMARY.md, all CSVs and 5 figures are written: map, Friedman/Nemenyi, H1–H3, robustness checks r1–r4, MMD with permutation p.
- **Resume from attached output:** a fresh output dir with the old results as input copied the cache and 96 runs; no re-download, nothing left to run.
- **Fixed during the test:**
  1. Zenodo's rate limit (133 requests/min) → coalesced byte spans plus a limiter.
  2. Zenodo once answered a file request with an HTML page → the PANNs download checks type and MD5 and retries.
  3. baycomp returns P(x > y) first → corrected the direction in the H1/H3 wrapper.
  4. CLAP output type under transformers 5.
- `P05_CURL=1` (curl instead of Python requests) was needed **only on this PC**: its network intermittently breaks Python TLS to Zenodo. Kaggle uses plain requests.
- **Not tested:** the Kaggle cells themselves, GPU/AMP, the full-size data (≈ 38 GB of transfer from Kaggle), AST on the whole set, and real job timings. Smoke numbers are meaningless: there are too few clips.
