#!/usr/bin/env python3
"""Headless AI-vs-AI balance test for Starnoth.

Installs a small test add-on, StarnothSim, next to Starnoth in Wesnoth's add-on folder. It holds
copies of the 2-player maps that print the result of each game. Then it plays every ordered faction
pairing on every 2-player map with the AI on both sides, without a window, and prints win rates.

Run ./install.sh first so Wesnoth has the current build.

Usage:
    python3 tools/simulate.py                 # 6 games per pairing and map (216 games)
    python3 tools/simulate.py --games 2       # quicker, noisier
    python3 tools/simulate.py --out runs.jsonl  # also keep one JSON line per game
    python3 tools/simulate.py --remove        # uninstall the StarnothSim test add-on
Options: --jobs N (games at once, default 4), --turns N (turn limit, default 40),
         --userdata PATH (Wesnoth's user data folder, if it isn't found).
"""
import argparse
import collections
import glob
import itertools
import json
import os
import random
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import roster  # noqa: E402

HOME = os.path.expanduser("~")
USERDATA_CANDIDATES = [
    f"{HOME}/Library/Containers/org.wesnoth.Wesnoth/Data/Library/Application Support/Wesnoth_1.18",
    f"{HOME}/Library/Application Support/Wesnoth_1.18",
]
BINARY_CANDIDATES = [
    f"{HOME}/Library/Application Support/Steam/steamapps/common/wesnoth/The Battle for Wesnoth.app/"
    "Contents/MacOS/The Battle for Wesnoth",
    "/Applications/The Battle for Wesnoth.app/Contents/MacOS/The Battle for Wesnoth",
]

# Printed when a leader is destroyed (that side loses) or when the turn limit runs out
# (then the side with more gold plus remaining fleet value wins).
EVENTS = r'''#define SNSIM_EVENTS
    [event]
        name=die
        first_time_only=no
        [filter]
            canrecruit=yes
        [/filter]
        [lua]
            code=<<
                local c = wesnoth.current.event_context
                local dead = wesnoth.units.get(c.x1, c.y1)
                std_print("SNSIM_LEADER_DEAD side=" .. dead.side .. " turn=" .. wesnoth.current.turn)
            >>
        [/lua]
    [/event]
    [event]
        name=time over
        [lua]
            code=<<
                local val = {}
                for _, s in ipairs(wesnoth.sides) do val[s.side] = s.gold end
                for _, u in ipairs(wesnoth.units.find_on_map{}) do
                    local t = wesnoth.unit_types[u.type]
                    val[u.side] = (val[u.side] or 0) + t.cost * u.hitpoints / u.max_hitpoints
                end
                std_print(string.format("SNSIM_TIME_OVER v1=%d v2=%d", math.floor(val[1] or 0), math.floor(val[2] or 0)))
            >>
        [/lua]
    [/event]
#enddef
'''


def find(paths, what, given=None):
    if given:
        return given
    for p in paths:
        if os.path.exists(p):
            return p
    sys.exit(f"Could not find {what}. Pass it with --userdata.")


