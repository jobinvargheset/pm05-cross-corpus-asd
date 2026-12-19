"""Build push_control/pm05-control.ipynb and its metadata from pm05_asd.py (unchanged) and pm05_control.py. Uploads nothing."""
import os, json, nbformat as nbf
H = os.path.dirname(os.path.abspath(__file__)); O = f"{H}/push_control"; os.makedirs(O, exist_ok=True)
rd = lambda f: open(f"{H}/{f}", encoding="utf-8").read()
nb = nbf.v4.new_notebook(); C = nb.cells; code = lambda s: C.append(nbf.v4.new_code_cell(s))
C.append(nbf.v4.new_markdown_cell("""# PM-05 control run: new machine or new corpus?

Plan: `CONTROL_PLAN.md` (13 Dec 2026, written before this run; post hoc to the paper). **Settings:** GPU T4 x2, Internet On
(only to install one package). **Input:** the output of `pm05-asd-s2`, which holds the features and the finished main runs.
No audio is downloaded. Expected time: about 6.5 hours. If it stops early, add this notebook's own output as a second input and run again."""))
code("!pip install -q baycomp tabulate")
code("%%writefile /kaggle/working/pm05_asd.py\n" + rd("pm05_asd.py"))
code("%%writefile /kaggle/working/pm05_control.py\n" + rd("pm05_control.py"))
code("""import os, sys, time, subprocess, json, glob, torch
os.chdir("/kaggle/working")
os.environ["P05_T0"] = str(time.time()); os.environ["P05_GUARD_H"] = "10.5"   # no new jobs after 10.5 h
S = "/kaggle/working/pm05_control.py"; OUT = "/kaggle/working/results"
NG = torch.cuda.device_count(); print("GPUs:", NG); assert NG > 0, "switch on GPU T4 x2"
for step in ("--prepare", "--check"):          # --check stops everything if the main results are not reproduced
    r = subprocess.run([sys.executable, S, step], capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-3000:]); assert r.returncode == 0, f"{step} failed\"""")
code("""procs = [subprocess.Popen([sys.executable, S, "--worker", str(k)], env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(k)),
                          stdout=open(f"{OUT}/stdout_w{k}.txt", "w"), stderr=subprocess.STDOUT) for k in range(NG)]
n = len(json.load(open(f"{OUT}/jobs.json")))
while any(p.poll() is None for p in procs):
    time.sleep(300)
    print(time.strftime("%H:%M"), len(glob.glob(f"{OUT}/runs/*/metrics.json")), "of", n, "jobs done", flush=True)
print("".join(open(f"{OUT}/run_log.txt", encoding="utf-8").readlines()[-10:]))
print("FAILED:", [os.path.basename(f) for f in glob.glob("/tmp/p05work/claims/*.failed")] or "none")""")
code("""subprocess.run([sys.executable, S, "--analyse"], check=True)
from IPython.display import Markdown
display(Markdown(open(f"{OUT}/CONTROL_SUMMARY.md", encoding="utf-8").read()))""")
code("""import shutil, zipfile
shutil.rmtree(f"{OUT}/cache")                  # links to the attached input only
with zipfile.ZipFile("/kaggle/working/results_pm05_control.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), OUT))
print("results_pm05_control.zip", round(os.path.getsize("/kaggle/working/results_pm05_control.zip") / 1e6, 1), "MB")""")
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nb.metadata["kaggle"] = {"accelerator": "nvidiaTeslaT4", "isInternetEnabled": True, "isGpuEnabled": True}
nbf.validate(nb); nbf.write(nb, f"{O}/pm05-control.ipynb")
m = json.load(open(f"{H}/push_gpu_s2/kernel-metadata.json"))
m.update(id="jobinvarghese1/pm05-control", title="PM05 control", code_file="pm05-control.ipynb", kernel_sources=["jobinvarghese1/pm05-asd-s2"])
json.dump(m, open(f"{O}/kernel-metadata.json", "w"), indent=2); print("wrote", O)
