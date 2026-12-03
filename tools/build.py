#!/usr/bin/env python3
"""Build the Starnoth add-on into ../Starnoth from roster.py, maps.py and art.py.

Usage: python3 tools/build.py [--no-art]
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import art  # noqa: E402
import lcars  # noqa: E402
import ost  # noqa: E402
import maps  # noqa: E402
import lore  # noqa: E402
from roster import FACTIONS, FX, HEROES, MOVETYPES, RACES, TERRAIN_KEYS, TYPE_WORD, UNITS  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Starnoth")
ADDON = "Starnoth"
VERSION = "0.9.0"
TD = "wesnoth-Starnoth"

DISPLAY = {
    "Romulan Bird of Prey": "Romulan Bird-of-Prey",
    "Dderidex Warbird": "D’deridex Warbird",
    "Queens Vessel": "Queen’s Vessel",
}

# Units a side may recruit only once per game.
UNIQUE_RECRUITS = ["Emergency Medical Hologram"]

# Terrain: code, id, name, alias, image stem, variants, editor group, extra keys
TERRAINS = [
    ("Zs", "sn_space", "Open Space", "Gt", "space", 4, "flat", {}),
    ("Zn", "sn_nebula", "Nebula", "Ft", "nebula", 3, "forest", {}),
    ("Za", "sn_asteroids", "Asteroid Field", "Ht", "asteroids", 3, "rough", {}),
    ("Zd", "sn_dense", "Dense Asteroids", "Mt", "dense", 3, "rough", {}),
    ("Zi", "sn_ion", "Ion Storm", "St", "ion", 3, "water", {}),
    ("Zp", "sn_plasma", "Plasma Field", "Dt", "plasma", 3, "desert", {}),
    ("Zg", "sn_dust", "Dust Cloud", "Wst", "dust", 3, "water", {}),
    ("Zv", "planet", "Planetary System", "Vt", "planet", 6, "village", {"gives_income": "yes", "heals": "8",
                                                                          "income_description": '_ "Planetary system"',
                                                                          "income_description_ally": '_ "Allied planetary system"',
                                                                          "income_description_enemy": '_ "Enemy planetary system"',
                                                                          "income_description_own": '_ "Owned planetary system"'}),
    ("Zc", "shipyard", "Shipyard", None, "castle", 1, "castle", {"recruit_onto": "yes"}),
    ("Zk", "shipyard_command", "Shipyard Command", "Zc", "keep", 1, "castle",
     {"recruit_onto": "yes", "recruit_from": "yes"}),
    ("Zx", "sn_blackhole", "Black Hole", "Xt", "blackhole", 1, "obstacle", {}),
    ("Zy", "sn_star", "Star", "Xt", "star", 1, "obstacle", {}),
]

ANIMATED = {"castle", "keep"}

# Cloud terrains: plain starfield base plus one soft cloud image per hex that is
# larger than the hex, so it fades out across the border into the neighbours.
CLOUDS = {"Zn": "nebula", "Zi": "ion", "Zp": "plasma", "Zg": "dust"}

TERRAIN_HELP = {
    "sn_space": "Open space offers little cover but easy movement for every ship.",
    "sn_nebula": "Nebulae scramble sensors and hide ships. Cloaking ships become invisible inside them.",
    "sn_asteroids": "Asteroid fields provide cover but slow down larger ships.",
    "sn_dense": "Densely packed asteroids. Heavy ships cannot enter them at all.",
    "sn_ion": "Ion storms disrupt shields and engines. Cloaking ships can hide inside them.",
    "sn_plasma": "Plasma fields burn at shields and slow most ships.",
    "sn_dust": "Thick clouds of dust and grit clog engines and scour hulls, leaving ships sluggish and exposed.",
    "planet": "Planetary systems work like villages: they supply income and repair ships in orbit, healing 8 HP per turn.",
    "shipyard": "Shipyards are fortified orbital docks where new ships are built and commissioned.",
    "shipyard_command": "The command station of a shipyard. Leaders recruit ships from here.",
    "sn_blackhole": "Nothing escapes a black hole.",
    "sn_star": "A star. Flying into it would be a short trip.",
}

ABILITY_MACROS = {
    "heals4": "{ABILITY_HEALS}",
    "heals8": "{ABILITY_EXTRA_HEAL}",
    "cures": "{ABILITY_CURES}",
    "leadership": "{ABILITY_LEADERSHIP}",
    "skirmisher": "{ABILITY_SKIRMISHER}",
    "regenerates": "{ABILITY_REGENERATES}",
    "cloak": "{SN_ABILITY_CLOAK}",
    "nightcloak": "{SN_ABILITY_DEEP_CLOAK}",
}
SPECIAL_MACROS = {
    "slows": "{WEAPON_SPECIAL_SLOW}",
    "marksman": "{WEAPON_SPECIAL_MARKSMAN}",
    "berserk": "{WEAPON_SPECIAL_BERSERK}",
    "backstab": "{WEAPON_SPECIAL_BACKSTAB}",
    "drains": "{WEAPON_SPECIAL_DRAIN}",
    "poison": "{WEAPON_SPECIAL_POISON}",
    "assimilate": "{SN_WEAPON_SPECIAL_ASSIMILATE}",
}
FACTION_DIR = {"sn_federation": "federation", "sn_vidiian": "vidiian", "sn_romulan": "romulan",
               "sn_species8472": "species8472", "sn_borg": "borg"}


def uid(name):
    return "sn_" + name.replace("'", "").replace("’", "").replace(" ", "_").replace("-", "_")


def disp(name):
    return DISPLAY.get(name, name.replace("'", "’"))


def q(s):
    return s.replace('"', '""')


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def save_png(img, path):
    full = os.path.join(ROOT, "images", path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    img.save(full, optimize=True)


def indent(text, n):
    pad = " " * n
    return "\n".join(pad + line if line.strip() else "" for line in text.splitlines())


# ---------------------------------------------------------------------------
# WML emitters
# ---------------------------------------------------------------------------

def main_cfg():
    return f"""#textdomain {TD}
