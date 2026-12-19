# PM-05 control run: is the loss caused by the corpus or by the machine?

Written 13 Dec 2026, **before any control job was run**. Author: Jobin Varghese. Status: waiting for the author's approval to run.

**This run is post hoc to the paper.** The main results and the review of Draft 1 were already known, and so were the results of Wichern et al. (2021). Only the control results are unknown. The paper must say this. Any later change goes in `DEVIATIONS.md`.

## 1. Why
In the main study, the cross-corpus condition (CC) changes the machine, the room, the noise and the corpus together. So we cannot say which of them causes the loss. Wichern et al. found that an autoencoder loses much of its AUC on unseen machines inside one data set. A master's thesis (Malaxianaki, 2024) did not.

## 2. Conditions
The test clips are always those of the main study.

| Name | Normal training clips | Targets |
|---|---|---|
| **IN** (done) | the target's own domain, with the target machine | all |
| **UNIT** (new) | the other three machine IDs of the same type in MIMII; the target ID is left out | 16 MIMII sections |
| **CC** (done) | the same machine type in the other corpus | fan, slider, valve |
| **CC-noaux** (new, CLF-OE only) | as CC, but no auxiliary classes from the target's own corpus | 6 domains, 21 sections |

- **UNIT and CC have the same amount of training data** for MIMII targets: 3 sections × 270 = 810 clips.
- The UNIT clips are exactly the IN clips of the same seed, minus the target ID. CLF-OE gets the same auxiliary clips as in IN.
- **MIMII only.** A MIMII section is one machine ID. A MIMII DG section is a recording scenario and not always one machine.
- **STAT-LN** (new detector variant): STAT-kNN after subtracting each clip's mean level in dB. This removes differences in recording gain. Run in IN, UNIT, CC and LOTO.

Detectors, settings, test clips, metrics and code are those of `PREREGISTRATION.md`. Nothing is tuned.

## 3. Seeds and jobs

| Part | Seeds | Jobs | GPU minutes (from measured job times) |
|---|---|---|---|
| kNN detectors and STAT-LN, all conditions | 0–9 | 440 | a few |
| AE, UNIT | 0–9 | 160 | 134 |
| CLF-OE, UNIT | 0–4 | 80 | 440 |
| CLF-OE, CC-noaux | 0–4 | 30 | 165 |
| Repeat of one AE and one CLF-OE job from the main run | 0 | 2 | 6 |

Total about 745 GPU minutes, so **about 6.5 hours on two GPUs**. The earlier figure of 4 hours was too low.

**Why five seeds for CLF-OE:** ten would take about 11.5 hours. In the finished runs, seeds 0–4 and seeds 5–9 gave mean drops of 0.561 and 0.544 on the 12 MIMII sections, while the standard deviation between sections was 0.22. The sections, not the seeds, set the precision. CLF-OE is compared with seeds 0–4 of the finished runs only.

The jobs run in the order of the table, so the main question is answered first if the session stops early.

## 4. Questions and rules, fixed now
Statistics as in the main study: seed-averaged AUC per section, Bayesian signed-rank test, practical equality ±0.01 AUC, "credible" means a posterior probability above 0.95, and 95 % bootstrap intervals over sections.

**C1, machine loss:** IN − UNIT. **C2, remaining loss:** UNIT − CC. Both use the same 12 sections (fan, slider, valve) and are the main questions.

| Result for a detector | What the paper may say |
|---|---|
| C1 credible, C2 credible | A new machine already costs AUC, and the other corpus costs more |
| C1 credible, C2 practically equal (P within ±0.01 > 0.95) | The loss is explained by the new machine; the corpus adds nothing measurable |
| C1 credible, C2 neither | A new machine costs AUC; whether the corpus adds to it is **open** |
| C1 not credible, C2 credible | No loss shown for a new machine; the loss comes with the other corpus |
| C2 credible in the opposite direction | Another corpus was better than other machines of the same corpus; report as it is |
| Anything else | Inconclusive |

- A statement about "the detectors" needs the same result in at least five of six. Otherwise we report each detector.
- We also give the share (IN − UNIT) / (IN − CC) with its interval. It is descriptive.
- "Corpus" in C2 still means room, noise, SNR, microphone and machine model together. This run does not separate them.

**C3, auxiliary classes (CLF-OE):** CC-noaux against CC on 21 sections, seeds 0–4. If CC-noaux is credibly higher, part of CLF-OE's loss came from its target-corpus auxiliary classes, and the paper says so next to the CLF-OE results. We also report MIMII slider id_00 (0.02 in the main run). **Limit:** CC-noaux also has fewer auxiliary clips (4,860 instead of 8,100) and 18 instead of 30 auxiliary sections, so a difference could come partly from the amount.

**C4, recording level:** STAT-LN against STAT-kNN on AUC after transfer in CC (21 sections). If STAT-LN is credibly higher, gain differences explain part of the loss of STAT-kNN. This says nothing about the AE or CLF-OE.

**Also reported, without a rule:** C1 with pump added (16 sections), partial AUC, k = 5, results by machine type, and the number of UNIT results above and below 0.42–0.58.

## 5. Precision that we can expect
Twelve sections from three machine types are few. With the spread seen in the main run (SD 0.13 to 0.22 between sections), an interval for a mean difference will be about ±0.07 to ±0.12. A large machine loss will show. **A small extra loss from the corpus may stay open**, and "practically equal" is unlikely to be reached. Sections of one type are also not fully independent.

## 6. Checks built into the notebook
1. The kNN results for IN, CC and LOTO are computed again and must match the main run (largest AUC difference below 0.005). If not, the notebook stops before training.
2. One AE job and one CLF-OE job from the main run are repeated and the differences are shown. GPU training is not bit-exact, so this is not a stop rule.
3. The code asserts that no clip of the left-out machine is in the training or auxiliary clips, and that CC-noaux has no auxiliary clip from the target's corpus.

## 7. What goes into the paper
All results are reported, whatever they show. The control becomes one new subsection, one table and a changed limitation. The three planned hypotheses (H1 to H3) and their results do not change.

## 8. Local test (13 Dec 2026, synthetic features only, not a result)
- All 166 test jobs finished and the analysis ran to the end. A second session found all finished jobs again.
- With shuffled embeddings, the check stopped the run before training, as it should.
- STAT-LN did not change when each clip got a random gain.
- On the real clip list, UNIT has 810 training clips for every MIMII target (the same as CC), and the left-out machine is never included.
- Not tested: the GPU run on Kaggle itself.
