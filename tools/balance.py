#!/usr/bin/env python3
"""Static balance report for the Starnoth roster.

For every pair of recruitable units from different factions it works out one attack
exchange in open space (Wesnoth's combat rules: hit chance from terrain defense,
damage from resistances and the stellar cycle, the defender retaliating with an
attack of the same range), averaged over the six times of day. The attacker picks
the weapon that gives it the best trade, as the game's AI would.

Trade value of one exchange, in gold:
    damage dealt / defender HP * defender cost  -  damage taken / attacker HP * attacker cost
A positive number means the attacker comes out ahead for what it cost.

Usage: python3 tools/balance.py            # prints the report as Markdown
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roster  # noqa: E402

TOD = [0, 25, 25, 0, -25, -25]  # Stellar Dawn .. Null Watch (lawful_bonus)
MAX_LIMINAL = 25
UNITS = {u["id"]: u for u in roster.UNITS}
FACTION_NAMES = {f["id"]: f["name"] for f in roster.FACTIONS}


def tod_bonus(align, lb):
    if align == "lawful":
        return lb
    if align == "chaotic":
        return -lb
    if align == "liminal":
        return max(0, MAX_LIMINAL - abs(lb))
    return 0


def resist(u, t):
    r = roster.MOVETYPES[u["move"]]["resistance"][t]
    if u.get("resist"):
        r = u["resist"].get(t, r)
    return r


def defense(u, terrain="flat"):
    d = roster.MOVETYPES[u["move"]]["defense"][terrain]
    if u.get("defense"):
        d = u["defense"].get(terrain, d)
    return d


def round_damage(base, mult):
    """Wesnoth's rounding: to nearest, halves rounded towards the base damage."""
    v = base * mult
    lo = int(v)
    frac = v - lo
    if frac > 0.5 or (frac == 0.5 and mult > 1):
        lo += 1
    return max(1, lo)


def strike(att, atk_unit, def_unit, lb, offense):
    """Expected damage of one weapon against def_unit at one time of day."""
    mult = (1 + tod_bonus(atk_unit["align"], lb) / 100) * resist(def_unit, att["type"]) / 100
    dmg = round_damage(att["damage"], mult)
    cth = defense(def_unit) / 100
    if "marksman" in att["specials"] and offense:
        cth = max(cth, 0.6)
    hits = cth * att["number"]
    exp = dmg * hits
    extra = 0.0
    if "poison" in att["specials"] and def_unit["race"] != "sn_borg":
        p_any = 1 - (1 - cth) ** att["number"]
        extra += 8 * p_any  # one turn of poison
    if "slows" in att["specials"]:
        extra += exp * 0.25  # rough value of halving the target's next attack
    heal = exp / 2 if "drains" in att["specials"] else 0.0
    return exp, extra, heal


def exchange(a, d):
    """Average over the stellar cycle of the best exchange a can start against d."""
    best = None
    for att in a["attacks"]:
        tot = dict(dealt=0.0, taken=0.0)
        for lb in TOD:
            dealt, extra, heal = strike(att, a, d, lb, True)
            ret = [w for w in d["attacks"] if w["range"] == att["range"]]
            taken = 0.0
            if ret:
                vals = [strike(w, d, a, lb, False) for w in ret]
                t, tx, th = max(vals, key=lambda v: v[0] + v[1])
                taken = t + tx - heal
                dealt -= th
            tot["dealt"] += (dealt + extra) / len(TOD)
            tot["taken"] += taken / len(TOD)
        value = tot["dealt"] / d["hp"] * d["cost"] - tot["taken"] / a["hp"] * a["cost"]
        if best is None or value > best["value"]:
            best = dict(value=value, weapon=att["label"], **tot)
    return best


def recruits(fid):
    f = next(f for f in roster.FACTIONS if f["id"] == fid)
    return [UNITS[n] for n in f["recruit"]]


def main():
    fids = [f["id"] for f in roster.FACTIONS]
    out = ["# Starnoth balance report (static)", "",
           "Trade value in gold per attack exchange in open space, averaged over the stellar cycle. "
           "Positive: the attacker gains more than it loses. See tools/balance.py for the method.", ""]

    # faction vs faction: average trade of every recruit pair, both directions
    out += ["## Faction matchups", "",
            "Row faction's average edge over the column faction (attacking and defending combined).", ""]
    out.append("| | " + " | ".join(FACTION_NAMES[f] for f in fids) + " |")
    out.append("|---" * (len(fids) + 1) + "|")
    totals = {}
    for fa in fids:
        row = []
        for fb in fids:
            if fa == fb:
                row.append("—")
                continue
            vals = []
            for a in recruits(fa):
                for d in recruits(fb):
                    vals.append(exchange(a, d)["value"] - exchange(d, a)["value"])
            v = sum(vals) / len(vals)
            totals.setdefault(fa, []).append(v)
            row.append(f"{v:+.2f}")
        out.append(f"| **{FACTION_NAMES[fa]}** | " + " | ".join(row) + " |")
    out += ["", "Average edge over all opponents: " +
            ", ".join(f"{FACTION_NAMES[f]} {sum(v) / len(v):+.2f}" for f, v in totals.items()), ""]

    # per-unit value: how well each recruit trades against every enemy recruit
    out += ["## Recruits", "",
            "Attack: average trade when this unit attacks. Defend: average trade when it is attacked "
            "(positive = it wins the exchange). Per gold: (attack + defend) / cost.", "",
            "| Faction | Unit | Lvl | Cost | HP | MP | Attack | Defend | Per gold |",
            "|---|---|---|---|---|---|---|---|---|"]
    rows = []
    for fa in fids:
        enemies = [d for fb in fids if fb != fa for d in recruits(fb)]
        for u in recruits(fa):
            atk = sum(exchange(u, d)["value"] for d in enemies) / len(enemies)
            dfn = -sum(exchange(d, u)["value"] for d in enemies) / len(enemies)
            rows.append((fa, u, atk, dfn, (atk + dfn) / u["cost"]))
    pg = sorted(r[4] for r in rows)
    lo_cut, hi_cut = pg[len(pg) // 6], pg[-(len(pg) // 6) - 1]
    for fa, u, atk, dfn, per in rows:
        flag = " ▲" if per > hi_cut else (" ▼" if per < lo_cut else "")
        out.append(f"| {FACTION_NAMES[fa]} | {u['name']} | {u['level']} | {u['cost']} | {u['hp']} | {u['mp']} | "
                   f"{atk:+.2f} | {dfn:+.2f} | {per:+.3f}{flag} |")
    out += ["", "▲ top sixth, ▼ bottom sixth by value per gold.", ""]
    print("\n".join(out))


if __name__ == "__main__":
    main()