[textdomain]
    name="{TD}"
    path="data/add-ons/{ADDON}/translations"
[/textdomain]

# Starnoth: a space-opera multiplayer add-on. Units, terrain and maps only;
# the core Wesnoth rules are unchanged.

#ifdef MULTIPLAYER
[binary_path]
    path=data/add-ons/{ADDON}
[/binary_path]

{{~add-ons/{ADDON}/macros.cfg}}
{{~add-ons/{ADDON}/terrain.cfg}}
{{~add-ons/{ADDON}/theme.cfg}}

# Colours for the Help pages' terrain icons (keyed by terrain id).
[color_range]
    id=planet
    rgb=995B51,FFE0DB,24190F,713C33
    name= _ "Planet"
[/color_range]
[color_range]
    id=shipyard
    rgb=6A7FA0,DDE6F5,1A2232,46546E
    name= _ "Shipyard"
[/color_range]

[units]
    {{~add-ons/{ADDON}/units}}

#ifdef SN_ERA
    # In Starnoth games, hide every non-Starnoth unit and race from the Help.
    [hide_help]
        all=yes
        [not]
            race={",".join(RACES)}
        [/not]
    [/hide_help]
#endif
[/units]

{{~add-ons/{ADDON}/era}}
{{~add-ons/{ADDON}/scenarios}}
#endif

#ifdef EDITOR
[binary_path]
    path=data/add-ons/{ADDON}
[/binary_path]

{{~add-ons/{ADDON}/terrain.cfg}}
#endif
"""


def music_playlist():
    """SN_MUSIC_PLAYLIST macro: every mastered soundtrack file (tools/ost.py), shuffled by Wesnoth."""
    blocks = []
    for i, (_, name, title) in enumerate(ost.TRACKS):
        if not os.path.exists(os.path.join(ROOT, "music", name + ".ogg")):
            continue
        extra = "        ms_before=1500\n" if not blocks else "        append=yes\n"
        blocks.append(f"""    [music]
        name={name}.ogg
        title= _ "{title}"
{extra}        ms_after=6000
    [/music]""")
    return ("# Starnoth soundtrack (starnoth-ost, mastered by tools/ost.py); Wesnoth shuffles the playlist.\n"
            "#define SN_MUSIC_PLAYLIST\n" + "\n".join(blocks) + "\n#enddef")


def macros_cfg():
    return f"""#textdomain {TD}

#define SN_ABILITY_CLOAK
    [hides]
        id=sn_cloak
        name= _ "cloak"
        female_name= _ "female^cloak"
        description= _ "This ship can engage its cloaking device inside a nebula or ion storm and remain undetected by its enemies.

Enemy units cannot see this unit while it is in a nebula or ion storm, except if they have units next to it. Any enemy unit that first discovers this unit immediately loses all its remaining movement."
        affect_self=yes
        [filter]
            [filter_location]
                terrain=Zn,Zi
            [/filter_location]
        [/filter]
    [/hides]
#enddef

#define SN_ABILITY_DEEP_CLOAK
    [hides]
        id=sn_deep_cloak
        name= _ "deep cloak"
        female_name= _ "female^deep cloak"
        description= _ "This ship carries an advanced cloaking device. It is invisible inside a nebula or ion storm, and anywhere in deep darkness.

Enemy units cannot see this unit while it is hidden, except if they have units next to it. Any enemy unit that first discovers this unit immediately loses all its remaining movement."
        affect_self=yes
        [filter]
            [filter_location]
                terrain=Zn,Zi
                [or]
                    time_of_day=chaotic
                [/or]
            [/filter_location]
        [/filter]
    [/hides]
#enddef

