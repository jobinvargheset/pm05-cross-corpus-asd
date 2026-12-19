"""PM-05: cross-corpus / cross-machine-type generalisation map for machine-sound anomaly detection.
Design: ../PREREGISTRATION.md (fixed 11 Dec 2026, before any run). Author: Jobin Varghese.

Stages (run in this order by the notebook; every stage is resumable):
  --prepare                 read the fixed subset from Zenodo zips by HTTP range (CRC-checked), cache audio and log-mel,
                            write clips.csv, MANIFEST.csv and jobs.json
  --embed K --nworkers N    frozen pretrained embeddings (PANNs CNN14-16k, AST, CLAP), split over N GPUs
  --worker K --nworkers N   claim and run jobs (AE, CLF-OE, kNN detectors)
  --analyse                 pre-specified statistics -> results/SUMMARY.md, analysis CSVs and figures

Environment: P05_OUT, P05_WORK, P05_INPUT (default /kaggle/input), P05_SMOKE=1 (tiny CPU test),
P05_T0 (time-guard origin), P05_GUARD_H (default 11.0), P05_THREADS (CPU threads, default all).
"""
import os, io, re, sys, json, glob, math, time, zlib, random, argparse, traceback, shutil, hashlib, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd

SMOKE = os.environ.get("P05_SMOKE") == "1"
KAGGLE = os.path.isdir("/kaggle/working")
OUT = os.environ.get("P05_OUT") or ("/kaggle/working/results" if KAGGLE else os.path.abspath("results"))
WORK = os.environ.get("P05_WORK") or ("/tmp/p05work" if KAGGLE else os.path.abspath("work"))
INPUT = os.environ.get("P05_INPUT") or "/kaggle/input"
T0 = float(os.environ.get("P05_T0", time.time()))
GUARD_H = float(os.environ.get("P05_GUARD_H", "11.0"))
CACHE = f"{OUT}/cache"
for d in (OUT, WORK, CACHE, f"{OUT}/runs", f"{WORK}/claims"):
    os.makedirs(d, exist_ok=True)
if os.environ.get("P05_THREADS"):
    os.environ.setdefault("OMP_NUM_THREADS", os.environ["P05_THREADS"])

# ---------------------------------------------------------------- fixed design constants (PREREGISTRATION.md)
SR, CLIP = 16000, 160000
N_MELS, N_FFT, HOP = 128, 1024, 512
N_FRAMES = CLIP // HOP + 1                                   # 313
SUBSET_SEED = 20261211
SEEDS = [0, 1] if SMOKE else list(range(10))
AE_STEPS, AE_BS = (60, 256) if SMOKE else (10000, 1024)
CLF_STEPS, CLF_BS, CLF_CROP = (20, 8, 128) if SMOKE else (3000, 64, 256)
SUB_FRAC = 0.9
MMD_N, MMD_PERM = (40, 50) if SMOKE else (500, 500)
PRETRAINED = os.environ.get("P05_PRETRAINED", "panns,ast,clap").split(",")   # all three in the real run
KNN_METHODS = ["stat"] + PRETRAINED
METHODS = ["ae", "clf"] + KNN_METHODS
METHOD_NAMES = {"ae": "AE", "clf": "CLF-OE", "stat": "STAT-kNN", "panns": "PANNs-kNN", "ast": "AST-kNN", "clap": "CLAP-kNN"}
FAMILY = {"ae": "A", "clf": "B", "panns": "C", "ast": "C", "clap": "C", "stat": "ref"}

ZEN_MIMII = "https://zenodo.org/records/3384388/files/{}?download=1"
ZEN_DCASE = "https://zenodo.org/records/6355122/files/{}?download=1"
ZIP_MD5 = {  # Zenodo-published MD5 of each whole zip (recorded; whole zips are not downloaded)
    "6_dB_fan.zip": "0890f7d3c2fd8448634e69ff1d66dd47", "6_dB_pump.zip": "a09ba6060c10fc09cd4c8770213b0b9f",
    "6_dB_slider.zip": "838c2b3441858359c4704ef13a1b27ff", "6_dB_valve.zip": "fe5fb7c337cd701b1d31dc641e621892",
    "dev_fan.zip": "a1a9b488934a82426bacc933d87aacde", "dev_valve.zip": "1da37b2e82942dfba720984541e2ef60",
    "dev_slider.zip": "8c3a5466cf53e54872fd94998a67bfac", "dev_bearing.zip": "6381a00f9efc0ced779c8ad847e4ff59",
    "dev_gearbox.zip": "c165dfef8c404256bd719c6fe1f7036f", "dev_ToyCar.zip": "1ccca43751353e516ee7d6d55457c705",
    "dev_ToyTrain.zip": "17e5b8cae15ccb630a5c533551bc93b5"}
# domain -> (corpus, machine type, url template, zip name)
DOMAINS = {
    "MIMII-fan": ("MIMII", "fan", ZEN_MIMII, "6_dB_fan.zip"), "MIMII-pump": ("MIMII", "pump", ZEN_MIMII, "6_dB_pump.zip"),
    "MIMII-slider": ("MIMII", "slider", ZEN_MIMII, "6_dB_slider.zip"), "MIMII-valve": ("MIMII", "valve", ZEN_MIMII, "6_dB_valve.zip"),
    "DG-fan": ("DG", "fan", ZEN_DCASE, "dev_fan.zip"), "DG-valve": ("DG", "valve", ZEN_DCASE, "dev_valve.zip"),
    "DG-slider": ("DG", "slider", ZEN_DCASE, "dev_slider.zip"), "DG-bearing": ("DG", "bearing", ZEN_DCASE, "dev_bearing.zip"),
    "DG-gearbox": ("DG", "gearbox", ZEN_DCASE, "dev_gearbox.zip"),
    "TOY-ToyCar": ("TOY", "ToyCar", ZEN_DCASE, "dev_ToyCar.zip"), "TOY-ToyTrain": ("TOY", "ToyTrain", ZEN_DCASE, "dev_ToyTrain.zip")}
if SMOKE:   # enough for IN, CC (fan, valve both ways) and LOTO
    DOMAINS = {k: v for k, v in DOMAINS.items() if k in ("MIMII-fan", "MIMII-valve", "DG-fan", "DG-valve", "DG-bearing", "TOY-ToyCar")}
N_TRAIN, N_TEST_MIMII = (6, 3) if SMOKE else (300, 100)
SMOKE_SECTIONS = 2
SMOKE_DG_TEST = 2           # per (source/target, normal/anomaly) in smoke


def log(*a):
    s = time.strftime("%H:%M:%S") + f" [{(time.time() - T0) / 3600:.2f}h] " + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(f"{OUT}/run_log.txt", "a", encoding="utf-8") as f:
        f.write(s + "\n")


# =====================================================================================================
# Reading members of a remote zip with HTTP range requests (no full download)
# =====================================================================================================
import threading, struct, collections
_RL_LOCK, _RL_T = threading.Lock(), collections.deque()
RATE_PER_MIN = 100                       # Zenodo allows 133 requests/min per IP (x-ratelimit-limit); stay below


def _rate_wait():
    while True:
        with _RL_LOCK:
            now = time.time()
            while _RL_T and now - _RL_T[0] > 60:
                _RL_T.popleft()
            if len(_RL_T) < RATE_PER_MIN:
                _RL_T.append(now); return
            wait = 60 - (now - _RL_T[0]) + 0.1
        time.sleep(wait)


