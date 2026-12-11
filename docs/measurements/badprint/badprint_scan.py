"""Bad-print scan of NQ 1-minute bars, search years 2020-01-02..2023-12-29 only. Diagnostic: counts, removes nothing.

DECLARED RULE (fixed before the first run; not changed after seeing output)
  Contiguous bar: same trading day as the previous bar and start exactly 60 s later. prev close is used only for a
  contiguous bar (no overnight or roll gaps are ever compared).
  TR_i = max(h-l, |h-pc|, |l-pc|). med_i = median of TR over the 30 bars i-30..i-1 (needs all 31 bars i-30..i
  contiguous), floored at 1 tick (0.25). Bars without a valid med are not scanned for spikes.
  Spike bar (K in 10, 20): up-wick = h - max(pc,o,c), down-wick = min(pc,o,c) - l; flagged if either > K*med AND
  the next bar is contiguous AND |close_next - pc| <= 2*med (revert test). Wick size = the larger wick in ticks.
  Isolated gap (K in 10, 20): |c_i - c_{i-1}| > K*med AND next bar contiguous AND |c_{i+1} - c_{i-1}| <= 2*med.
  Size = |c_i - c_{i-1}| in ticks.
  Integrity counts (per year): price <= 0 in any of OHLC; high < low; open or close outside [low, high]; duplicate ts.
  Session = 08:30 <= bar start < 15:10 America/Chicago. Shares are of all bars of the year.
  Output: counts and tick sizes only; no price level; the second CSV holds date, CT minute, rule, K, ticks.
Reads via extended.reader.read_bars(start, end) with purpose=None (the choice block needs no tag).
"""
import os, sys, time, pathlib, csv
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
ROOT = pathlib.Path(r"c:\Users\resni\OneDrive\Desktop\Stage 2 - Extended")
OUT = pathlib.Path(os.environ["LOCALAPPDATA"]) / "stage2-extended-lead" / "badprint"
sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, ctypes
from ctypes import wintypes
class _PMC(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [(n, ctypes.c_size_t) for n in (
        "PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage",
        "QuotaPeakNonPagedPoolUsage", "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
def peak_ws():
    p = _PMC(); p.cb = ctypes.sizeof(p)
    k = ctypes.WinDLL("kernel32", use_last_error=True); k.GetCurrentProcess.restype = wintypes.HANDLE
    ps = ctypes.WinDLL("psapi", use_last_error=True)
    ps.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    ps.GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(p), p.cb)
    return p.PeakWorkingSetSize
class _MS(ctypes.Structure):
    _fields_ = [("l", wintypes.DWORD), ("load", wintypes.DWORD)] + [(n, ctypes.c_ulonglong) for n in (
        "tp", "ap", "tpf", "apf", "tv", "av", "ae")]
def avail_gb():
    m = _MS(); m.l = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap / 2**30

peak = [0]
def mem():
    peak[0] = peak_ws()
TICK = 0.25
t0 = time.time()
avail = avail_gb()
print(f"free memory GB: {avail:.2f}", flush=True)
if avail < 2.0:
    sys.exit("less than 2 GB free")
from extended import reader
df = reader.read_bars("2020-01-02", "2023-12-29", what="badprint diagnostic, search years")
mem()
print("rows", len(df), "last day", df["day"].max(), "first day", df["day"].min(), flush=True)
assert df["day"].max() <= "2023-12-29" and df["day"].min() >= "2020-01-02"
ts = df["ts"].to_numpy(np.int64); day = df["day"].to_numpy()
o, h, l, c = (df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close"))
n = len(df)
year = np.array([d[:4] for d in day])
ct = pd.to_datetime(ts, unit="s", utc=True).tz_convert("America/Chicago")
mins = (ct.hour * 60 + ct.minute).to_numpy()
insess = (mins >= 8 * 60 + 30) & (mins < 15 * 60 + 10)
cdate = ct.strftime("%Y-%m-%d").to_numpy(); hhmm = ct.strftime("%H:%M").to_numpy()
del ct

cont = np.zeros(n, bool)
cont[1:] = (ts[1:] - ts[:-1] == 60) & (day[1:] == day[:-1])
pc = np.full(n, np.nan); pc[1:] = c[:-1]
tr = np.maximum.reduce([h - l, np.abs(h - pc), np.abs(l - pc)])
tr[~cont] = np.nan
# trailing median over i-30..i-1, valid if cont[i-30..i] all true
med = np.full(n, np.nan)
cs = np.concatenate([[0], np.cumsum(cont)])
valid = np.zeros(n, bool)
valid[30:] = (cs[31:] - cs[:-31]) == 31          # cont[i-30..i]
idx = np.nonzero(valid)[0]
from numpy.lib.stride_tricks import sliding_window_view
trw = sliding_window_view(np.nan_to_num(tr), 30)  # trw[j] = tr[j..j+29]; bar i uses j=i-30
CH = 200000
for a in range(0, len(idx), CH):
    ii = idx[a:a + CH]
    med[ii] = np.median(trw[ii - 30], axis=1)
mem()
med = np.maximum(med, TICK)
nxt_ok = np.zeros(n, bool); nxt_ok[:-1] = cont[1:]
cn = np.full(n, np.nan); cn[:-1] = c[1:]
upw = h - np.maximum.reduce([pc, o, c]); dnw = np.minimum.reduce([pc, o, c]) - l
wick = np.fmax(upw, dnw)
revert = np.abs(cn - pc) <= 2 * med
gap = np.abs(c - pc)
rev_gap = np.abs(cn - pc) <= 2 * med
base = valid & nxt_ok
rows = []; flagged = []
def summ(y, rule, K, flag, size):
    sel = flag & (year == y) if y != "ALL" else flag
    tot = (year == y).sum() if y != "ALL" else n
    s = size[sel] / TICK
    rows.append([y, rule, K, int(sel.sum()), sel.sum() / tot, int((sel & insess).sum()),
                 float(np.median(s)) if len(s) else "", float(s.max()) if len(s) else ""])
years = sorted(set(year)) + ["ALL"]
for K in (10, 20):
    f1 = base & (wick > K * med) & revert
    f2 = base & (gap > K * med) & rev_gap
    for y in years:
        summ(y, "spike", K, f1, wick); summ(y, "gap", K, f2, gap)
    for rule, f, sz in (("spike", f1, wick), ("gap", f2, gap)):
        for i in np.nonzero(f)[0]:
            flagged.append([cdate[i], hhmm[i], rule, K, round(sz[i] / TICK, 2)])
for y in years:
    sel = (year == y) if y != "ALL" else np.ones(n, bool)
    tot = sel.sum()
    dup = np.zeros(n, bool); dup[1:] = ts[1:] == ts[:-1]
    for name, f in (("price_le_0", (np.minimum.reduce([o, h, l, c]) <= 0)),
                    ("high_lt_low", h < l),
                    ("o_or_c_outside_hl", (o > h) | (o < l) | (c > h) | (c < l)),
                    ("dup_ts", dup), ("ts_not_increasing", np.r_[False, ts[1:] < ts[:-1]])):
        m = f & sel
        rows.append([y, name, "", int(m.sum()), m.sum() / tot, int((m & insess).sum()), "", ""])
with open(OUT / "badprint_counts.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["year", "rule", "K", "flagged", "share_of_bars", "flagged_in_0830_1510CT", "median_ticks", "max_ticks"])
    w.writerows(rows)
with open(OUT / "badprint_flagged.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["date_CT", "minute_CT", "rule", "K", "ticks"]); w.writerows(flagged)
mem()
print(f"peak working set GB {peak[0]/2**30:.2f}; wall {time.time()-t0:.1f}s; rows {n}; valid-med bars {int(valid.sum())}", flush=True)