#define SN_WEAPON_SPECIAL_ASSIMILATE
    [plague]
        id=sn_assimilate
        name= _ "assimilate"
        description= _ "When a ship is destroyed by this attack, it is assimilated: it is replaced by an Assimilated Vessel on the side of the attacking ship. This does not work on Borg or Species 8472 ships, or on ships orbiting a planet."
        type=sn_Assimilated_Vessel
    [/plague]
#enddef

# Stellar cycle: lawful ships fight best in the light of a nearby star,
# chaotic ships in the dark between systems.
#define SN_TIME image id name lawful red green blue
    [time]
        id={{id}}
        name={{name}}
        image=misc/sn-tod-{{image}}.png
        lawful_bonus={{lawful}}
        red={{red}}
        green={{green}}
        blue={{blue}}
    [/time]
#enddef

#define SN_SCHEDULE
    {{SN_TIME dawn sn_dawn ( _ "Stellar Dawn") 0 -20 -10 10}}
    {{SN_TIME morning sn_morning ( _ "Solar High") 25 0 0 0}}
    {{SN_TIME afternoon sn_afternoon ( _ "Solar Wane") 25 5 -5 -10}}
    {{SN_TIME dusk sn_dusk ( _ "Ion Dusk") 0 -15 -25 5}}
    {{SN_TIME first_watch sn_first_watch ( _ "Deep Dark") -25 -60 -50 -10}}
    {{SN_TIME second_watch sn_second_watch ( _ "Null Watch") -25 -65 -55 -5}}
#enddef

#define SN_TRAIT id name help effects
    [trait]
        id={{id}}
        male_name={{name}}
        female_name={{name}}
        help_text={{help}}
        {{effects}}
    [/trait]
#enddef

#define SN_SHIP_TRAITS
    {{SN_TRAIT sn_reinforced ( _ "reinforced hull") ( _ "<italic>text='Reinforced hull'</italic>: +4 HP, +1 HP per level.") (
        [effect]
            apply_to=hitpoints
            increase_total=4
        [/effect]
        [effect]
            apply_to=hitpoints
            times=per level
            increase_total=1
        [/effect]
    )}}
    {{SN_TRAIT sn_veteran ( _ "veteran crew") ( _ "<italic>text='Veteran crew'</italic>: needs 20% less experience to advance.") (
        [effect]
            apply_to=max_experience
            increase=-20%
        [/effect]
    )}}
    {{SN_TRAIT sn_engines ( _ "tuned engines") ( _ "<italic>text='Tuned engines'</italic>: +1 movement, -5% HP.") (
        [effect]
            apply_to=movement
            increase=1
        [/effect]
        [effect]
            apply_to=hitpoints
            increase_total=-5%
        [/effect]
    )}}
    {{SN_TRAIT sn_overcharged ( _ "overcharged weapons") ( _ "<italic>text='Overcharged weapons'</italic>: +1 damage to close-range attacks, +1 HP.") (
        [effect]
            apply_to=attack
            range=melee
            increase_damage=1
        [/effect]
        [effect]
            apply_to=hitpoints
            increase_total=1
        [/effect]
    )}}
    {{SN_TRAIT sn_targeting ( _ "targeting scanners") ( _ "<italic>text='Targeting scanners'</italic>: +1 damage to long-range attacks.") (
        [effect]
            apply_to=attack
            range=ranged
            increase_damage=1
        [/effect]
    )}}
#enddef

{music_playlist()}

#define SN_SIDE SIDE TEAM TEAM_NAME
    [side]
        side={{SIDE}}
        canrecruit=yes
        controller=human
        team_name={{TEAM}}
        user_team_name={{TEAM_NAME}}
        fog=yes
        [ai]
            villages_per_scout=6
        [/ai]
    [/side]
#enddef
"""


def terrain_cfg():
    out = [f"#textdomain {TD}", "# Starnoth terrain. Each terrain aliases a core Wesnoth terrain, so movement and",
           "# defense follow the normal rules (e.g. Nebula behaves like forest).", ""]
    for code, tid, name, alias, stem, nvar, group, extra in TERRAINS:
        ex = "".join(f"    {k}={v}\n" for k, v in extra.items())
        alias_line = f"    aliasof={alias}\n" if alias else ""
        icon = f"{stem}-icon" if code in CLOUDS or code == "Zy" else stem
        out.append(f"""[terrain_type]
    symbol_image=starnoth/{icon}
    editor_image=starnoth/{icon}
    id={tid}
    name= _ "{name}"
    editor_name= _ "{name}"
    string={code}
{alias_line}{ex}    editor_group={group}
    help_topic_text= _ "{q(TERRAIN_HELP[tid])}"