class _CurlResp:
    def __init__(self, url, rng):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as td:
            h, b = f"{td}/h", f"{td}/b"
            subprocess.run(["curl", "-s", "-L", "-m", "900", "-r", rng, "-D", h, "-o", b, url], check=True)
            self.content = open(b, "rb").read(); hdr = open(h, encoding="latin-1", newline="").read().split("\r\n\r\n")
            last = [x for x in hdr if x.strip()][-1].split("\r\n")
        self.status_code = int(last[0].split()[1])
        self.headers = {k.strip().title(): v.strip() for k, v in (l.split(":", 1) for l in last[1:] if ":" in l)}
        self.url = url


def http_range(ses, url, start, end):
    """GET bytes [start, end] with rate limiting, Retry-After on 429 and exponential back-off.
    P05_CURL=1 uses the curl binary instead of Python requests (for networks that intercept Python TLS; local only)."""
    for k in range(10):
        _rate_wait()
        try:
            if os.environ.get("P05_CURL") == "1":
                r = _CurlResp(url, f"{start}-{end}")
            else:
                r = ses.get(url, headers={"Range": f"bytes={start}-{end}"}, timeout=600, allow_redirects=True)
            if r.status_code == 206 and len(r.content) == end - start + 1:
                return r
            if r.status_code == 429:
                log(f"HTTP 429 from Zenodo, waiting {r.headers.get('Retry-After', 60)} s")
                time.sleep(float(r.headers.get("Retry-After", 60)) + 1); continue
            raise IOError(f"HTTP {r.status_code}, {len(r.content)} bytes")
        except Exception as e:
            if k == 9:
                raise
            log(f"retry {k + 1} for bytes {start}-{end}: {e}")
            time.sleep(min(120, 2 ** k))


class HttpFile(io.RawIOBase):
    """Seekable read-only view of a remote file (only used to read a zip's central directory)."""
    def __init__(self, url):
        import requests
        self.ses = requests.Session(); self.pos = 0
        r = http_range(self.ses, url, 0, 0)
        self.size = int(r.headers["Content-Range"].split("/")[1]); self.url = r.url

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        if n == 0 or self.pos >= self.size:
            return b""
        end = min(self.size, self.pos + n) - 1
        b = http_range(self.ses, self.url, self.pos, end).content
        self.pos += len(b)
        return b

    def readinto(self, buf):
        d = self.read(len(buf)); buf[:len(d)] = d
        return len(d)


def fetch_members(url, size, infos, max_gap, max_span, nthreads, on_member):
    """Fetch the selected zip members in a few large byte spans (coalescing members less than max_gap apart),
    parse each local header, inflate, and check the CRC32 from the central directory."""
    import requests
    infos = sorted(infos, key=lambda i: i.header_offset); spans, cur = [], []
    for i in infos:
        if cur and (i.header_offset - (cur[-1].header_offset + cur[-1].compress_size) > max_gap
                    or i.header_offset + i.compress_size - cur[0].header_offset > max_span):
            spans.append(cur); cur = []
        cur.append(i)
    if cur:
        spans.append(cur)

    def one(span):
        ses = requests.Session()
        st = span[0].header_offset
        en = min(size - 1, span[-1].header_offset + 30 + len(span[-1].orig_filename.encode()) + 4096 + span[-1].compress_size)
        buf = http_range(ses, url, st, en).content
        for i in span:
            o = i.header_offset - st
            sig, _, _, meth, _, _, _, _, _, nlen, elen = struct.unpack("<IHHHHHIIIHH", buf[o:o + 30])
            assert sig == 0x04034B50, f"bad local header for {i.filename}"
            d = buf[o + 30 + nlen + elen: o + 30 + nlen + elen + i.compress_size]
            raw = zlib.decompress(d, -15) if meth == 8 else (d if meth == 0 else None)
            assert raw is not None, f"unsupported compression {meth}"
            if zlib.crc32(raw) & 0xFFFFFFFF != i.CRC:
                raise zipfile.BadZipFile(f"CRC32 mismatch for {i.filename}")
            on_member(i.filename, raw)
        return st, en
    with ThreadPoolExecutor(nthreads) as ex:
        got = list(ex.map(one, spans))
    return len(spans), sum(e - s + 1 for s, e in got)


def open_remote_zip(url):
    return zipfile.ZipFile(io.BufferedReader(HttpFile(url), 1 << 22))


def decode_wav(b):
    from scipy.io import wavfile
    sr, x = wavfile.read(io.BytesIO(b))
    assert sr == SR, f"unexpected sample rate {sr}"
    if x.ndim == 2:
        x = x[:, 0]                                            # MIMII: channel 0 of 8
    x = x.astype(np.int16)
    out = np.zeros(CLIP, np.int16); out[:min(CLIP, len(x))] = x[:CLIP]
    return out


# =====================================================================================================
# Subset selection (fixed, seed 20261211)
# =====================================================================================================
MIMII_RE = re.compile(r"/(id_\d\d)/(normal|abnormal)/[^/]+\.wav$")
DG_RE = re.compile(r"/(train|test)/section_(\d\d)_(source|target)_(train|test)_(normal|anomaly)_\d+.*\.wav$")


def select(dom, infos):
    corpus = DOMAINS[dom][0]; rng = np.random.default_rng(SUBSET_SEED + zlib.crc32(dom.encode()))
    rows = []
    if corpus == "MIMII":
        g = {}
        for i in infos:
            m = MIMII_RE.search(i.filename)
            if m:
                g.setdefault((m.group(1), m.group(2)), []).append(i)
        secs = sorted({k[0] for k in g})[: (SMOKE_SECTIONS if SMOKE else None)]
        for s in secs:
            nor = sorted(g[(s, "normal")], key=lambda i: i.filename); ab = sorted(g[(s, "abnormal")], key=lambda i: i.filename)
            nor = [nor[j] for j in rng.permutation(len(nor))]; ab = [ab[j] for j in rng.permutation(len(ab))]
            nt = min(N_TEST_MIMII, len(ab))
            for i in nor[:N_TRAIN]:
                rows.append((i, s, "train", 0, "na"))
            for i in nor[N_TRAIN:N_TRAIN + nt]:
                rows.append((i, s, "test", 0, "na"))
            for i in ab[:nt]:
                rows.append((i, s, "test", 1, "na"))
    else:
        g = {}
        for i in infos:
            m = DG_RE.search(i.filename)
            if m:
                _, sec, dd, split, lab = m.groups()
                g.setdefault((sec, dd, split, lab), []).append(i)
        secs = sorted({k[0] for k in g})[: (SMOKE_SECTIONS if SMOKE else None)]
        for s in secs:
            tr = sorted(g[(s, "source", "train", "normal")], key=lambda i: i.filename)
            for j in rng.permutation(len(tr))[:N_TRAIN]:
                rows.append((tr[j], f"section_{s}", "train", 0, "source"))
            for dd in ("source", "target"):
                for lab, y in (("normal", 0), ("anomaly", 1)):
                    L = sorted(g[(s, dd, "test", lab)], key=lambda i: i.filename)
                    if SMOKE:
                        L = [L[j] for j in rng.permutation(len(L))[:SMOKE_DG_TEST]]
                    for i in L:
                        rows.append((i, f"section_{s}", "test", y, dd))
    return rows


