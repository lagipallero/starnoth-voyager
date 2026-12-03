#!/usr/bin/env python3
"""Write FACTIONS.txt: a plain-text list of every faction, leader and ship."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import disp  # noqa: E402
from roster import FACTIONS, HEROES, TYPE_WORD, UNITS  # noqa: E402

ABIL = {"heals4": "heals +4", "heals8": "heals +8", "cures": "cures (heals +8, cures poison)",
        "leadership": "leadership", "skirmisher": "skirmisher", "regenerates": "regenerates",
        "cloak": "cloak (hidden in nebula/ion storm)",
        "nightcloak": "deep cloak (hidden in nebula/ion storm or at night)"}
HULL = {"sn_cruiser": "cruiser", "sn_heavy": "heavy", "sn_light": "light craft", "sn_cloaker": "cloaker",
        "sn_borg": "Borg", "sn_bioship": "bioship"}


def unit_block(u):
    lines = [f"  {disp(u['name'])}  (L{u['level']}, {u['align']})",
             f"    Cost {u['cost']} | HP {u['hp']} | Moves {u['mp']} | XP {u['xp']} | Hull: {HULL[u['move']]}",
             "    Advances to: " + (", ".join(disp(a) for a in u["adv"]) if u["adv"] else "— (max level)")]
    abil = [a for a in u["abilities"] if not (a == "heals8" and "cures" in u["abilities"])]
    if abil:
        lines.append("    Abilities: " + ", ".join(ABIL[a] for a in abil))
    for a in u["attacks"]:
        sp = f" [{', '.join(a['specials'])}]" if a["specials"] else ""
        lines.append(f"    - {a['label']}: {a['damage']}-{a['number']} {a['range']}, {TYPE_WORD[a['type']]}{sp}")
    lines += ["    " + u["desc"], ""]
    return lines


def main():
    by_race = {}
    for u in UNITS:
        by_race.setdefault(u["race"], []).append(u)
    out = ["STARNOTH — FACTIONS AND UNITS", "=" * 60, "",
           "Weapon types: phaser=blade, torpedo=pierce, kinetic=impact, plasma/disruptor=fire,",
           "polaron=cold, subspace=arcane.", ""]
    for f in FACTIONS:
        ship, who = HEROES[f["id"]]
        units = by_race[f["race"]]
        out += ["", f["name"].upper(), "-" * 60,
                re.sub(r"<bold>text='([^']*)'</bold>", r"\1", f["description"]), "",
                "Alignment: " + ", ".join(sorted({u["align"] for u in units})),
                f"Leader:    {who} ({disp(ship)})",
                "Recruits:  " + ", ".join(disp(n) for n in f["recruit"]), "", "LEADER"]
        out += unit_block(next(u for u in units if u["name"] == ship))
        out.append("SHIPS")
        for u in sorted(units, key=lambda u: (u["level"], u["name"])):
            if u["name"] != ship:
                out += unit_block(u)
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "FACTIONS.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