[/terrain_type]
""")
    out.append("#ifndef NO_TERRAIN_GFX")
    for code, tid, name, alias, stem, nvar, group, extra in TERRAINS:
        variations = ";" + ";".join(str(i) for i in range(2, nvar + 1)) if nvar > 1 else ""
        var_line = f'\n                variations="{variations}"' if variations else ""
        img = f"starnoth/{stem}@V.png" if variations else f"starnoth/{stem}.png"
        if stem == "castle":  # blinking shipyard beacons
            img = f"starnoth/castle-A[1~{art.SHIPYARD_FRAMES}].png:350"
        if stem == "keep":  # slowly turning station
            img = f"starnoth/keep-A[01~{art.KEEP_FRAMES}].png:{art.KEEP_FRAME_MS}"
        if stem == "planet":  # slowly rotating planets
            img = f"starnoth/planet@V-A[01~{art.PLANET_FRAMES}].png:150"
        if stem in ("asteroids", "dense"):  # tumbling, drifting rocks
            img = f"starnoth/{stem}@V-A[01~{art.ASTEROID_FRAMES}].png:150"
        out.append(f"""[terrain_graphics]
    [tile]
        x=0
        y=0
        type={code}
        set_no_flag=base
        [image]
            name={img}{var_line}
            layer=-1000
        [/image]
    [/tile]
    probability=100
[/terrain_graphics]
""")
    for code, stem in CLOUDS.items():
        nvar = next(t[5] for t in TERRAINS if t[0] == code)
        variations = ";" + ";".join(str(i) for i in range(2, nvar + 1))
        cloud_name = f"starnoth/{stem}-cloud@V.png"
        if stem == "plasma":  # slowly flowing gas
            cloud_name = f"starnoth/plasma-cloud@V-A[01~{art.PLASMA_FRAMES}].png:280"
        out.append(f"""# soft {stem} cloud, cut by the engine into this hex and its six neighbours
[terrain_graphics]
    map="
, *
* , *
, 1
* , *
, *"
    [tile]
        pos=1
        type={code}
    [/tile]
    probability=100
    [image]
        name={cloud_name}
        variations="{variations}"
        layer=-900
        base=90,144
        center=90,144
    [/image]
[/terrain_graphics]
""")
    out.append("""# star: corona fades out over the neighbouring hexes
[terrain_graphics]
    map="
, *
* , *
, 1
* , *
, *"
    [tile]
        pos=1
        type=Zy
    [/tile]
    probability=100
    [image]
        name=starnoth/star-glow.png
        layer=-850
        base=90,144
        center=90,144
    [/image]
[/terrain_graphics]
""")
    out.append(f"""# random lightning strikes inside ion storms
[terrain_graphics]
    [tile]
        x=0
        y=0
        type=Zi
        [image]
            name=starnoth/ion-bolt@V-A[01~{art.ION_FRAMES}].png:100
            variations=";2;3"
            layer=-800
        [/image]
    [/tile]
    probability=100
