# PM-05 data and model sources (checked 11 Dec 2026 via the Zenodo and Hugging Face APIs)

**No audio is stored on this PC or in the repository.** The Kaggle notebook reads the fixed subset (`../PREREGISTRATION.md` §2) directly from Zenodo with HTTP range requests, so whole zips are never downloaded. Every member is checked against the CRC32 in the zip's central directory. The per-clip list (member, size, CRC32) is written by the notebook to `results/cache/MANIFEST.csv`, and a copy goes in this folder once the results come back. The notebook log also gives a SHA-256 of each domain's decoded int16 array.

## Audio corpora
| Corpus | Zenodo record | Licence (record metadata) | Files used | Zip MD5 (Zenodo) |
|---|---|---|---|---|
| MIMII (purohit2019mimii) | 10.5281/zenodo.3384388 | CC BY-SA 4.0 | `6_dB_fan.zip` (10.16 GB) | 0890f7d3c2fd8448634e69ff1d66dd47 |
| | | | `6_dB_pump.zip` (7.66 GB) | a09ba6060c10fc09cd4c8770213b0b9f |
| | | | `6_dB_slider.zip` (7.13 GB) | 838c2b3441858359c4704ef13a1b27ff |
| | | | `6_dB_valve.zip` (6.92 GB) | fe5fb7c337cd701b1d31dc641e621892 |
| DCASE 2022 Task 2 development set = MIMII DG (dohi2022mimiidg) + part of ToyADMOS2 (harada2021toyadmos2) | 10.5281/zenodo.6355122 | CC BY 4.0 | `dev_fan.zip` | a1a9b488934a82426bacc933d87aacde |
| | | | `dev_valve.zip` | 1da37b2e82942dfba720984541e2ef60 |
| | | | `dev_slider.zip` | 8c3a5466cf53e54872fd94998a67bfac |
| | | | `dev_bearing.zip` | 6381a00f9efc0ced779c8ad847e4ff59 |
| | | | `dev_gearbox.zip` | c165dfef8c404256bd719c6fe1f7036f |
| | | | `dev_ToyCar.zip` | 1ccca43751353e516ee7d6d55457c705 |
| | | | `dev_ToyTrain.zip` | 17e5b8cae15ccb630a5c533551bc93b5 |

Notes:
- The five MIMII DG zips in the DCASE 2022 record have the **same MD5s** as those in the MIMII DG record 10.5281/zenodo.6529888 (CC BY 4.0), so they are byte-identical.
- The **full ToyADMOS2** record (10.5281/zenodo.4580270, ~190 GB) is licensed "other-nc" (non-commercial, see its LICENSE.pdf) and is **not used**. Only the ToyCar/ToyTrain clips re-released in the CC BY 4.0 DCASE 2022 record are used. **Decision 11 Dec 2026: Jobin accepted this reading of the licences** ("Yes, accept the ToyADMOS2 licence for PM-05"). The DCASE 2020/2021 dev records are CC BY-NC-SA 4.0 and are also not used.
- Kaggle mirrors found (`jeandw/mimii-6db`, `daisukelab/dc2020task2`, `seanyeo300/dcase-2022-audio`) are third-party uploads with unclear provenance and licence metadata. They are **not used**; Zenodo is the primary source.
- Zenodo rate limit: 133 requests/min per IP (`x-ratelimit-limit` header). The notebook stays at ≤ 100/min and fetches large byte spans: a few hundred requests, roughly the full 6 dB MIMII zips (≈ 32 GB) plus ≈ 6 GB of DCASE zips are transferred, and only the selected clips are kept (channel 0, int16; ≈ 6 GB in the Kaggle output).
- Attribution required (CC BY / BY-SA): cite the dataset papers and Zenodo DOIs. Share-alike applies to redistributing MIMII audio, which we do not do.

## Pretrained models (frozen; used for embeddings only)
| Model | Source | Licence | Check |
|---|---|---|---|
| PANNs CNN14 16 kHz (kong2020panns) | Zenodo 10.5281/zenodo.3987831, `Cnn14_16k_mAP=0.438.pth` (359 MB) | weights CC BY 4.0; code (qiuqiangkong/audioset_tagging_cnn) MIT | MD5 362fc5ff18f1d6ad2f6d464b45893f2c, checked by the notebook |
| AST (gong2021ast) | Hugging Face `MIT/ast-finetuned-audioset-10-10-0.4593` | BSD-3-Clause | commit f826b80d28226b62986cc218e5cec390b1096902; model.safetensors SHA-256 ae0c1e2a… |
| CLAP HTSAT-unfused (wu2023clap) | Hugging Face `laion/clap-htsat-unfused` | Apache-2.0 | latest at run time (revision logged by transformers) |
| ~~BEATs~~ | microsoft/unilm: checkpoints only on OneDrive share links | code MIT | **dropped**: no scriptable official download; unofficial HF mirrors not used |

All three models were pretrained on AudioSet (gemmeke2017audioset; labels CC BY 4.0, audio from YouTube). None was trained on the corpora above.
