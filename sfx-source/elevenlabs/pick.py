"""Measure every downloaded variation and pick the best per sound (written to picks.json).
Weapon shots and impacts must start almost at once and last about as long as asked; the explosion may be long.
Edit picks.json by hand to choose a different variation, then rerun tools/sfx_elevenlabs.py --offline."""
import hashlib, json, os, subprocess, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "tools"))
import sfx_elevenlabs as S
SR = 22050
want = {**{k: v[1] for k, v in S.SHOTS.items()}, **{k: v[1] for k, v in S.IMPACTS.items()}, "explosion": 3.5}

def measure(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    hop = int(SR * 0.01)
    env = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same"))[::hop]
    m = env.max() + 1e-9
    onset = np.argmax(env > 0.1 * m) * 0.01
    active = (env > 0.05 * m).sum() * 0.01
    tail = env[-5:].mean() / m  # loudness right at the end: high means it is cut off
    return dict(onset=round(float(onset), 3), active=round(float(active), 2), tail=round(float(tail), 3),
                peak=round(float(np.abs(x).max()), 2), md5=hashlib.md5(open(path, "rb").read()).hexdigest()[:8])

picks, report = {}, {}
for name, target in want.items():
    rows = []
    for i in range(1, 5):
        p = os.path.join(here, "variants", f"{name}_{i}.mp3")
        if not os.path.exists(p):
            continue
        r = measure(p)
        r["score"] = round(-4 * r["onset"] - abs(min(r["active"], 6) - target) * (0.3 if name == "explosion" else 1)
                           - 2 * r["tail"], 3)
        rows.append((i, r))
    best = max(rows, key=lambda t: t[1]["score"])[0]
    picks[name] = best
    report[name] = rows
    dupes = len({r["md5"] for _, r in rows}) < len(rows)
    print(f"{name:15} pick {best}  " + "  ".join(f"#{i}: onset {r['onset']:.2f}s active {r['active']:.2f}s tail {r['tail']:.2f}"
                                               for i, r in rows) + ("  DUPLICATES" if dupes else ""))
json.dump(picks, open(os.path.join(here, "picks.json"), "w"), indent=1, sort_keys=True)