def fetch_domain(dom):
    corpus, mtype, tmpl, zname = DOMAINS[dom]
    url = tmpl.format(zname)
    npy, man = f"{CACHE}/audio_{dom}.npy", f"{CACHE}/audio_{dom}.csv"
    for f in (npy, man):
        p = find_cached(os.path.basename(f))
        if p and not os.path.exists(f):
            shutil.copy(p, f)
    if os.path.exists(npy) and os.path.exists(man):
        return pd.read_csv(man)
    hf = HttpFile(url); z = zipfile.ZipFile(io.BufferedReader(hf, 1 << 22))
    rows = select(dom, z.infolist())
    log(f"{dom}: {len(rows)} clips selected from {zname} ({len(z.infolist())} members)")
    names = [r[0].filename for r in rows]; audio = {}
    t = time.time()

    def keep(name, raw):
        audio[name] = decode_wav(raw)
    # smoke: tiny spans (few members, spread out); full run: big spans (few requests, Zenodo rate limit)
    nspan, nbytes = fetch_members(hf.url, hf.size, [r[0] for r in rows], (3 << 20) if SMOKE else (48 << 20),
                                  (8 << 20) if SMOKE else (384 << 20), 2 if SMOKE else 6, keep)
    X = np.stack([audio[n] for n in names])
    df = pd.DataFrame({"member": names, "zip": zname, "zenodo_url": url.split("?")[0],
                       "size": [r[0].file_size for r in rows], "crc32": [f"{r[0].CRC:08x}" for r in rows],
                       "domain": dom, "corpus": corpus, "mtype": mtype, "section": [r[1] for r in rows],
                       "split": [r[2] for r in rows], "label": [r[3] for r in rows], "dg_domain": [r[4] for r in rows]})
    np.save(npy, X); df.to_csv(man, index=False)
    log(f"{dom}: {len(names)} clips, CRC32 ok, {nspan} range requests, {nbytes / 1e9:.2f} GB transferred in "
        f"{(time.time() - t) / 60:.1f} min; sha256(int16 ch0) {hashlib.sha256(X.tobytes()).hexdigest()}")
    return df