[/terrain_graphics]
""")
    out.append("#endif")
    return "\n".join(out) + "\n"


def movetypes_wml():
    out = []
    for name, m in MOVETYPES.items():
        sect = []
        for tag in ("movement_costs", "defense", "resistance"):
            keys = TERRAIN_KEYS if tag != "resistance" else ["blade", "pierce", "impact", "fire", "cold", "arcane"]
            body = "\n".join(f"        {k}={m[tag][k]}" for k in keys)
            sect.append(f"    [{tag}]\n{body}\n    [/{tag}]")
        out.append(f"[movetype]\n    name={name}\n" + "\n".join(sect) + "\n[/movetype]\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Help text (Wesnoth builds its Eras/Factions/Races pages from these)
# ---------------------------------------------------------------------------

def unit_link(name):
    return f"<ref>dst='unit_{uid(name)}' text='{disp(name)}'</ref>"


def bullets(items):
    return "\n".join(f"• {x}" for x in items)


def table(rows):
    return "\n".join(f"<bold>text='{a}'</bold> — {b}" for a, b in rows)


def faction_help(f):
    g = lore.GUIDES[f["id"]]
    race_dir = FACTION_DIR[f["race"]]
    img = f"units/{race_dir}/{uid(f['leader'][0])[3:].lower()}.png"
    return (f"<img>src='{img}~SCALE(144,144)' align='middle'</img>\n\n"
            f"{f['description']}\n\n"
            f"<header>text='Leader'</header>\n"
            f"Always commanded by <bold>text='{HEROES[f['id']][1]}'</bold> aboard the "
            f"{unit_link(HEROES[f['id']][0])}.\n\n"
            f"<header>text='Strengths'</header>\n{bullets(g['strengths'])}\n\n"
            f"<header>text='Weaknesses'</header>\n{bullets(g['weaknesses'])}\n\n"
            f"<header>text='Tactics'</header>\n{bullets(g['tactics'])}\n\n"
            f"<header>text='Key ships'</header>\n{bullets(unit_link(n) for n in g['key'])}")


def race_help(f):
    g = lore.GUIDES[f["id"]]
    return (f"{g['lore']}\n\n{f['description']}\n\n"
            f"<header>text='Ship hulls'</header>\n{table(lore.HULLS)}\n\n"
            f"<header>text='Traits'</header>\n{lore.TRAITS_TEXT}\n\n"
            f"<header>text='Weapon types'</header>\n"
            f"{table((a, f'{b} ({c})') for a, b, c in lore.DAMAGE_TABLE)}")


def era_help_plain():
    """Plain-text era overview: the game setup screen renders this with Pango, so no Help tags."""
    rows = lambda items: "\n".join(f"  • {a} — {b}" for a, b in items)  # noqa: E731
    return (f"{lore.ERA_OVERVIEW}\n\n"
            "Weapon types (the game shows the standard Wesnoth names):\n"
            f"{rows((f'{a} = {b}', c) for a, b, c in lore.DAMAGE_TABLE)}\n\n"
            f"Terrain:\n{rows(lore.TERRAIN_TABLE)}\n\n"
            f"Stellar cycle (time of day):\n{rows(lore.TIME_TABLE)}")


def era_help():
    links = ", ".join(f"<ref>dst='faction_sn_era_sn_{f['id']}' text='{f['name']}'</ref>" for f in FACTIONS)
    return (f"{lore.ERA_OVERVIEW}\n\nFactions: {links}\n\n"
            f"<header>text='Weapon types'</header>\n"
            f"The game shows the standard Wesnoth damage types. In Starnoth they mean:\n"
            f"{table((f'{a} = {b}', c) for a, b, c in lore.DAMAGE_TABLE)}\n\n"
            f"<header>text='Terrain'</header>\n{table(lore.TERRAIN_TABLE)}\n\n"
            f"<header>text='Stellar cycle'</header>\n"
            f"Time of day is replaced by a six-turn stellar cycle:\n{table(lore.TIME_TABLE)}\n\n"
            f"<header>text='Ship hulls'</header>\n{table(lore.HULLS)}\n\n"
            f"<header>text='Traits'</header>\n{lore.TRAITS_TEXT}")


# Built-in race traits (always present, on top of one random ship trait).
RACE_TRAITS = {
    "sn_borg": ("sn_collective", "collective",
                "<italic>text='Collective'</italic>: Borg vessels cannot be assimilated or poisoned.",
                ["unpoisonable", "unplagueable"]),
    "sn_species8472": ("sn_fluidic", "fluidic biology",
                       "<italic>text='Fluidic biology'</italic>: Species 8472 cells reject Borg nanoprobes, so "
                       "their ships cannot be assimilated.",
                       ["unplagueable"]),
}


def races_wml():
    out = []
    by_race = {f["race"]: f for f in FACTIONS}
    for rid, (single, plural) in RACES.items():
        f = by_race[rid]
        names = f["names"]
        if rid in RACE_TRAITS:
            tid, tname, thelp, statuses = RACE_TRAITS[rid]
            effects = "".join(f"""
        [effect]
            apply_to=status
            add={st}
        [/effect]""" for st in statuses)
            traits = f"""    num_traits=2
    ignore_global_traits=yes
    [trait]
        id={tid}
        availability=musthave
        male_name= _ "{tname}"
        female_name= _ "{tname}"
        help_text= _ "{thelp}"{effects}
    [/trait]
    {{SN_SHIP_TRAITS}}"""
        else:
            traits = """    num_traits=2
    ignore_global_traits=yes
    {SN_SHIP_TRAITS}"""
        out.append(f"""[race]
    id={rid}
    male_name= _ "race^{single}"
    female_name= _ "race^{single}"
    plural_name= _ "race^{plural}"
    description= _ "{q(race_help(f))}"
{traits}
    name_generator= _ <<
main={names}
>>
[/race]
""")
    return "\n".join(out)


def attack_anim(unit_img, a):
    proj, col, icon, hit, miss = FX[a["fx"]]
    if a["range"] == "ranged" and proj:
        if proj == "ball":
            missile = f"""    missile_start_time=-200
    [missile_frame]
        duration=200
        image="projectiles/sn-{a['fx']}.png"
        image_diagonal="projectiles/sn-{a['fx']}.png"
    [/missile_frame]"""
        else:
            missile = f"""    missile_start_time=-160
    [missile_frame]
        duration=160
        image="projectiles/sn-{a['fx']}-n.png"
        image_diagonal="projectiles/sn-{a['fx']}-ne.png"
    [/missile_frame]"""
        return f"""[attack_anim]
    [filter_attack]
        name={a['id']}
    [/filter_attack]
    start_time=-300
{missile}
    [frame]
        image="{unit_img}:300"
        halo="halo/sn-flash-{a['fx']}.png:150"
        halo_x=12
    [/frame]
    {{SOUND:HIT_AND_MISS {hit} {miss} -250}}
