"""Build pm05_asd.ipynb (Kaggle, GPU T4 x2, Internet On) from pm05_asd.py. Run: python make_notebook.py"""
import os, nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))
script = open(os.path.join(HERE, "pm05_asd.py"), encoding="utf-8").read()
nb = nbf.v4.new_notebook(); C = nb.cells
C.append(nbf.v4.new_markdown_cell("""# PM-05: cross-corpus generalisation map for machine-sound anomaly detection

Pre-registered design: `PREREGISTRATION.md` (fixed 11 Dec 2026). **Settings:** Internet **On**; Accelerator **GPU T4 x2**
(or **None** for the optional CPU-only data session, see below). **No input dataset is needed**: the fixed subset of
MIMII (6 dB), MIMII DG and the DCASE 2022 part of ToyADMOS2 is read from Zenodo with HTTP range requests and every clip
is CRC32-checked.

Run all cells (Save Version → Save & Run All). If the session stops early, add this notebook's own output as an input
(Add Input → Your Work) and run again: cached audio, features and finished runs are reused."""))
C.append(nbf.v4.new_code_cell("!pip install -q baycomp scikit-posthocs tabulate"))
C.append(nbf.v4.new_code_cell("%%writefile /kaggle/working/pm05_asd.py\n" + script))
C.append(nbf.v4.new_code_cell("""import os, sys, time, subprocess, json, glob, torch
os.chdir("/kaggle/working")
os.environ["P05_T0"] = str(time.time())          # the 11 h time guard counts from here
SCRIPT = "/kaggle/working/pm05_asd.py"
NG = torch.cuda.device_count()
print("GPUs:", NG)
r = subprocess.run([sys.executable, SCRIPT, "--prepare"])
print(open("/kaggle/working/results/run_log.txt", encoding="utf-8").read()[-5000:])
assert r.returncode == 0, "prepare failed - see the log above"
if NG == 0:
    print("CPU-only session: data, log-mel and STAT features are cached in the output. Now start a GPU session "
          "(HOW_TO_RUN.md step 3) with this version's output attached as input. The remaining cells do nothing.")"""))
C.append(nbf.v4.new_code_cell("""if NG > 0:
    procs = [subprocess.Popen([sys.executable, SCRIPT, "--embed", str(k), "--nworkers", str(NG)],
                              env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(k)),
                              stdout=open(f"/kaggle/working/results/stdout_embed{k}.txt", "w"), stderr=subprocess.STDOUT)
             for k in range(NG)]
    for p in procs: p.wait()
    print("".join(open("/kaggle/working/results/run_log.txt", encoding="utf-8").readlines()[-8:]))
    missing = [m for m in ("panns", "ast", "clap") if not os.path.exists(f"/kaggle/working/results/cache/emb_{m}.npy")]
    assert not missing, f"embeddings missing: {missing} - see results/stdout_embed*.txt\""""))
C.append(nbf.v4.new_code_cell("""if NG > 0:
    if NG < 2: print("WARNING: fewer than 2 GPUs - this will take about twice as long.")
    procs = [subprocess.Popen([sys.executable, SCRIPT, "--worker", str(k), "--nworkers", str(NG)],
                              env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(k)),
                              stdout=open(f"/kaggle/working/results/stdout_w{k}.txt", "w"), stderr=subprocess.STDOUT)
             for k in range(NG)]
    jobs = json.load(open("/kaggle/working/results/jobs.json"))
    while any(p.poll() is None for p in procs):
        time.sleep(300)
        done = len(glob.glob("/kaggle/working/results/runs/*/metrics.json"))
        print(time.strftime("%H:%M"), f"{done}/{len(jobs)} runs done", flush=True)
    print("".join(open("/kaggle/working/results/run_log.txt", encoding="utf-8").readlines()[-10:]))
    fails = glob.glob("/tmp/p05work/claims/*.failed")
    print("FAILED jobs:", [os.path.basename(f) for f in fails] or "none")"""))
C.append(nbf.v4.new_code_cell("""if NG > 0:
    subprocess.run([sys.executable, SCRIPT, "--analyse"], check=True)
    from IPython.display import Markdown
    display(Markdown(open("/kaggle/working/results/SUMMARY.md", encoding="utf-8").read()))"""))
C.append(nbf.v4.new_code_cell("""import zipfile
# The zip to send back: everything except the bulky cache (audio, log-mel, embeddings), which stays in the output
# for resuming. The manifest and clip list are small and included.
with zipfile.ZipFile("/kaggle/working/results_pm05.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk("/kaggle/working/results"):
        for f in files:
            p = os.path.join(root, f); rel = os.path.relpath(p, "/kaggle/working/results")
            if rel.startswith("cache") and f not in ("MANIFEST.csv", "clips.csv"):
                continue
            z.write(p, rel)
print("Download results_pm05.zip from the Output tab", round(os.path.getsize("/kaggle/working/results_pm05.zip") / 1e6, 1), "MB")"""))
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nb.metadata["kaggle"] = {"accelerator": "nvidiaTeslaT4", "isInternetEnabled": True, "isGpuEnabled": True}
nbf.write(nb, os.path.join(HERE, "pm05_asd.ipynb"))
print("wrote pm05_asd.ipynb with", len(C), "cells")