# =====================================================================================================
# Log-mel front end (torch only; HTK-style triangular mel filters, power spectrum, 10*log10)
# =====================================================================================================
def mel_fb(sr=SR, n_fft=N_FFT, n_mels=N_MELS, fmin=0.0, fmax=None):
    fmax = fmax or sr / 2
    hz2mel = lambda f: 2595 * np.log10(1 + f / 700.0); mel2hz = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = mel2hz(np.linspace(hz2mel(fmin), hz2mel(fmax), n_mels + 2))
    freqs = np.linspace(0, sr / 2, n_fft // 2 + 1); fb = np.zeros((n_mels, len(freqs)), np.float32)
    for m in range(n_mels):
        lo, c, hi = pts[m], pts[m + 1], pts[m + 2]
        fb[m] = np.maximum(0, np.minimum((freqs - lo) / (c - lo + 1e-9), (hi - freqs) / (hi - c + 1e-9)))
    return fb


def logmel_batch(x_int16, dev):
    import torch
    x = torch.as_tensor(x_int16, device=dev).float() / 32768.0
    S = torch.stft(x, N_FFT, HOP, window=torch.hann_window(N_FFT, device=dev), center=True, return_complex=True).abs() ** 2
    M = torch.matmul(torch.as_tensor(mel_fb(), device=dev), S)
    return 10 * torch.log10(M + 1e-10)                         # (B, 128, 313)


# =====================================================================================================
# Prepare
# =====================================================================================================
def find_cached(name):
    for p in (f"{CACHE}/{name}", *glob.glob(f"{INPUT}/**/cache/{name}", recursive=True)):
        if os.path.exists(p):
            return p
    return None


def load_audio():
    df = pd.read_csv(f"{CACHE}/clips.csv")
    X = np.concatenate([np.load(f"{CACHE}/audio_{d}.npy") for d in df.domain.unique()])
    assert len(X) == len(df)
    return df, X


def prepare():
    import torch
    for f in ["clips.csv", "MANIFEST.csv", "logmel.npy", "stat.npy"] + [f"emb_{m}.npy" for m in PRETRAINED]:
        p = find_cached(f)
        if p and not os.path.exists(f"{CACHE}/{f}"):
            shutil.copy(p, f"{CACHE}/{f}"); log(f"resumed cache file {f} from an attached earlier output")
    if True:                      # audio is cached per domain in results/cache: only what is missing is fetched
        t = time.time(); parts = []
        for dom in DOMAINS:
            parts.append(fetch_domain(dom))
        man = pd.concat(parts, ignore_index=True)
        man.to_csv(f"{CACHE}/MANIFEST.csv", index=False)
        clips = man[["domain", "corpus", "mtype", "section", "split", "label", "dg_domain", "member"]].copy()
        clips.insert(0, "idx", np.arange(len(clips)))
        if os.path.exists(f"{CACHE}/clips.csv"):
            old = pd.read_csv(f"{CACHE}/clips.csv")
            assert (old.member.values == clips.member.values).all(), "subset differs from the cached one"
        clips.to_csv(f"{CACHE}/clips.csv", index=False)
        log(f"audio ready: {len(clips)} clips in {(time.time() - t) / 60:.1f} min")
    clips = pd.read_csv(f"{CACHE}/clips.csv")
    if not os.path.exists(f"{CACHE}/logmel.npy"):
        _, X = load_audio(); dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        L = np.lib.format.open_memmap(f"{CACHE}/logmel.npy", "w+", np.float16, (len(X), N_MELS, N_FRAMES))
        for a in range(0, len(X), 64):
            with torch.no_grad():
                L[a:a + 64] = logmel_batch(X[a:a + 64], dev).cpu().numpy().astype(np.float16)
        L.flush(); del L
        log("log-mel cached")
    if not os.path.exists(f"{CACHE}/stat.npy"):
        Lm = np.load(f"{CACHE}/logmel.npy", mmap_mode="r")
        np.save(f"{CACHE}/stat.npy", np.concatenate([stat_feats(np.asarray(Lm[a:a + 256])) for a in range(0, len(Lm), 256)]))
        log("STAT features cached")
    summ = clips.groupby(["domain", "split", "dg_domain", "label"]).size().unstack("label", fill_value=0)
    log("clips per domain/split:\n" + summ.to_string())
    jobs = []
    for cond, dom, _ in conditions(clips):
        for s in SEEDS:
            for m in ("ae", "clf", "knn"):
                jobs.append(dict(id=f"{m}__{cond}__{dom}__s{s}", method=m, cond=cond, target=dom, seed=s))
    json.dump(jobs, open(f"{OUT}/jobs.json", "w"), indent=0)
    json.dump(dict(smoke=SMOKE, domains=list(DOMAINS), seeds=SEEDS, ae_steps=AE_STEPS, clf_steps=CLF_STEPS,
                   n_train=N_TRAIN, zip_md5=ZIP_MD5), open(f"{OUT}/data.json", "w"), indent=1)
    log(f"{len(jobs)} jobs")
    n = 0
    for m in glob.glob(f"{INPUT}/**/runs/*/metrics.json", recursive=True):
        dst = f"{OUT}/runs/{os.path.basename(os.path.dirname(m))}"
        if not os.path.exists(f"{dst}/metrics.json"):
            shutil.copytree(os.path.dirname(m), dst, dirs_exist_ok=True); n += 1
    if n:
        log(f"resumed {n} finished runs from an attached earlier output")


def conditions(clips):
    """(condition, target domain, source domains) per PREREGISTRATION §3."""
    doms = list(dict.fromkeys(clips.domain)); typ = {d: clips[clips.domain == d].mtype.iloc[0] for d in doms}
    corp = {d: clips[clips.domain == d].corpus.iloc[0] for d in doms}
    out = []
    for d in doms:
        out.append(("IN", d, [d]))
    for d in doms:
        if corp[d] in ("MIMII", "DG"):
            other = [e for e in doms if typ[e] == typ[d] and corp[e] in ("MIMII", "DG") and corp[e] != corp[d]]
            if other:
                out.append(("CC", d, other))
    for d in doms:
        src = [e for e in doms if typ[e] != typ[d]]
        out.append(("LOTO", d, src))
    return out


def source_sets(clips, cond, target, seed):
    """Seeded 90 % subsample (per domain × section) of the source normals S, and (CLF only) the auxiliary pool."""
    src = next(s for c, d, s in conditions(clips) if c == cond and d == target)
    t = clips[clips.domain == target].mtype.iloc[0]
    rng = np.random.default_rng(1000 + seed)
    tr = clips[(clips.split == "train") & (clips.label == 0)]

    def sub(df):
        keep = []
        for _, g in df.groupby(["domain", "section"], sort=True):
            idx = g.idx.values; keep.append(np.sort(rng.choice(idx, max(1, int(round(SUB_FRAC * len(idx)))), replace=False)))
        return np.concatenate(keep) if keep else np.array([], int)
    S = sub(tr[tr.domain.isin(src)])
    aux = sub(tr[(tr.mtype != t) & ~tr.domain.isin(src)])
    assert not clips.loc[S].mtype.eq(t).any() or cond != "LOTO"
    assert not clips.loc[aux].mtype.eq(t).any() if len(aux) else True
    if cond != "IN":
        assert target not in set(clips.loc[S].domain) and target not in set(clips.loc[aux].domain) if len(aux) else True
    return S, aux


# =====================================================================================================
# Pretrained embeddings (frozen)
# =====================================================================================================
def cnn14_16k():
    """PANNs CNN14 (Kong et al. 2020), architecture re-written from qiuqiangkong/audioset_tagging_cnn (MIT licence).
    The STFT and mel kernels are loaded from the checkpoint itself (as torchlibrosa stores them), so torchlibrosa is
    not needed."""
    import torch, torch.nn as nn, torch.nn.functional as F

    class ConvBlock(nn.Module):
        def __init__(self, i, o):
            super().__init__()
            self.conv1 = nn.Conv2d(i, o, 3, 1, 1, bias=False); self.conv2 = nn.Conv2d(o, o, 3, 1, 1, bias=False)
            self.bn1 = nn.BatchNorm2d(o); self.bn2 = nn.BatchNorm2d(o)

        def forward(self, x, pool):
            x = F.relu_(self.bn2(self.conv2(F.relu_(self.bn1(self.conv1(x))))))
            return F.avg_pool2d(x, pool)

    class Cnn14(nn.Module):
        def __init__(self):
            super().__init__()
            self.conv_real = nn.Parameter(torch.zeros(257, 1, 512), requires_grad=False)
            self.conv_imag = nn.Parameter(torch.zeros(257, 1, 512), requires_grad=False)
            self.melW = nn.Parameter(torch.zeros(257, 64), requires_grad=False)
            self.bn0 = nn.BatchNorm2d(64)
            ch = [1, 64, 128, 256, 512, 1024, 2048]
            self.blocks = nn.ModuleList([ConvBlock(ch[k], ch[k + 1]) for k in range(6)])
            self.fc1 = nn.Linear(2048, 2048)

        def forward(self, wav):                                # wav (B, T) float in [-1, 1], 16 kHz
            x = F.pad(wav[:, None, :], (256, 256), mode="reflect")
            re_, im = F.conv1d(x, self.conv_real, stride=160), F.conv1d(x, self.conv_imag, stride=160)
            x = (re_ ** 2 + im ** 2).transpose(1, 2)            # (B, frames, 257)
            x = 10 * torch.log10(torch.clamp(x @ self.melW, min=1e-10))[:, None]   # (B,1,frames,64)
            x = self.bn0(x.transpose(1, 3)).transpose(1, 3)
            for k, b in enumerate(self.blocks):
                x = b(x, (2, 2) if k < 5 else (1, 1))
            x = x.mean(3)
            x = x.max(2)[0] + x.mean(2)
            return F.relu_(self.fc1(x))                         # 2048-d embedding (eval mode: no dropout)

    m = Cnn14()
    return m


def load_panns(dev):
    import torch, requests
    p, want = f"{WORK}/Cnn14_16k_mAP=0.438.pth", "362fc5ff18f1d6ad2f6d464b45893f2c"
    url = "https://zenodo.org/records/3987831/files/Cnn14_16k_mAP%3D0.438.pth?download=1"
    for k in range(6):
        if os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() == want:
            break
        _rate_wait()
        try:   # Zenodo sometimes answers with an HTML page (rate limit): check type, size and MD5, retry
            with requests.get(url, stream=True, timeout=600) as r:
                ok = r.status_code == 200 and "html" not in r.headers.get("content-type", "")
                if ok:
                    with open(p, "wb") as f:
                        for c in r.iter_content(1 << 22):
                            f.write(c)
                else:
                    log(f"PANNs download: HTTP {r.status_code} {r.headers.get('content-type')}, retrying")
                    time.sleep(float(r.headers.get("Retry-After", 60)))
        except Exception as e:
            log(f"PANNs download failed ({e}), retrying"); time.sleep(30)
    md5 = hashlib.md5(open(p, "rb").read()).hexdigest()
    assert md5 == want, f"PANNs checkpoint MD5 mismatch {md5}"
    sd = torch.load(p, map_location="cpu", weights_only=False)["model"]
    new = {}
    for k, v in sd.items():
        k2 = (k.replace("spectrogram_extractor.stft.conv_real.weight", "conv_real")
               .replace("spectrogram_extractor.stft.conv_imag.weight", "conv_imag")
               .replace("logmel_extractor.melW", "melW"))
        k2 = re.sub(r"^conv_block(\d)\.", lambda m: f"blocks.{int(m.group(1)) - 1}.", k2)
        new[k2] = v
    m = cnn14_16k()
    missing, unexpected = m.load_state_dict(new, strict=False)
    assert not missing, f"PANNs missing keys {missing}"
    assert set(unexpected) <= {"fc_audioset.weight", "fc_audioset.bias"}, f"unexpected {unexpected}"
    log(f"PANNs CNN14-16k loaded (md5 ok)")
    return m.to(dev).eval()


def embed(k, n):
    import torch
    from scipy.signal import resample_poly
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    todo = [m for i, m in enumerate(PRETRAINED) if i % n == k and not os.path.exists(f"{CACHE}/emb_{m}.npy")]
    if not todo:
        return
    df, X = load_audio()
    bs = 4 if SMOKE else 32
    for name in todo:
        t = time.time(); E = []
        if name == "panns":
            model = load_panns(dev)
            f = lambda xb: model(torch.as_tensor(xb / 32768.0, dtype=torch.float32, device=dev))
        elif name == "ast":
            from transformers import ASTFeatureExtractor, ASTModel
            rid = "MIT/ast-finetuned-audioset-10-10-0.4593"
            fe = ASTFeatureExtractor.from_pretrained(rid); model = ASTModel.from_pretrained(rid).to(dev).eval()
            f = lambda xb: model(**{k_: v.to(dev) for k_, v in fe(list(xb / 32768.0), sampling_rate=SR, return_tensors="pt").items()}).last_hidden_state.mean(1)
        else:
            from transformers import ClapProcessor, ClapModel
            rid = "laion/clap-htsat-unfused"
            pr = ClapProcessor.from_pretrained(rid); model = ClapModel.from_pretrained(rid).to(dev).eval()

            def f(xb):
                a = [resample_poly(x / 32768.0, 3, 1).astype(np.float32) for x in xb]      # 16 -> 48 kHz
                try:
                    inp = pr(audio=a, sampling_rate=48000, return_tensors="pt")
                except TypeError:
                    inp = pr(audios=a, sampling_rate=48000, return_tensors="pt")
                out = model.get_audio_features(**{k_: v.to(dev) for k_, v in inp.items() if k_ in ("input_features", "is_longer")})
                return out.pooler_output if hasattr(out, "pooler_output") else out   # transformers >= 5 returns an output object
        with torch.no_grad(), torch.autocast(dev.type, enabled=dev.type == "cuda", dtype=torch.float16):
            for a in range(0, len(X), bs):
                E.append(f(X[a:a + bs]).float().cpu().numpy())
        E = np.concatenate(E).astype(np.float32)
        assert np.isfinite(E).all()
        np.save(f"{CACHE}/emb_{name}.npy", E)
        log(f"embeddings {name}: {E.shape} in {(time.time() - t) / 60:.1f} min")
        del model
        if dev.type == "cuda":
            torch.cuda.empty_cache()


# =====================================================================================================
# Detectors
# =====================================================================================================
def metrics_for(clips, target, scores, test_idx, method, cond, seed, variant="k1"):
    from sklearn.metrics import roc_auc_score
    rows = []
    T = clips.loc[test_idx].assign(score=scores)
    for sec, g in T.groupby("section"):
        for part in ("all", "source", "target"):
            h = g if part == "all" else g[g.dg_domain == part]
            if part != "all" and not len(h):
                continue
            if h.label.nunique() < 2:
                continue
            rows.append(dict(method=method, variant=variant, cond=cond, target=target, section=sec, part=part, seed=seed,
                             auc=roc_auc_score(h.label, h.score), pauc=roc_auc_score(h.label, h.score, max_fpr=0.1),
                             n_test=len(h)))
    return rows


def knn_scores(bank, test, k):
    bank = bank / (np.linalg.norm(bank, axis=1, keepdims=True) + 1e-9)
    test = test / (np.linalg.norm(test, axis=1, keepdims=True) + 1e-9)
    sim = test @ bank.T
    k = min(k, sim.shape[1])
    top = -np.sort(-sim, axis=1)[:, :k]
    return 1 - top.mean(1)


def stat_feats(L):
    L = L.astype(np.float32)
    return np.concatenate([L.mean(2), L.std(2)], 1)


_CACHE = {}


def get_logmel():
    if "L" not in _CACHE:
        _CACHE["L"] = np.load(f"{CACHE}/logmel.npy", mmap_mode="r")
    return _CACHE["L"]


def get_clips():
    if "clips" not in _CACHE:
        _CACHE["clips"] = pd.read_csv(f"{CACHE}/clips.csv")
    return _CACHE["clips"]


def run_knn(job, clips, S, aux, test_idx):
    rows = []
    for m in KNN_METHODS:
        if m == "stat":
            if "statF" not in _CACHE:
                _CACHE["statF"] = np.load(f"{CACHE}/stat.npy")
            F_ = _CACHE["statF"][np.r_[S, test_idx]]
            mu, sd = F_[:len(S)].mean(0), F_[:len(S)].std(0) + 1e-6
            F_ = (F_ - mu) / sd; B, T = F_[:len(S)], F_[len(S):]
        else:
            if m not in _CACHE:
                _CACHE[m] = np.load(f"{CACHE}/emb_{m}.npy")
            B, T = _CACHE[m][S], _CACHE[m][test_idx]
        for k, var in ((1, "k1"), (5, "k5")):
            rows += metrics_for(clips, job["target"], knn_scores(B, T, k), test_idx, m, job["cond"], job["seed"], var)
    return rows


def set_seed(s):
    import torch
    random.seed(s); np.random.seed(s); torch.manual_seed(s)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(s)


def gpu_logmel(idx, dev):
    import torch
    key = ("Lg", dev.type)
    if key not in _CACHE:                                     # whole log-mel cache on the GPU once per worker (fp16)
        _CACHE[key] = torch.as_tensor(np.asarray(get_logmel()), device=dev)
    return _CACHE[key][torch.as_tensor(idx, device=dev)]


def run_ae(job, clips, S, aux, test_idx, dev):
    import torch, torch.nn as nn
    set_seed(job["seed"])
    D = N_MELS * 5

    def blk(i, o): return [nn.Linear(i, o), nn.BatchNorm1d(o), nn.ReLU()]
    model = nn.Sequential(*blk(D, 128), *blk(128, 128), *blk(128, 128), *blk(128, 128), *blk(128, 8),
                          *blk(8, 128), *blk(128, 128), *blk(128, 128), *blk(128, 128), nn.Linear(128, D)).to(dev)
    Ls = gpu_logmel(S, dev)                                    # (nS, 128, 313) fp16
    mu = Ls.float().mean((0, 2)).view(1, N_MELS, 1); sd = Ls.float().std((0, 2)).view(1, N_MELS, 1) + 1e-5
    opt = torch.optim.Adam(model.parameters(), 1e-3)
    g = torch.Generator(device=dev).manual_seed(job["seed"])
    ar = torch.arange(5, device=dev)
    for step in range(AE_STEPS):
        c = torch.randint(0, len(S), (AE_BS,), device=dev, generator=g)
        o = torch.randint(0, N_FRAMES - 4, (AE_BS,), device=dev, generator=g)
        x = (Ls[c[:, None], :, o[:, None] + ar].float() - mu.view(1, 1, N_MELS)) / sd.view(1, 1, N_MELS)  # (B,5,128)
        x = x.reshape(AE_BS, D)
        loss = ((model(x) - x) ** 2).mean()
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
    model.eval(); scores = []
    with torch.no_grad():
        for a in range(0, len(test_idx), 32):
            Lt = (gpu_logmel(test_idx[a:a + 32], dev).float() - mu) / sd          # (b,128,313)
            v = Lt.unfold(2, 5, 1).permute(0, 2, 3, 1).reshape(Lt.shape[0], -1, D)  # (b,309,640) frames-major
            r = ((model(v.reshape(-1, D)).view_as(v) - v) ** 2).mean((1, 2))
            scores.append(r.cpu().numpy())
    return metrics_for(clips, job["target"], np.concatenate(scores), test_idx, "ae", job["cond"], job["seed"]), float(loss)


def make_clf(n_classes):
    import torch, torch.nn as nn, torch.nn.functional as F

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            ch = [1, 32, 64, 128, 256]; L = []
            for i in range(4):
                L += [nn.Conv2d(ch[i], ch[i + 1], 3, padding=1, bias=False), nn.BatchNorm2d(ch[i + 1]), nn.ReLU(),
                      nn.Conv2d(ch[i + 1], ch[i + 1], 3, padding=1, bias=False), nn.BatchNorm2d(ch[i + 1]), nn.ReLU(),
                      nn.MaxPool2d(2)]
            self.f = nn.Sequential(*L); self.emb = nn.Linear(256, 128)
            self.W = nn.Parameter(torch.randn(n_classes, 128) * 0.01)

        def embed(self, x):
            return self.emb(self.f(x[:, None]).mean((2, 3)))

        def forward(self, x):
            e = F.normalize(self.embed(x), dim=1)
            return 16.0 * e @ F.normalize(self.W, dim=1).T
    return Net()


def run_clf(job, clips, S, aux, test_idx, dev):
    import torch, torch.nn.functional as F
    set_seed(job["seed"])
    tr = np.r_[S, aux]
    key = clips.loc[tr, "domain"] + "/" + clips.loc[tr, "section"].astype(str)
    classes = sorted(key.unique()); y = torch.as_tensor(key.map({c: i for i, c in enumerate(classes)}).values, device=dev)
    model = make_clf(len(classes)).to(dev)
    Lt = gpu_logmel(tr, dev)
    mu = Lt.float().mean((0, 2)).view(1, N_MELS, 1); sd = Lt.float().std((0, 2)).view(1, N_MELS, 1) + 1e-5
    opt = torch.optim.AdamW(model.parameters(), 1e-3, weight_decay=1e-4)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, CLF_STEPS)
    scaler = torch.amp.GradScaler(enabled=dev.type == "cuda")
    g = torch.Generator(device=dev).manual_seed(job["seed"]); ar = torch.arange(CLF_CROP, device=dev)
    model.train()
    for step in range(CLF_STEPS):
        c = torch.randint(0, len(tr), (CLF_BS,), device=dev, generator=g)
        o = torch.randint(0, N_FRAMES - CLF_CROP + 1, (CLF_BS,), device=dev, generator=g)
        x = (Lt[c[:, None], :, o[:, None] + ar].float().transpose(1, 2) - mu) / sd     # (B,128,crop)
        with torch.autocast(dev.type, enabled=dev.type == "cuda", dtype=torch.float16):
            loss = F.cross_entropy(model(x), y[c])
        opt.zero_grad(set_to_none=True); scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sch.step()
    model.eval()

    def emb(idx):
        out = []
        with torch.no_grad(), torch.autocast(dev.type, enabled=dev.type == "cuda", dtype=torch.float16):
            for a in range(0, len(idx), 64):
                out.append(model.embed((gpu_logmel(idx[a:a + 64], dev).float() - mu) / sd).float().cpu().numpy())
        return np.concatenate(out)
    B, T = emb(S), emb(test_idx)
    rows = []
    for k, var in ((1, "k1"), (5, "k5")):
        rows += metrics_for(clips, job["target"], knn_scores(B, T, k), test_idx, "clf", job["cond"], job["seed"], var)
    return rows, float(loss), len(classes)