[/attack_anim]"""
    return f"""[attack_anim]
    [filter_attack]
        name={a['id']}
    [/filter_attack]
    start_time=-250
    offset=0.0~0.55:200,0.55~0.0:250
    [frame]
        image="{unit_img}:200"
    [/frame]
    [frame]
        image="{unit_img}:250"
        halo="halo/sn-flash-{a['fx']}.png:120"
        halo_x=18
    [/frame]
    {{SOUND:HIT_AND_MISS {hit} {miss} -50}}
[/attack_anim]"""


def unit_wml(u):
    race_dir = FACTION_DIR[u["race"]]
    img = f"units/{race_dir}/{uid(u['name'])[3:].lower()}.png"
    adv = ",".join(uid(a) for a in u["adv"]) if u["adv"] else "null"
    abil = ""
    if "cures" in u["abilities"]:  # ABILITY_CURES already includes heals +8
        u["abilities"] = [x for x in u["abilities"] if x != "heals8"]
    if u["abilities"]:
        abil = "    [abilities]\n" + "\n".join(f"        {ABILITY_MACROS[x]}" for x in u["abilities"]) + \
               "\n    [/abilities]\n"
    attacks = []
    for a in u["attacks"]:
        _, _, icon, _, _ = FX[a["fx"]]
        specials = ""
        if a["specials"]:
            specials = "        [specials]\n" + "\n".join(f"            {SPECIAL_MACROS[s]}" for s in a["specials"]) + \
                       "\n        [/specials]\n"
        attacks.append(f"""    [attack]
        name={a['id']}
        description= _ "{a['label']}"
        icon=attacks/sn-{a['fx']}.png
        type={a['type']}
        range={a['range']}
        damage={a['damage']}
        number={a['number']}
{specials}    [/attack]""")
    overrides = ""
    for tag, key in (("resistance", "resist"), ("defense", "defense"), ("movement_costs", "costs")):
        if u[key]:
            body = "\n".join(f"        {k}={v}" for k, v in u[key].items())
            overrides += f"    [{tag}]\n{body}\n    [/{tag}]\n"
    words = sorted({f"{TYPE_WORD[a['type']]} = {a['type']}" for a in u["attacks"]})
    note = "\n\n" + "Weapon types: " + ", ".join(words) + "."
    anims = "\n".join(indent(attack_anim(img, a), 4) for a in u["attacks"])
    amla = "    {AMLA_DEFAULT}\n" if not u["adv"] else ""
    return f"""#textdomain {TD}
[unit_type]
    id={uid(u['name'])}
    name= _ "{disp(u['name'])}"
    race={u['race']}
    image="{img}"
    hitpoints={u['hp']}
    movement_type={u['move']}
    movement={u['mp']}
    experience={u['xp']}
    level={u['level']}
    alignment={u['align']}
    advances_to={adv}
    cost={u['cost']}
    usage={u['usage']}
    die_sound=explosion.ogg
    description= _ "{q(u['desc'] + note)}"
{amla}{abil}{overrides}{chr(10).join(attacks)}
    [death]
        start_time=0
        [frame]
            image="{img}~O(0.8):150"
            halo="halo/sn-explode-[1~6].png:80"
        [/frame]
        [frame]
            image="{img}~O(0):330"
        [/frame]
    [/death]
{anims}
[/unit_type]
"""


def era_cfg():
    sides = []
    for f in FACTIONS:
        leaders = ",".join(uid(x) for x in f["leader"])
        recruits = ",".join(uid(x) for x in f["recruit"])
        img_unit = f["leader"][0]
        race_dir = FACTION_DIR[f["race"]]
        sides.append(f"""    [multiplayer_side]
        id=sn_{f['id']}
        name= _ "{f['name']}"
        image="units/{race_dir}/{uid(img_unit)[3:].lower()}.png"
        type=random
        leader={leaders}
        random_leader={leaders}
        recruit={recruits}
        terrain_liked=Zs
        description= _ "{q(faction_help(f))}"
        [ai]
            recruitment_pattern={f['pattern']}
        [/ai]
    [/multiplayer_side]
""")
    hero_events = "\n".join(f"""        [modify_unit]
            [filter]
                type={uid(ship)}
                canrecruit=yes
            [/filter]
            name= _ "{who}"
            unrenamable=yes
        [/modify_unit]""" for ship, who in HEROES.values())
    unique_events = "".join(f"""
    # {disp(n)}: one per side per game. Once recruited, it leaves the recruit list for good.
    [event]
        name=recruit
        first_time_only=no
        [filter]
            type={uid(n)}
        [/filter]
        [disallow_recruit]
            side=$unit.side
            type={uid(n)}
        [/disallow_recruit]
    [/event]
""" for n in UNIQUE_RECRUITS)
    return f"""#textdomain {TD}