def install_harness(userdata):
    """Write StarnothSim/_main.cfg from the built 2-player scenarios; returns the map ids."""
    scen = sorted(glob.glob(os.path.join(HERE, "Starnoth", "scenarios", "2p_*.cfg")))
    if not scen:
        sys.exit("No built scenarios: run python3 tools/build.py first.")
    if not os.path.isdir(os.path.join(userdata, "data", "add-ons", "Starnoth")):
        sys.exit("Starnoth is not installed in Wesnoth: run ./install.sh first.")
    out = ["#textdomain wesnoth-Starnoth",
           "# StarnothSim: test maps for tools/simulate.py. Remove with: python3 tools/simulate.py --remove",
           "#ifdef MULTIPLAYER", "{~add-ons/Starnoth/macros.cfg}", EVENTS]
    ids = []
    for p in scen:
        text = open(p, encoding="utf-8").read()
        sid = re.search(r"^\s*id=(\S+)", text, re.M).group(1)
        test_id = sid.replace("sn_", "snsim_", 1)
        text = text.replace(f"id={sid}", f"id={test_id}", 1)
        text = re.sub(r'name= _ "([^"]*)"', r'name= "[test] \1"', text, count=1)
        text = text.replace("[/multiplayer]", "    {SNSIM_EVENTS}\n[/multiplayer]")
        out.append(text)
        ids.append(test_id)
    out.append("#endif\n")
    target = os.path.join(userdata, "data", "add-ons", "StarnothSim")
    os.makedirs(target, exist_ok=True)
    with open(os.path.join(target, "_main.cfg"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return ids


def play(binary, job, turns):
    scenario, a, b, seed = job
    cmd = [binary, "--nogui", "--multiplayer", f"--scenario={scenario}", "--era=sn_era",
           "--side", f"1:sn_{a}", "--side", f"2:sn_{b}", "--controller", "1:ai", "--controller", "2:ai",
           "--turns", str(turns), "--exit-at-end", "--nosound", "--rng-seed", str(seed)]
    r = dict(map=scenario.replace("snsim_", ""), s1=a, s2=b, seed=seed)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=900).stdout
    except subprocess.TimeoutExpired:
        return dict(r, result="timeout")
    dead = re.search(r"SNSIM_LEADER_DEAD side=(\d) turn=(\d+)", out)
    over = re.search(r"SNSIM_TIME_OVER v1=(\d+) v2=(\d+)", out)
    if dead:
        return dict(r, result="leader destroyed", winner=a if dead.group(1) == "2" else b, turn=int(dead.group(2)))
    if over:
        v1, v2 = int(over.group(1)), int(over.group(2))
        return dict(r, result="turn limit", winner=a if v1 >= v2 else b, turn=turns)
    return dict(r, result="no result", log_tail=out[-500:])


def report(results, factions):
    w, g, pair, pg = (collections.Counter() for _ in range(4))
    first = decided = 0
    for r in results:
        if "winner" not in r:
            continue
        a, b, win = r["s1"], r["s2"], r["winner"]
        decided += 1
        first += win == a
        g[a] += 1
        g[b] += 1
        w[win] += 1
        pair[(win, b if win == a else a)] += 1
        pg[frozenset((a, b))] += 1
    print(f"\n{decided} games decided ({collections.Counter(r['result'] for r in results)})")
    print(f"Side 1 won {first} of {decided}\n")
    print("Win rate")
    for f in factions:
        if g[f]:
            print(f"  {f:14} {w[f] / g[f]:5.0%}  ({w[f]}/{g[f]})")
    print("\nHead to head: row's wins against column")
    print(" " * 16 + "".join(f"{f[:12]:>14}" for f in factions))
    for a in factions:
        cells = ["-" if a == b else f"{pair[(a, b)]}/{pg[frozenset((a, b))]}" for b in factions]
        print(f"  {a[:12]:14}" + "".join(f"{c:>14}" for c in cells))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--games", type=int, default=6, help="games per ordered pairing and map")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--turns", type=int, default=40)
    ap.add_argument("--out", help="write one JSON line per game here")
    ap.add_argument("--userdata")
    ap.add_argument("--remove", action="store_true", help="uninstall the StarnothSim test add-on and exit")
    args = ap.parse_args()

    userdata = find(USERDATA_CANDIDATES, "Wesnoth's user data folder", args.userdata)
    if args.remove:
        shutil.rmtree(os.path.join(userdata, "data", "add-ons", "StarnothSim"), ignore_errors=True)
        print("Removed the StarnothSim test add-on.")
        return
    binary = find(BINARY_CANDIDATES, "the Wesnoth program")
    maps = install_harness(userdata)
    factions = [f["id"] for f in roster.FACTIONS]
    rnd = random.Random()
    jobs = [(m, a, b, rnd.randrange(1_000_000)) for m in maps
            for a, b in itertools.permutations(factions, 2) for _ in range(args.games)]
    print(f"Playing {len(jobs)} games on {', '.join(maps)} ({args.jobs} at a time)...", flush=True)
    results = []
    sink = open(args.out, "w") if args.out else None
    with ThreadPoolExecutor(args.jobs) as ex:
        for i, r in enumerate(ex.map(lambda j: play(binary, j, args.turns), jobs), 1):
            results.append(r)
            if sink:
                sink.write(json.dumps(r) + "\n")
                sink.flush()
            if i % 24 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)}", flush=True)
    if sink:
        sink.close()
    report(results, factions)


if __name__ == "__main__":
    main()