def run_job(job):
    import torch
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    t = time.time(); clips = get_clips()
    S, aux = source_sets(clips, job["cond"], job["target"], job["seed"])
    test_idx = clips[(clips.domain == job["target"]) & (clips.split == "test")].idx.values
    info = dict(job, n_source=int(len(S)), n_aux=int(len(aux)), n_test=int(len(test_idx)))
    if job["method"] == "knn":
        rows = run_knn(job, clips, S, aux, test_idx)
    elif job["method"] == "ae":
        rows, info["final_loss"] = run_ae(job, clips, S, aux, test_idx, dev)
    else:
        rows, info["final_loss"], info["n_classes"] = run_clf(job, clips, S, aux, test_idx, dev)
    info["minutes"] = (time.time() - t) / 60
    rdir = f"{OUT}/runs/{job['id']}"; os.makedirs(rdir, exist_ok=True)
    json.dump(dict(info=info, rows=rows), open(f"{rdir}/metrics.json", "w"))
    a = [r["auc"] for r in rows if r["part"] == "all" and r["variant"] == "k1"]
    log(f"DONE {job['id']} mean AUC {np.mean(a):.3f} in {info['minutes']:.1f} min")


def worker(k, n):
    jobs = json.load(open(f"{OUT}/jobs.json"))
    order = {"knn": 0, "ae": 1, "clf": 2}                      # cheap jobs first
    jobs = sorted(jobs, key=lambda j: (j["seed"], order[j["method"]]))
    while True:
        if (time.time() - T0) / 3600 > GUARD_H:
            log(f"worker {k}: time guard reached, not starting new jobs"); return
        pending = [j for j in jobs if not os.path.exists(f"{OUT}/runs/{j['id']}/metrics.json")]
        claimed = False
        for j in pending:
            try:
                os.close(os.open(f"{WORK}/claims/{j['id']}", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            except FileExistsError:
                continue
            claimed = True
            try:
                run_job(j)
            except Exception:
                log(f"worker {k} FAILED {j['id']}\n" + traceback.format_exc())
                open(f"{WORK}/claims/{j['id']}.failed", "w").close()
            break
        if not claimed:
            log(f"worker {k}: nothing left to claim"); return


# =====================================================================================================
# Analysis (pre-specified, PREREGISTRATION §5–6)
# =====================================================================================================
def md(df, **kw):
    try:
        return df.to_markdown(**kw)
    except ImportError:
        return "```\n" + df.to_string(**kw) + "\n```"


def holm(p):
    p = np.asarray(p, float); m = len(p); order = np.argsort(p); adj = np.empty(m); run = 0
    for r, i in enumerate(order):
        run = max(run, (m - r) * p[i]); adj[i] = min(1.0, run)
    return adj


def mmd2(X, Y, rng, n_perm):
    """Unbiased MMD^2, Gaussian kernel, median-heuristic bandwidth; permutation p-value."""
    Z = np.r_[X, Y].astype(np.float64); n = len(X)
    sq = (Z ** 2).sum(1); D = np.maximum(sq[:, None] + sq[None] - 2 * Z @ Z.T, 0)
    med = np.median(D[np.triu_indices(len(Z), 1)]); K = np.exp(-D / (med + 1e-12)); np.fill_diagonal(K, 0)

    def stat(a, b):
        m_, k_ = len(a), len(b)
        return (K[np.ix_(a, a)].sum() / (m_ * (m_ - 1)) + K[np.ix_(b, b)].sum() / (k_ * (k_ - 1))
                - 2 * K[np.ix_(a, b)].mean())
    ia, ib = np.arange(n), np.arange(n, len(Z)); obs = stat(ia, ib); cnt = 0
    for _ in range(n_perm):
        p = rng.permutation(len(Z)); cnt += stat(p[:n], p[n:]) >= obs
    return obs, (cnt + 1) / (n_perm + 1)


def boot_ci(x, rng, B=2000):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 2:
        return (np.nan, np.nan)
    m = rng.choice(x, (B, len(x))).mean(1)
    return tuple(np.percentile(m, [2.5, 97.5]))


def bayes_sr(x, y, rope=0.01):
    """P(x > y + rope), P(|x - y| <= rope), P(x < y - rope) via baycomp's Bayesian signed-rank test."""
    import baycomp
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3:
        return (np.nan, np.nan, np.nan)
    p_x, p_rope, p_y = baycomp.SignedRankTest.probs(x, y, rope=rope)   # (P(x>y), P(rope), P(x<y)): checked 11 Dec 2026
    return (p_x, p_rope, p_y)


def analyse():
    from scipy import stats
    rng = np.random.default_rng(0)
    clips = get_clips()
    runs = [json.load(open(f)) for f in sorted(glob.glob(f"{OUT}/runs/*/metrics.json"))]
    R = pd.DataFrame([r for x in runs for r in x["rows"]])
    INFO = pd.DataFrame([x["info"] for x in runs])
    A = f"{OUT}/analysis"; os.makedirs(A, exist_ok=True); os.makedirs(f"{OUT}/figures", exist_ok=True)
    R.to_csv(f"{A}/runs_long.csv.gz", index=False); INFO.to_csv(f"{A}/runs_info.csv", index=False)
    L = ["# PM-05 results summary (auto-generated; numbers to be checked against analysis/*.csv)\n",
         f"Runs found: {len(runs)} of {len(json.load(open(f'{OUT}/jobs.json')))} jobs. Smoke mode: {SMOKE}.\n"]
    # seed-averaged section-level table
    sec = (R.groupby(["method", "variant", "cond", "target", "section", "part"])
           .agg(auc=("auc", "mean"), auc_sd=("auc", "std"), pauc=("pauc", "mean"), n_seeds=("seed", "nunique")).reset_index())
    sec.to_csv(f"{A}/section_seedmean.csv", index=False)
    main = sec[(sec.variant == "k1") & (sec.part == "all")]
    # ---- the map: target domain x condition x method
    mp = main.groupby(["target", "cond", "method"]).auc.mean().unstack("method")[[m for m in METHODS if m in set(main.method)]]
    mp = mp.rename(columns=METHOD_NAMES).round(3); mp.to_csv(f"{A}/map_auc.csv")
    L.append("## Map: mean AUC over sections (seed-averaged), per target domain × condition\n" + md(mp) + "\n")
    # ---- DG within-corpus shift reference
    dgp = sec[(sec.variant == "k1") & (sec.part.isin(["source", "target"]))]
    if len(dgp):
        t = dgp.groupby(["cond", "part", "method"]).auc.mean().unstack("method").rename(columns=METHOD_NAMES).round(3)
        L.append("## MIMII DG / ToyADMOS2: AUC on official source- vs target-domain test clips\n" + md(t) + "\n")
    # ---- per condition summary with CIs and Friedman / Nemenyi
    summ = []
    for cond in ("IN", "CC", "LOTO"):
        W = main[main.cond == cond].pivot_table(index=["target", "section"], columns="method", values="auc")
        W = W[[m for m in METHODS if m in W.columns]].dropna()
        for m in W.columns:
            lo, hi = boot_ci(W[m], rng)
            summ.append(dict(cond=cond, method=METHOD_NAMES[m], n_sections=len(W), auc=W[m].mean(), ci_lo=lo, ci_hi=hi,
                             mean_rank=W.rank(axis=1, ascending=False)[m].mean()))
        if len(W) >= 3 and W.shape[1] >= 3:
            fr = stats.friedmanchisquare(*[W[c] for c in W.columns])
            k_, N = W.shape[1], len(W)
            q = {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850, 7: 2.949}[k_]
            cd = q * math.sqrt(k_ * (k_ + 1) / (6 * N))
            L.append(f"Friedman ({cond}): chi2 = {fr.statistic:.2f}, p = {fr.pvalue:.3g}; Nemenyi CD (α = 0.05) = {cd:.2f} ranks, N = {N}.\n")
            plot_cd(W.rank(axis=1, ascending=False).mean().rename(METHOD_NAMES), cd, f"{OUT}/figures/cd_{cond}.png", cond)
    S_ = pd.DataFrame(summ).round(3); S_.to_csv(f"{A}/summary_by_condition.csv", index=False)
    L.append("## AUC by condition (mean over target sections, 95 % bootstrap CI; mean rank, 1 = best)\n" + md(S_, index=False) + "\n")
    # ---- MMD per (cond, target, section)
    mmd = compute_mmd(clips, rng); mmd.to_csv(f"{A}/mmd.csv", index=False)
    for metric, part, variant, tag in [("auc", "all", "k1", "primary"), ("pauc", "all", "k1", "r1 pAUC"),
                                       ("auc", "source", "k1", "r2 DG source-domain test only"), ("auc", "all", "k5", "r3 k = 5")]:
        L += hypothesis_block(sec, mmd, metric, part, variant, tag, rng, f"{A}/h_{tag.split()[0]}")
    L += h2_block(sec, mmd, "auc", "all", "k1", "r4 H2 without ToyADMOS2", rng, exclude_toy=True, path=f"{A}/h2_r4")[0]
    plot_map(mp, f"{OUT}/figures/map_auc.png")
    open(f"{OUT}/SUMMARY.md", "w", encoding="utf-8").write("\n".join(L))
    log("analysis written to SUMMARY.md")


def compute_mmd(clips, rng):
    statF = np.load(f"{CACHE}/stat.npy"); rows = []
    spaces = {"stat": None, **{m: np.load(f"{CACHE}/emb_{m}.npy") for m in PRETRAINED if os.path.exists(f"{CACHE}/emb_{m}.npy")}}
    for cond, tgt, src in conditions(clips):
        S = clips[(clips.domain.isin(src)) & (clips.split == "train") & (clips.label == 0)].idx.values
        S = np.sort(rng.choice(S, min(MMD_N, len(S)), replace=False))
        for sec, g in clips[(clips.domain == tgt) & (clips.split == "test") & (clips.label == 0)].groupby("section"):
            T = g.idx.values
            for sp, E in spaces.items():
                if sp == "stat":
                    F_ = statF[np.r_[S, T]]; mu, sd = F_[:len(S)].mean(0), F_[:len(S)].std(0) + 1e-6
                    F_ = (F_ - mu) / sd; X, Y = F_[:len(S)], F_[len(S):]
                else:
                    X, Y = E[S], E[T]
                    X = X / np.linalg.norm(X, axis=1, keepdims=True); Y = Y / np.linalg.norm(Y, axis=1, keepdims=True)
                v, p = mmd2(X, Y, rng, MMD_PERM)
                rows.append(dict(cond=cond, target=tgt, section=sec, space=sp, mmd2=v, p_perm=p))
    M = pd.DataFrame(rows)
    M["p_holm"] = np.nan
    for sp, g in M.groupby("space"):
        M.loc[g.index, "p_holm"] = holm(g.p_perm.values)
    return M


def delta_table(sec, metric, part, variant):
    s = sec[(sec.variant == variant) & (sec.part == part)]
    base = s[s.cond == "IN"].set_index(["method", "target", "section"])[metric]
    out = []
    for cond in ("CC", "LOTO"):
        x = s[s.cond == cond].set_index(["method", "target", "section"])[metric]
        j = pd.concat([base.rename("in"), x.rename("tr")], axis=1, join="inner").reset_index()
        j["cond"] = cond; j["delta"] = j["in"] - j["tr"]; out.append(j)
    return pd.concat(out, ignore_index=True) if out else pd.DataFrame()


def hypothesis_block(sec, mmd, metric, part, variant, tag, rng, path):
    L = [f"## Hypotheses: {tag} (metric {metric}, test clips: {part}, kNN {variant})\n"]
    D = delta_table(sec, metric, part, variant)
    if not len(D):
        return L + ["No paired data.\n"]
    h1 = []
    for cond in ("CC", "LOTO"):
        for m in METHODS:
            g = D[(D.cond == cond) & (D.method == m)]
            if len(g) < 2:
                continue
            p_gt, p_rope, p_lt = bayes_sr(g["in"], g["tr"])
            lo, hi = boot_ci(g.delta, rng)
            h1.append(dict(cond=cond, method=METHOD_NAMES[m], n=len(g), mean_drop=g.delta.mean(), ci_lo=lo, ci_hi=hi,
                           P_IN_better=p_gt, P_rope=p_rope, P_transfer_better=p_lt, credible_drop=p_gt > 0.95))
    h1 = pd.DataFrame(h1).round(3); h1.to_csv(f"{path}_H1.csv", index=False)
    L.append("**H1** (drop IN → transfer; Bayesian signed-rank, ROPE 0.01, credible if P > 0.95)\n" + md(h1, index=False) + "\n")
    L += h2_block(sec, mmd, metric, part, variant, tag, rng, path=f"{path}_H2")[0]
    h3 = []
    for cond in ("CC", "LOTO"):
        P = D[D.cond == cond].pivot_table(index=["target", "section"], columns="method", values="delta")
        for c in PRETRAINED:
            for o in ("ae", "clf"):
                if c in P and o in P:
                    g = P[[c, o]].dropna()
                    p_c_smaller, p_rope, p_c_larger = bayes_sr(-g[c], -g[o])
                    lo, hi = boot_ci(g[o] - g[c], rng)
                    h3.append(dict(cond=cond, pretrained=METHOD_NAMES[c], vs=METHOD_NAMES[o], n=len(g),
                                   drop_diff_other_minus_C=(g[o] - g[c]).mean(), ci_lo=lo, ci_hi=hi,
                                   P_C_more_robust=p_c_smaller, P_rope=p_rope, P_C_less_robust=p_c_larger))
    h3 = pd.DataFrame(h3)
    if len(h3):
        h3 = h3.round(3); h3.to_csv(f"{path}_H3.csv", index=False)
        L.append("**H3** (is family C's drop smaller than AE's and CLF-OE's?)\n" + md(h3, index=False) + "\n")
        for cond in ("CC", "LOTO"):
            g = h3[h3.cond == cond]
            if len(g):
                win = g.groupby("pretrained").P_C_more_robust.apply(lambda s: (s > 0.95).all()).sum()
                lose = g.groupby("pretrained").P_C_less_robust.apply(lambda s: (s > 0.95).all()).sum()
                L.append(f"- {cond}: {win}/{len(PRETRAINED)} pretrained models credibly more robust than both A and B "
                         f"(H3 supported if ≥ 2); {lose}/{len(PRETRAINED)} credibly less robust than both.\n")
    return L


def h2_block(sec, mmd, metric, part, variant, tag, rng, exclude_toy=False, path=None):
    from scipy import stats
    D = delta_table(sec, metric, part, variant)
    if not len(D) or not len(mmd):
        return ["No data for H2.\n"], None
    L = [f"**H2** ({tag}): Spearman ρ(MMD², ΔAUC) over (condition, target section) cells; 95 % CI by cluster bootstrap over target domains\n"]
    rows = []
    for sp, M in mmd.groupby("space"):
        J = D.merge(M[["cond", "target", "section", "mmd2"]], on=["cond", "target", "section"])
        if exclude_toy:
            J = J[~J.target.str.startswith("TOY")]
        for m in ["pooled"] + METHODS:
            g = J if m == "pooled" else J[J.method == m]
            if len(g) < 4:
                continue
            rho = stats.spearmanr(g.mmd2, g.delta).statistic
            mv, dv = g.mmd2.values, g.delta.values
            groups = [np.flatnonzero(g.target.values == d) for d in g.target.unique()]; bs = []
            for _ in range(2000 if not SMOKE else 200):
                ii = np.concatenate([groups[j] for j in rng.integers(0, len(groups), len(groups))])
                if len(np.unique(mv[ii])) > 1 and len(np.unique(dv[ii])) > 1:
                    bs.append(stats.spearmanr(mv[ii], dv[ii]).statistic)
            lo, hi = np.percentile(bs, [2.5, 97.5]) if bs else (np.nan, np.nan)
            rows.append(dict(space=sp, method=m if m == "pooled" else METHOD_NAMES[m], n_cells=len(g), rho=rho, ci_lo=lo, ci_hi=hi))
    T = pd.DataFrame(rows).round(3)
    if path:
        T.to_csv(f"{path}.csv", index=False)
    L.append(md(T, index=False) + "\n")
    P = T[T.method == "pooled"].set_index("space")
    if "stat" in P.index:
        ok_stat = P.loc["stat", "ci_lo"] > 0
        ok_pre = int(sum(P.loc[s, "ci_lo"] > 0 for s in PRETRAINED if s in P.index))
        L.append(f"- H2 supported: {bool(ok_stat and ok_pre >= 2)} (STAT-space CI > 0: {bool(ok_stat)}; pretrained spaces with CI > 0: {ok_pre}/{len(PRETRAINED)})\n")
    if not exclude_toy and path:
        try:
            plot_scatter(D, mmd, f"{OUT}/figures/mmd_vs_drop.png")
        except Exception as e:
            log(f"scatter plot failed: {e}")
    return L, T


def plot_cd(ranks, cd, path, title):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    r = ranks.sort_values(); fig, ax = plt.subplots(figsize=(7, 0.45 * len(r) + 1))
    ax.barh(range(len(r)), r.values, color="0.6"); ax.set_yticks(range(len(r))); ax.set_yticklabels(r.index)
    ax.errorbar(r.values[0], 0, xerr=[[0], [cd]], color="k", capsize=4, label=f"CD = {cd:.2f}")
    ax.set_xlabel("mean rank over target sections (1 = best)"); ax.set_title(f"{title}"); ax.legend(loc="lower right")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def plot_map(mp, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(1.1 * mp.shape[1] + 3, 0.3 * len(mp) + 1.5))
    im = ax.imshow(mp.values, aspect="auto", cmap="viridis", vmin=0.4, vmax=1.0)
    ax.set_xticks(range(mp.shape[1])); ax.set_xticklabels(mp.columns, rotation=30, ha="right")
    ax.set_yticks(range(len(mp))); ax.set_yticklabels([f"{t} | {c}" for t, c in mp.index], fontsize=7)
    for i in range(mp.shape[0]):
        for j in range(mp.shape[1]):
            if np.isfinite(mp.values[i, j]):
                ax.text(j, i, f"{mp.values[i, j]:.2f}", ha="center", va="center", fontsize=6, color="w")
    fig.colorbar(im, label="AUC"); fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def plot_scatter(D, mmd, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    J = D.merge(mmd[mmd.space == "stat"][["cond", "target", "section", "mmd2"]], on=["cond", "target", "section"])
    fig, ax = plt.subplots(figsize=(6, 4))
    for m, g in J.groupby("method"):
        ax.scatter(g.mmd2, g.delta, s=10, label=METHOD_NAMES[m], alpha=0.7)
    ax.set_xscale("symlog", linthresh=1e-3); ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("MMD² (STAT space), source normals vs target normals"); ax.set_ylabel("ΔAUC = AUC_IN − AUC_transfer")
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--embed", type=int)
    ap.add_argument("--worker", type=int)
    ap.add_argument("--nworkers", type=int, default=1)
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.prepare:
        prepare()
    if a.embed is not None:
        embed(a.embed, a.nworkers)
    if a.worker is not None:
        worker(a.worker, a.nworkers)
    if a.analyse:
        analyse()