[era]
    id=sn_era
    name= _ "Starnoth"
    define=SN_ERA
    description= _ "{q(era_help_plain())}"
    require_era=yes

    {{RANDOM_SIDE}}

    # Starship terminology for the top bar's tooltips (the values come from the engine).
    [event]
        name=preload
        first_time_only=no
        [lua]
            code=<<
local _ = wesnoth.textdomain "wesnoth-Starnoth"
local NL = string.char(10, 10)
local gd = wesnoth.interface and wesnoth.interface.game_display
local function retitle(name, tip)
    if not gd then return end
    local old = gd[name]
    if not old then return end
    gd[name] = function()
        local r = old()
        if type(r) == "table" then
            for i, el in ipairs(r) do
                if type(el[2]) == "table" and el[2].tooltip then el[2].tooltip = tip end
            end
        end
        return r
    end
end
retitle("gold", _"Dilithium crystals" .. NL .. _"The dilithium your fleet has stockpiled to commission new ships and keep the fleet running.")
retitle("villages", _"Planetary systems" .. NL .. _"The fraction of known planetary systems your side controls.")
retitle("num_units", _"Ships" .. NL .. _"The total number of ships in your fleet.")
retitle("upkeep", _"Upkeep" .. NL .. _"Dilithium spent at the end of every turn to keep your fleet running. The first number is what will actually be deducted: one per ship level not supported by your planetary systems. The second is the total upkeep you would pay if you lost every planetary system.")
retitle("income", _"Net income" .. NL .. _"The dilithium you gain or lose each turn, after planetary income and upkeep.")
>>
        [/lua]
    [/event]

{unique_events}
    # Name each faction's hero leader when the game starts.
    [event]
        name=prestart
{hero_events}
    [/event]
{''.join(sides)}[/era]
"""


def scenario_cfg(key, title, desc, m):
    nplayers = len(m.starts)
    # Every side is its own team by default (free-for-all); players can pick
    # alliances in the game setup screen's team settings.
    sides = "\n".join(f'    {{SN_SIDE {i} team{i} ( _ "teamname^Fleet {i}")}}' for i in range(1, nplayers + 1))
    return f"""#textdomain {TD}
[multiplayer]
    id=sn_{key}
    name= _ "Starnoth {title}"
    description= _ "{q(desc)}"
    map_data="{{~add-ons/{ADDON}/maps/{key}.map}}"
    random_start_time=yes
    theme=sn_lcars
    allow_era=sn_era
    require_scenario=yes

    {{SN_SCHEDULE}}
    {{SN_MUSIC_PLAYLIST}}

{sides}
[/multiplayer]
"""


# ---------------------------------------------------------------------------
# Images
# ---------------------------------------------------------------------------

def build_images():
    lcars.build(save_png)
    # Wesnoth's footprints live in its top-level images/ folder, which is searched before any
    # add-on, so the starmap course line goes into the user-data images/ folder instead
    # (copied there by install.sh; it applies to every Wesnoth game while installed).
    def save_override(img, path):
        full = os.path.join(os.path.dirname(ROOT), "userdata-overrides", "images", path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        img.save(full, optimize=True)
    lcars.build_course(save_override)
    for u in UNITS:
        style, params = u["art"]
        img = art.draw_ship(style, params)
        save_png(img, f"units/{FACTION_DIR[u['race']]}/{uid(u['name'])[3:].lower()}.png")
    for code, tid, name, alias, stem, nvar, group, extra in TERRAINS:
        for v in range(nvar):
            suffix = "" if v == 0 else str(v + 1)
            save_png(art.terrain_tile(stem, v), f"terrain/starnoth/{stem}{suffix}.png")
            if stem in ("asteroids", "dense"):
                for f in range(art.ASTEROID_FRAMES):
                    save_png(art.asteroid_tile(stem, v, f), f"terrain/starnoth/{stem}{suffix}-A{f + 1:02d}.png")
            if stem == "planet":
                for f in range(art.PLANET_FRAMES):
                    save_png(art.planet_tile(v, f), f"terrain/starnoth/planet{suffix}-A{f + 1:02d}.png")
        if stem == "keep":
            for f in range(art.KEEP_FRAMES):
                save_png(art.terrain_tile(stem, f), f"terrain/starnoth/keep-A{f + 1:02d}.png")
        elif stem in ANIMATED:
            for f in range(art.SHIPYARD_FRAMES):
                save_png(art.terrain_tile(stem, f), f"terrain/starnoth/{stem}-A{f + 1}.png")
    for code, stem in CLOUDS.items():
        nvar = next(t[5] for t in TERRAINS if t[0] == code)
        for v in range(nvar):
            suffix = "" if v == 0 else str(v + 1)
            save_png(art.cloud_blob(stem, v), f"terrain/starnoth/{stem}-cloud{suffix}.png")
            if stem == "plasma":
                for f in range(art.PLASMA_FRAMES):
                    save_png(art.plasma_blob(v, f), f"terrain/starnoth/plasma-cloud{suffix}-A{f + 1:02d}.png")
        save_png(art.cloud_icon(stem), f"terrain/starnoth/{stem}-icon.png")
    save_png(art.star_glow(), "terrain/starnoth/star-glow.png")
    save_png(art.star_icon(), "terrain/starnoth/star-icon.png")
    for tid in ("planet", "shipyard"):
        save_png(art.terrain_type_icon(tid, 16), f"icons/terrain/terrain_type_{tid}.png")
        save_png(art.terrain_type_icon(tid, 30), f"icons/terrain/terrain_type_{tid}_30.png")
    for v in range(3):
        for f in range(art.ION_FRAMES):
            save_png(art.ion_bolt_frame(v, f), f"terrain/starnoth/ion-bolt{'' if v == 0 else v + 1}-A{f + 1:02d}.png")
    for key, (proj, col, icon, _, _) in FX.items():
        rgba = col + (255,)
        if proj == "ball":
            save_png(art.projectile_ball(rgba, r=3 if key not in ("plasma", "thalaron") else 4),
                     f"projectiles/sn-{key}.png")
        elif proj == "bolt":
            save_png(art.projectile_bolt(rgba), f"projectiles/sn-{key}-n.png")
            save_png(art.projectile_bolt(rgba, diagonal=True), f"projectiles/sn-{key}-ne.png")
        save_png(art.halo_flash(rgba), f"halo/sn-flash-{key}.png")
        save_png(art.attack_icon(icon, rgba), f"attacks/sn-{key}.png")
    for i, fr in enumerate(art.explosion_frames(), 1):
        save_png(fr, f"halo/sn-explode-{i}.png")
    tods = {
        "dawn": (("#1a2240", "#5a4a70"), (20, 34, 6, "#ffb070"), None),
        "morning": (("#203a70", "#4a78b0"), (62, 12, 7, "#fff0b0"), None, 0.4),
        "afternoon": (("#2a3a6a", "#7a6a80"), (100, 16, 7, "#ffd090"), None, 0.2),
        "dusk": (("#1a1838", "#3a3070"), (112, 34, 5, "#ff7a50"), "#5080ff"),
        "first_watch": (("#05060e", "#10142a"), None, "#402a70"),
        "second_watch": (("#030409", "#0a0d1c"), None, "#203060"),
    }
    for k, spec in tods.items():
        save_png(art.tod_image(*spec), f"misc/sn-tod-{k}.png")


def build():
    no_art = "--no-art" in sys.argv
    if os.path.isdir(ROOT):
        for sub in ("units", "era", "scenarios", "maps", "terrain.cfg", "macros.cfg", "theme.cfg", "_main.cfg"):
            p = os.path.join(ROOT, sub)
            if os.path.isdir(p):
                shutil.rmtree(p)
            elif os.path.exists(p):
                os.remove(p)
        if not no_art and os.path.isdir(os.path.join(ROOT, "images")):
            shutil.rmtree(os.path.join(ROOT, "images"))
    names = {u["name"] for u in UNITS}
    for u in UNITS:
        for a in u["adv"]:
            assert a in names, f"{u['name']} advances to unknown unit {a}"
    for f in FACTIONS:
        for n in f["recruit"] + f["leader"]:
            assert n in names, f"{f['id']} references unknown unit {n}"

    write("_main.cfg", main_cfg())
    # add-on metadata (Wesnoth reads the version from here) and the folder the text domain points to
    write("_server.pbl", f"""title="{ADDON}"
type="mp_era"
version="{VERSION}"
author="topi"
description="Star Trek themed multiplayer era: five Delta Quadrant factions (Voyager era) with hero leaders, space terrain, four maps, an LCARS interface and an original soundtrack. Fan project for private games."
""")
    write("translations/README.txt", "Translation (.mo) files for the wesnoth-Starnoth text domain go here.\n")
    write("macros.cfg", macros_cfg())
    write("terrain.cfg", terrain_cfg())
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme.cfg"), encoding="utf-8") as f:
        write("theme.cfg", f.read())
    write("units/_movetypes.cfg", f"#textdomain {TD}\n" + movetypes_wml() + "\n" + races_wml())
    for u in UNITS:
        write(f"units/{FACTION_DIR[u['race']]}_{uid(u['name'])[3:]}.cfg", unit_wml(u))
    write("era/era.cfg", era_cfg())
    for key, (fn, title, desc) in maps.MAPS.items():
        m = fn()
        write(f"maps/{key}.map", m.render())
        write(f"scenarios/{key}.cfg", scenario_cfg(key, title, desc, m))
    if not no_art:
        build_images()
    print(f"Built {len(UNITS)} units, {len(TERRAINS)} terrains, {len(maps.MAPS)} maps into {ROOT}")


if __name__ == "__main__":
    build()
