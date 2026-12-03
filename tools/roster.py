"""Starnoth unit roster: factions, movetypes, units and their stats.

Edit numbers here and re-run build.py. Damage-type mapping onto Wesnoth's six
engine types (the engine labels stay the same, so descriptions mention both):

    blade  = phaser       (directed energy beams)
    pierce = torpedo      (photon / quantum warheads)
    impact = kinetic      (ramming, tractor shear, mass drivers)
    fire   = plasma       (disruptors, plasma torpedoes)
    cold   = polaron      (polaron beams, energy dampeners)
    arcane = subspace     (Borg cutting beams, thalaron radiation)
"""

TERRAIN_KEYS = ["flat", "forest", "hills", "mountains", "swamp_water", "sand", "shallow_water", "planet",
                "shipyard", "castle", "village", "reef", "cave", "frozen", "fungus", "deep_water", "unwalkable", "impassable"]

# Terrain meaning in Starnoth:
# flat=Open Space, forest=Nebula, hills=Asteroid Field, mountains=Dense Asteroids,
# swamp_water=Ion Storm, sand=Plasma Field, shallow_water=Dust Cloud,
# planet=Planet (its own terrain type), shipyard=Shipyard (its own terrain type).  Others are unused filler.

X = 99  # unreachable


def mt(cost, defense, resist):
    filler_cost = {"reef": 2, "cave": 2, "frozen": 2, "fungus": 2, "deep_water": X, "unwalkable": X, "impassable": X}
    filler_def = {"reef": 70, "cave": 60, "frozen": 70, "fungus": 60, "deep_water": 80, "unwalkable": 80,
                  "impassable": 80}
    keys9 = TERRAIN_KEYS[:9]
    c = dict(zip(keys9, cost))
    c.update(filler_cost)
    c["village"] = c["planet"]  # core villages/castles, if a ship ever lands on a mainline map
    c["castle"] = c["shipyard"]
    d = dict(zip(keys9, defense))
    d.update(filler_def)
    d["village"] = d["planet"]
    d["castle"] = d["shipyard"]
    r = dict(zip(["blade", "pierce", "impact", "fire", "cold", "arcane"], resist))
    return {"movement_costs": c, "defense": d, "resistance": r}


# defense values are Wesnoth "chance to be hit" (lower is better)
#                 space neb ast dense ion plasma grav planet base
MOVETYPES = {
    "sn_cruiser": mt([1, 2, 2, 3, 3, 2, 3, 1, 1], [60, 50, 50, 40, 70, 70, 80, 40, 40], [100, 100, 100, 100, 100, 100]),
    "sn_heavy":   mt([1, 2, 3, X, 3, 2, 4, 1, 1], [70, 60, 60, 60, 80, 80, 80, 50, 40], [80, 90, 80, 100, 110, 110]),
    "sn_light":   mt([1, 1, 1, 2, 2, 1, 2, 1, 1], [50, 40, 40, 40, 60, 60, 70, 40, 40], [110, 90, 120, 110, 100, 100]),
    "sn_cloaker": mt([1, 1, 2, 3, 2, 2, 3, 1, 1], [60, 40, 50, 40, 60, 70, 80, 40, 40], [100, 110, 100, 90, 100, 100]),
    "sn_borg":    mt([1, 2, 2, 2, 2, 2, 2, 1, 1], [70, 60, 60, 60, 70, 70, 70, 60, 60], [70, 100, 110, 80, 80, 120]),
    # Species 8472: organic hulls shrug off energy weapons; nanoprobe-laced torpedoes (pierce) hurt
    "sn_bioship": mt([1, 1, 2, 3, 2, 2, 3, 1, 1], [60, 50, 50, 40, 60, 70, 80, 40, 40], [80, 120, 100, 90, 100, 80]),
}

# ---------------------------------------------------------------------------
# Weapon effects: (projectile kind, colour, icon kind, hit sound, miss sound)
# ---------------------------------------------------------------------------
FX = {
    "phaser":    ("bolt", (255, 150, 60), "beam", "magic-missile-1.ogg", "magic-missile-1-miss.ogg"),
    "torpedo":   ("ball", (255, 90, 50), "torpedo", "magic-missile-2.ogg", "magic-missile-2-miss.ogg"),
    "quantum":   ("ball", (110, 170, 255), "torpedo", "magic-missile-3.ogg", "magic-missile-3-miss.ogg"),
    "disruptor": ("bolt", (90, 255, 90), "bolt", "lightning.ogg", "lightning-miss.ogg"),
    "plasma":    ("ball", (110, 255, 120), "ball", "flame-big.ogg", "flame-big-miss.ogg"),
    "spiral":    ("bolt", (255, 190, 80), "bolt", "fire.wav", "flame-big-miss.ogg"),
    "polaron":   ("bolt", (190, 120, 255), "beam", "magic-dark.ogg", "magic-dark-miss.ogg"),
    "polaron_t": ("ball", (200, 140, 255), "torpedo", "magic-dark-big.ogg", "magic-dark-big-miss.ogg"),
    "dampener":  ("ball", (140, 255, 230), "pulse", "magic-faeriefire.ogg", "magic-faeriefire-miss.ogg"),
    "tractor":   ("ball", (110, 190, 255), "tractor", "magic-faeriefire.ogg", "magic-faeriefire-miss.ogg"),
    "cutting":   ("bolt", (70, 255, 110), "beam", "magic-dark-big.ogg", "magic-dark-big-miss.ogg"),
    "borg_t":    ("ball", (80, 255, 120), "torpedo", "magic-missile-2.ogg", "magic-missile-2-miss.ogg"),
    "thalaron":  ("ball", (170, 255, 170), "pulse", "magic-dark-big.ogg", "magic-dark-big-miss.ogg"),
    "pulse":     ("ball", (150, 200, 255), "pulse", "magic-holy-1.ogg", "magic-holy-miss-1.ogg"),
    "phage":     ("ball", (200, 230, 90), "torpedo", "magic-missile-2.ogg", "magic-missile-2-miss.ogg"),
    "bioenergy": ("bolt", (255, 200, 70), "beam", "magic-holy-1.ogg", "magic-holy-miss-1.ogg"),
    "telepathy": ("ball", (220, 140, 255), "pulse", "magic-faeriefire.ogg", "magic-faeriefire-miss.ogg"),
    # melee-only effects (no projectile)
    "boarding":  (None, (255, 120, 80), "boarding", "axe.ogg", "miss-1.ogg"),
    "ram":       (None, (255, 200, 120), "ram", "mace.ogg", "mace-miss.ogg"),
    "assimilate": (None, (70, 255, 110), "assimilate", "magic-dark.ogg", "magic-dark-miss.ogg"),
    "claws":     (None, (255, 210, 120), "ram", "claws.ogg", "miss-1.ogg"),
}

TYPE_WORD = {"blade": "phaser", "pierce": "torpedo", "impact": "kinetic", "fire": "plasma",
             "cold": "polaron", "arcane": "subspace"}


def A(id_, label, type_, range_, dmg, num, fx, specials=()):
    return dict(id=id_, label=label, type=type_, range=range_, damage=dmg, number=num, fx=fx,
                specials=list(specials))


# ---------------------------------------------------------------------------
# Factions
# ---------------------------------------------------------------------------
FACTIONS = [
    dict(id="Federation", race="sn_federation", name="United Federation of Planets",
         names="USS Enterprise|USS Defiant|USS Reliant|USS Excalibur|USS Lexington|USS Hood|USS Yorktown|"
               "USS Intrepid|USS Endeavour|USS Valiant|USS Saratoga|USS Melbourne|USS Farragut|USS Constellation|"
               "USS Potemkin|USS Republic|USS Bozeman|USS Titan|USS Cerritos|USS Kearsarge|USS Archer|USS Discovery|"
               "USS Ahwahnee|USS Merrimack|USS Prometheus|USS Shenzhou|USS Aventine|USS Equinox|USS Thunderchild",
         description="The <bold>text='United Federation of Planets'</bold> has come to the Delta Quadrant with "
                     "USS Voyager and the ships that rallied to her. Starfleet relies on accurate phaser arrays and "
                     "torpedo spreads, shuttles that scout ahead, and a holographic doctor who can turn the Borg's own "
                     "nanoprobes against the enemy. Strongest in the light of a nearby star.",
         recruit=["Miranda Cruiser", "Oberth Science Vessel", "Shuttlecraft", "Steamrunner Frigate",
                  "Saladin Destroyer", "Emergency Medical Hologram"],
         leader=["USS Voyager"],
         pattern="fighter,fighter,archer,mixed fighter,scout,healer"),
    dict(id="Vidiian", race="sn_vidiian", name="Vidiian Sodality",
         names="Sodality Vessel Dereth|Motura's Hope|Sulan's Hand|Denara|Etheel|Harvester Kel|Phage Run|"
               "Ninth Graft|Sodality Ship Rais|Vidiian 117|Vidiian 340|Long Harvest|Second Heart|Donor Fleet 9|"
               "Healer's Due|Grafter Tav|Surgeon Pel|Silent Ward",
         description="The <bold>text='Vidiian Sodality'</bold> is a dying people. For two thousand years the Phage "
                     "has eaten away at their bodies, and they survive by harvesting organs from other species. "
                     "Vidiian ships hold their prey with tractor beams, drain them with surgical boarding teams and "
                     "infect them with Phage bio-weapons. They fight best in the darkness between stars.",
         recruit=["Vidiian Warship", "Vidiian Harvester", "Vidiian Scout", "Vidiian Bioweapon Frigate",
                  "Vidiian Medical Ship"],
         leader=["Sodality Command Ship"],
         pattern="fighter,fighter,mixed fighter,scout,archer,healer"),
    dict(id="Romulan", race="sn_romulan", name="Romulan Star Empire",
         names="IRW Valdore|IRW Khazara|IRW Decius|IRW T'Met|IRW Haakona|IRW Belak|IRW Terix|IRW Devoras|"
               "IRW Genorex|IRW Vrax|IRW Rakhar|IRW Aidoann|IRW Ranarth|IRW Talvath|IRW Sheuz|IRW Kevratas|"
               "IRW Narada|IRW Scimitar|IRW Dhael|IRW Ra'nodaz",
         description="The <bold>text='Romulan Star Empire'</bold> wages war from the shadows. Cloaked warbirds hide in "
                     "nebulae, Tal Shiar operatives strike exposed flanks, and slow but devastating plasma torpedoes "
                     "finish the job. Romulan hulls are fragile and they have no repair ships.",
         recruit=["Mogai Escort", "Romulan Bird of Prey", "Talon Scout", "Tal Shiar Infiltrator",
                  "Reman Assault Ship"],
         leader=["Valdore Warbird", "Shrike Warbird", "Norexan Recon Ship", "Tal Shiar Operative", "Reman Warbird"],
         pattern="fighter,mixed fighter,archer,scout,fighter"),
    dict(id="Species8472", race="sn_species8472", name="Species 8472",
         names="Fluidic One|Singularity 3|Bioship 8472-A|Bioship 8472-C|The Weed|Undying|Tide of Flesh|Deep Current|"
               "Third Prong|Rift Born|Pale Hunter|Spawn of the Fluid|Nine as One|Silent Tide|Cold Bloom|Old Swell",
         description="<bold>text='Species 8472'</bold> come from fluidic space, a realm with no stars at all. Their "
                     "living bioships tear through hulls with bio-energy that the Borg cannot adapt to, and their "
                     "cells cannot be assimilated. They fight best in the twilight between light and dark.",
         recruit=["Bioship", "Singularity Scout", "Lancer Bioship", "Telepath Bioship", "Spawning Pod"],
         leader=["Bioship Alpha"],
         pattern="fighter,fighter,archer,mixed fighter,scout,healer"),
    dict(id="Borg", race="sn_borg", name="The Borg Collective",
         names="Cube 001|Cube 112|Cube 247|Cube 630|Sphere 9|Sphere 16|Unimatrix 01|Unimatrix 325|Probe 42|"
               "Tactical 13|Node 7|Vinculum 3|Cube 1138|Sphere 74|Diamond 2|Unimatrix Zero",
         description="<bold>text='The Borg Collective'</bold> rules the Delta Quadrant. Its cubes are everywhere: "
                     "cheap, slow and relentless. Adaptive shielding shrugs off phasers and disruptors, tractor beams "
                     "pin enemies in place, and fallen foes are assimilated into new Borg vessels. Borg are vulnerable "
                     "to torpedoes, ramming and subspace weapons.",
         recruit=["Borg Cube", "Assimilated Vessel", "Borg Probe", "Borg Pyramid", "Borg Regeneration Node"],
         leader=["Queens Vessel"],
         pattern="fighter,fighter,fighter,mixed fighter,scout,archer,fighter"),
]

RACES = {
    "sn_federation": ("Federation", "Federation"),
    "sn_vidiian": ("Vidiian", "Vidiians"),
    "sn_romulan": ("Romulan", "Romulans"),
    "sn_species8472": ("Species 8472", "Species 8472"),
    "sn_borg": ("Borg", "Borg"),
}

# ---------------------------------------------------------------------------
# Units
# ---------------------------------------------------------------------------
UNITS = []


def U(name, race, level, cost, hp, mp, xp, move, align, adv, usage, attacks, art, desc,
      abilities=(), resist=None, defense=None, costs=None, id_=None, traits=True):
    UNITS.append(dict(id=id_ or name, name=name, race=race, level=level, cost=cost, hp=hp, mp=mp, xp=xp,
                      move=move, align=align, adv=adv, usage=usage, attacks=attacks, art=art, desc=desc,
                      abilities=list(abilities), resist=resist, defense=defense, costs=costs, traits=traits))


F = "sn_federation"
# ---- Federation (lawful) ----
U("Miranda Cruiser", F, 1, 15, 40, 5, 40, "sn_cruiser", "lawful", ["Excelsior Cruiser"], "fighter",
  [A("phaser", "phaser burst", "blade", "melee", 7, 3, "phaser"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 6, 2, "torpedo")],
  ("federation", dict(saucer=(7, 12, 11), roll_bar=True, nacelles=[(-14, -2, 7.5, 2.4), (-14, -2, -7.5, 2.4)])),
  "A sturdy workhorse of Starfleet. The Miranda class lacks a secondary hull but carries a weapons pod capable of "
  "trading blows at close range.")
U("Excelsior Cruiser", F, 2, 32, 56, 5, 100, "sn_cruiser", "lawful", ["Sovereign Flagship"], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 10, 3, "phaser"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 8, 3, "torpedo")],
  ("federation", dict(saucer=(9, 11, 10), neck=(-2, 4, 3), secondary=(-6, 9, 3.5),
                      nacelles=[(-20, -4, 8, 2.6), (-20, -4, -8, 2.6)], scale=1.05)),
  "A long-serving heavy cruiser with an improved warp core. Excelsior-class ships anchor Starfleet battle lines.")
U("Sovereign Flagship", F, 3, 52, 74, 5, 150, "sn_cruiser", "lawful", [], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 13, 3, "phaser"),
   A("torpedo", "quantum torpedo", "pierce", "ranged", 12, 3, "quantum")],
  ("federation", dict(saucer=(8, 13, 9), neck=(-4, 2, 3), secondary=(-8, 9, 3),
                      nacelles=[(-22, -6, 8.5, 2.4), (-22, -6, -8.5, 2.4)], scale=1.12, cx=37)),
  "The pride of Starfleet. A Sovereign-class flagship coordinates every ship around it.",
  abilities=["leadership"])
U("Oberth Science Vessel", F, 1, 16, 26, 5, 34, "sn_cruiser", "lawful", ["Olympic Hospital Ship"], "healer",
  [A("deflector", "deflector pulse", "impact", "melee", 4, 2, "pulse"),
   A("tractor", "tractor beam", "impact", "ranged", 5, 2, "tractor", ["slows"])],
  ("federation", dict(saucer=(6, 9, 8), nacelles=[(-13, -1, 6, 2.2), (-13, -1, -6, 2.2)], scale=0.92)),
  "A small science ship with extensive sickbay facilities. Its medical teams patch up adjacent ships each turn, "
  "and its tractor beam can hold an enemy in place.", abilities=["heals4"])
U("Olympic Hospital Ship", F, 2, 30, 38, 5, 90, "sn_cruiser", "lawful", [], "healer",
  [A("deflector", "deflector pulse", "impact", "melee", 5, 2, "pulse"),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("federation", dict(saucer=(0, 0.1, 0.1), sphere=(6, 8.5), nacelles=[(-14, -2, 6.5, 2.4), (-14, -2, -6.5, 2.4)])),
  "A dedicated hospital ship. Its medical bays can cure poisonings and repair heavy damage to adjacent allies.",
  abilities=["cures", "heals8"])
U("Shuttlecraft", F, 1, 14, 28, 8, 34, "sn_light", "lawful", ["Delta Flyer"], "scout",
  [A("phaser", "phaser", "blade", "melee", 5, 2, "phaser"),
   A("torpedo", "micro-torpedo", "pierce", "ranged", 4, 3, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), shuttle=(7, 3.2), scale=0.95)),
  "A Type-9 shuttlecraft: small, fast and expendable. Voyager loses them by the dozen, and builds more.")
U("Delta Flyer", F, 2, 26, 40, 9, 80, "sn_light", "lawful", [], "scout",
  [A("phaser", "phaser", "blade", "melee", 7, 3, "phaser"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 6, 3, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), arrow=(11, 5), nacelles=[(-11, 3, 6.5, 1.8), (-11, 3, -6.5, 1.8)],
                      scale=0.95, hull="#b7bcc6")),
  "A shuttle hand-built by Voyager's crew, with Borg-derived armor and a parametallic hull. It slips past enemy "
  "picket lines.", abilities=["skirmisher"])
U("Emergency Medical Hologram", F, 1, 20, 30, 6, 50, "sn_light", "lawful", [], "healer",
  [A("nanoprobe", "nanoprobe injection", "arcane", "melee", 6, 2, "assimilate", ["assimilate"]),
   A("hypospray", "sedative hypospray", "cold", "ranged", 4, 2, "dampener", ["slows"])],
  ("hologram", dict()),
  "Please state the nature of the medical emergency. Voyager's doctor, a hologram running on a mobile emitter. "
  "He repairs adjacent ships, and his Borg nanoprobes turn any ship he destroys into an Assimilated Vessel for the "
  "Federation.\n\nUnique: a side can recruit only one Emergency Medical Hologram per game.",
  abilities=["heals4"], resist={"blade": 120, "pierce": 70, "impact": 70, "fire": 100, "cold": 100, "arcane": 120},
  id_="Emergency Medical Hologram")
U("Steamrunner Frigate", F, 1, 15, 32, 5, 40, "sn_cruiser", "lawful", ["Akira Strike Cruiser"], "archer",
  [A("phaser", "phaser", "blade", "melee", 4, 2, "phaser"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 6, 3, "torpedo")],
  ("federation", dict(saucer=(6, 11, 10), nacelles=[(-13, 0, 9, 2.4), (-13, 0, -9, 2.4)], roll_bar=False)),
  "A frigate built around its torpedo launchers. Dangerous at range, but vulnerable up close.")
U("Akira Strike Cruiser", F, 2, 30, 46, 5, 90, "sn_cruiser", "lawful", [], "archer",
  [A("phaser", "phaser", "blade", "melee", 6, 2, "phaser"),
   A("torpedo", "torpedo spread", "pierce", "ranged", 8, 4, "torpedo", ["marksman"])],
  ("federation", dict(saucer=(7, 12, 12), roll_bar=True, nacelles=[(-15, -2, 9, 2.4), (-15, -2, -9, 2.4)],
                      scale=1.05)),
  "A carrier-cruiser bristling with torpedo launchers. Its targeting computers rarely miss.")
U("Saladin Destroyer", F, 1, 19, 46, 4, 42, "sn_heavy", "lawful", ["Defiant Escort"], "fighter",
  [A("phaser", "phaser cannon", "blade", "melee", 10, 2, "phaser"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 5, 1, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), arrow=(11, 7), scale=1.0)),
  "A heavily armored destroyer built to absorb punishment. Slow, but a solid wall in front of a shipyard.")
U("Defiant Escort", F, 2, 34, 62, 4, 100, "sn_heavy", "lawful", [], "fighter",
  [A("phaser", "pulse phaser cannons", "blade", "melee", 13, 3, "phaser"),
   A("torpedo", "quantum torpedo", "pierce", "ranged", 14, 1, "quantum")],
  ("federation", dict(saucer=(0, 0.1, 0.1), arrow=(13, 8), scale=1.05)),
  "Officially an escort. In practice, a warship built to fight the Borg.")

# ---- Vidiian Sodality (chaotic) ----
# Replaces the Klingons. Same chaotic slot and similar firepower, but with drain (organ harvesting),
# poison (Phage bio-weapons) and a healer, paid for with slightly thinner hulls (the Phage).
V = "sn_vidiian"
U("Vidiian Warship", V, 1, 15, 40, 5, 40, "sn_cruiser", "chaotic", ["Vidiian Battle Cruiser"], "fighter",
  [A("disruptor", "particle disruptor", "fire", "melee", 8, 2, "disruptor"),
   A("torpedo", "energy torpedo", "pierce", "ranged", 5, 2, "torpedo")],
  ("vidiian", dict(length=14, width=9)),
  "The standard Vidiian warship: an angular, heavily armed hull that closes in fast and pounds its prey at close "
  "range.")
U("Vidiian Battle Cruiser", V, 2, 32, 56, 5, 100, "sn_cruiser", "chaotic", ["Sodality Flagship"], "fighter",
  [A("disruptor", "particle disruptor", "fire", "melee", 12, 2, "disruptor"),
   A("torpedo", "energy torpedo", "pierce", "ranged", 7, 2, "torpedo")],
  ("vidiian", dict(length=16, width=11, scale=1.05)),
  "A larger Vidiian warship with reinforced armor and heavier disruptor banks.")
U("Sodality Flagship", V, 3, 50, 74, 5, 150, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "particle disruptor", "fire", "melee", 15, 3, "disruptor"),
   A("torpedo", "energy torpedo", "pierce", "ranged", 9, 3, "torpedo")],
  ("vidiian", dict(length=19, width=13, scale=1.1, ridge=True)),
  "A capital ship of the Vidiian Sodality. Its commanders coordinate the harvest fleets around it.",
  abilities=["leadership"])
U("Vidiian Harvester", V, 1, 17, 34, 5, 40, "sn_light", "chaotic", ["Vidiian Harvest Ship"], "mixed fighter",
  [A("boarding", "harvesting team", "blade", "melee", 6, 3, "boarding", ["drains"]),
   A("tractor", "tractor beam", "impact", "ranged", 4, 2, "tractor", ["slows"])],
  ("vidiian", dict(length=12, width=8, pods=True, hull="#6b6a52")),
  "A harvesting ship. Its tractor beam holds a victim in place while surgical teams beam aboard to take the organs "
  "the Phage has destroyed in their own bodies.")
U("Vidiian Harvest Ship", V, 2, 31, 48, 5, 90, "sn_light", "chaotic", [], "mixed fighter",
  [A("boarding", "harvesting team", "blade", "melee", 8, 3, "boarding", ["drains"]),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("vidiian", dict(length=14, width=10, pods=True, hull="#6b6a52", scale=1.05)),
  "A veteran harvest ship whose crews have taken organs from a hundred species.")
U("Vidiian Scout", V, 1, 14, 30, 8, 34, "sn_light", "chaotic", ["Vidiian Interceptor"], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 5, 3, "disruptor"),
   A("torpedo", "energy torpedo", "pierce", "ranged", 4, 2, "torpedo")],
  ("vidiian", dict(length=11, width=6, scale=0.95, hull="#5c6450")),
  "A fast patrol ship that roams the Delta Quadrant looking for healthy crews to harvest.")
U("Vidiian Interceptor", V, 2, 26, 42, 8, 80, "sn_light", "chaotic", [], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 7, 3, "disruptor"),
   A("torpedo", "energy torpedo", "pierce", "ranged", 6, 2, "torpedo")],
  ("vidiian", dict(length=12, width=7, hull="#5c6450")),
  "An up-gunned patrol ship that runs down fleeing prey.")
U("Vidiian Bioweapon Frigate", V, 1, 16, 32, 5, 40, "sn_cruiser", "chaotic", ["Vidiian Plague Cruiser"], "archer",
  [A("disruptor", "disruptor", "fire", "melee", 4, 2, "disruptor"),
   A("phage", "Phage bio-torpedo", "pierce", "ranged", 5, 2, "phage", ["poison"])],
  ("vidiian", dict(length=13, width=8, hull="#56604a", tanks=True)),
  "A frigate that fires torpedoes laced with the Phage. Infected crews keep weakening until they are cured or "
  "reach a planet.")
U("Vidiian Plague Cruiser", V, 2, 30, 46, 5, 90, "sn_cruiser", "chaotic", [], "archer",
  [A("disruptor", "disruptor", "fire", "melee", 6, 2, "disruptor"),
   A("phage", "Phage bio-torpedo", "pierce", "ranged", 7, 3, "phage", ["poison"])],
  ("vidiian", dict(length=15, width=10, hull="#56604a", tanks=True, scale=1.05)),
  "A heavy bio-weapon carrier. Few crews survive a full Phage barrage.")
U("Vidiian Medical Ship", V, 1, 16, 28, 5, 34, "sn_cruiser", "chaotic", ["Vidiian Surgical Ship"], "healer",
  [A("boarding", "surgical team", "blade", "melee", 4, 2, "boarding", ["drains"]),
   A("disruptor", "disruptor", "fire", "ranged", 4, 2, "disruptor")],
  ("vidiian", dict(length=12, width=8, hull="#7a7a66", medical=True)),
  "The Vidiians are the finest surgeons in the quadrant. Their medical ships patch up adjacent ships every turn.",
  abilities=["heals4"])
U("Vidiian Surgical Ship", V, 2, 30, 38, 5, 90, "sn_cruiser", "chaotic", [], "healer",
  [A("boarding", "surgical team", "blade", "melee", 5, 2, "boarding", ["drains"]),
   A("disruptor", "disruptor", "fire", "ranged", 6, 2, "disruptor")],
  ("vidiian", dict(length=14, width=10, hull="#7a7a66", medical=True, scale=1.05)),
  "A floating surgical bay. It cures infections and repairs heavy damage on adjacent allies.",
  abilities=["cures", "heals8"])

# ---- Romulan (chaotic) ----
R = "sn_romulan"
U("Mogai Escort", R, 1, 16, 38, 5, 40, "sn_cruiser", "chaotic", ["Valdore Warbird"], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 7, 3, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 12, 1, "plasma")],
  ("romulan", dict(head=(12, 4, 3), span=13, length=20, feathers=3)),
  "A modern Romulan escort with disruptor banks and a single heavy plasma torpedo.")
U("Valdore Warbird", R, 2, 32, 54, 5, 100, "sn_cruiser", "chaotic", ["Dderidex Warbird"], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 10, 3, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 17, 1, "plasma")],
  ("romulan", dict(head=(14, 4.5, 3.5), span=16, length=24, double=True, feathers=3, scale=1.05)),
  "A powerful warbird whose double-winged hull carries heavy plasma armaments.")
U("Dderidex Warbird", R, 3, 54, 78, 5, 150, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 13, 3, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 22, 1, "plasma")],
  ("romulan", dict(head=(16, 4.5, 3.5), span=19, length=28, double=True, feathers=4, scale=1.1,
                   beak_glow=True, hull="#4a8060")),
  "An enormous warbird that can hide in a nebula despite its size.", abilities=["cloak"])
U("Romulan Bird of Prey", R, 1, 16, 30, 6, 38, "sn_cloaker", "chaotic", ["Shrike Warbird"], "mixed fighter",
  [A("disruptor", "disruptor", "fire", "melee", 5, 2, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 13, 1, "plasma")],
  ("romulan", dict(head=(10, 3.5, 2.8), span=14, length=16, feathers=3, hull="#6f8f70")),
  "A cloaking raider that hides in nebulae and ion storms before unleashing a plasma torpedo.",
  abilities=["cloak"])
U("Shrike Warbird", R, 2, 30, 42, 6, 90, "sn_cloaker", "chaotic", [], "mixed fighter",
  [A("disruptor", "disruptor", "fire", "melee", 7, 2, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 17, 1, "plasma", ["marksman"])],
  ("romulan", dict(head=(12, 3.8, 3), span=17, length=18, feathers=4, hull="#6f8f70", scale=1.05)),
  "A fast-attack warbird that hides in nebulae and ion storms. Its targeting systems make its plasma torpedo "
  "hard to dodge.", abilities=["cloak"])
U("Talon Scout", R, 1, 14, 28, 8, 34, "sn_light", "chaotic", ["Norexan Recon Ship"], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 5, 2, "disruptor"),
   A("plasma", "plasma charge", "fire", "ranged", 7, 1, "plasma")],
  ("romulan", dict(head=(8, 3, 2.5), span=9, length=12, feathers=2, scale=0.95)),
  "A small reconnaissance ship that relies on speed rather than armor.")
U("Norexan Recon Ship", R, 2, 25, 38, 9, 80, "sn_light", "chaotic", [], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 6, 3, "disruptor"),
   A("plasma", "plasma charge", "fire", "ranged", 10, 1, "plasma")],
  ("romulan", dict(head=(9, 3.2, 2.6), span=11, length=14, feathers=2, double=True)),
  "A long-range recon vessel used to spy on and harass enemy supply lines.")
U("Tal Shiar Infiltrator", R, 1, 17, 30, 6, 40, "sn_cloaker", "chaotic", ["Tal Shiar Operative"],
  "mixed fighter",
  [A("boarding", "sabotage team", "blade", "melee", 5, 3, "boarding", ["backstab"]),
   A("disruptor", "disruptor", "fire", "ranged", 4, 2, "disruptor")],
  ("romulan", dict(head=(10, 3, 2.5), span=10, length=16, feathers=1, hull="#3b4a44")),
  "A Tal Shiar ship whose operatives beam into the exposed flanks of enemy vessels to sabotage them.")
U("Tal Shiar Operative", R, 2, 30, 40, 7, 90, "sn_cloaker", "chaotic", [], "mixed fighter",
  [A("boarding", "sabotage team", "blade", "melee", 8, 3, "boarding", ["backstab"]),
   A("disruptor", "disruptor", "fire", "ranged", 6, 2, "disruptor")],
  ("romulan", dict(head=(11, 3.4, 2.8), span=12, length=18, feathers=1, hull="#3b4a44", scale=1.05)),
  "Elite Tal Shiar agents. Nobody sees them coming.", abilities=["nightcloak"])
U("Reman Assault Ship", R, 1, 18, 40, 4, 42, "sn_heavy", "chaotic", ["Reman Warbird"], "fighter",
  [A("boarding", "Reman boarding party", "blade", "melee", 6, 3, "boarding"),
   A("thalaron", "thalaron pulse", "arcane", "ranged", 6, 2, "thalaron", ["drains"])],
  ("romulan", dict(head=(11, 4.5, 3.5), span=13, length=20, feathers=5, hull="#4a4f4a", double=True)),
  "A dark, heavily armored ship crewed by Remans. Its thalaron emitters sap the life from enemy crews to sustain "
  "its own.")
U("Reman Warbird", R, 2, 34, 58, 4, 100, "sn_heavy", "chaotic", [], "fighter",
  [A("boarding", "Reman boarding party", "blade", "melee", 9, 3, "boarding"),
   A("thalaron", "thalaron pulse", "arcane", "ranged", 9, 3, "thalaron", ["drains"])],
  ("romulan", dict(head=(14, 5, 4), span=17, length=26, feathers=6, hull="#4a4f4a", double=True, scale=1.08,
                   beak_glow=True)),
  "A predatory Reman warship armed with an experimental thalaron array.")

# ---- Species 8472 (liminal) ----
# Replaces the Dominion. Liminal ships peak at Stellar Dawn and Ion Dusk and never take a time-of-day
# penalty (about +8% on average), so base damage is a little lower than the other factions'.
# Bio-energy (arcane) shreds the Borg; nanoprobe-laced torpedoes (pierce) are their weakness.
S = "sn_species8472"
U("Bioship", S, 1, 16, 40, 5, 40, "sn_bioship", "liminal", ["Battle Bioship"], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 6, 3, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 5, 2, "bioenergy")],
  ("bioship", dict(length=13, width=10)),
  "A living ship grown in fluidic space. Its three hooked prongs tear into enemy hulls, and its organic armor shrugs "
  "off energy weapons.")
U("Battle Bioship", S, 2, 32, 56, 5, 100, "sn_bioship", "liminal", ["Bioship Array"], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 9, 3, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 7, 3, "bioenergy")],
  ("bioship", dict(length=15, width=12, scale=1.05)),
  "A mature bioship. A single one can cripple a Borg cube.")
U("Bioship Array", S, 3, 52, 74, 5, 150, "sn_bioship", "liminal", [], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 12, 3, "claws"),
   A("bioenergy", "focused bio-energy", "arcane", "ranged", 11, 3, "bioenergy")],
  ("bioship", dict(length=17, width=14, scale=1.1, core=2.4)),
  "The lead ship of a bioship formation. Linked together, nine of them can destroy a planet.",
  abilities=["leadership"])
U("Singularity Scout", S, 1, 15, 30, 8, 34, "sn_bioship", "liminal", ["Singularity Hunter"], "scout",
  [A("claws", "bio-claws", "impact", "melee", 5, 2, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 4, 2, "bioenergy")],
  ("bioship", dict(length=10, width=7, scale=0.9, hull="#b8a77e")),
  "A small bioship that slips out of fluidic space through a quantum singularity to scout ahead of the swarm.")
U("Singularity Hunter", S, 2, 26, 40, 9, 80, "sn_bioship", "liminal", [], "scout",
  [A("claws", "bio-claws", "impact", "melee", 7, 2, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 5, 3, "bioenergy")],
  ("bioship", dict(length=11, width=8, hull="#b8a77e")),
  "A hunter that moves through enemy lines as if they were not there.", abilities=["skirmisher"])
U("Lancer Bioship", S, 1, 16, 32, 5, 40, "sn_bioship", "liminal", ["Siege Bioship"], "archer",
  [A("claws", "bio-claws", "impact", "melee", 4, 2, "claws"),
   A("bioenergy", "bio-energy lance", "arcane", "ranged", 6, 3, "bioenergy")],
  ("bioship", dict(length=14, width=8, center=1.3)),
  "A bioship with an elongated central prong that focuses its bio-energy into a long-range lance.")
U("Siege Bioship", S, 2, 30, 46, 5, 90, "sn_bioship", "liminal", [], "archer",
  [A("claws", "bio-claws", "impact", "melee", 6, 2, "claws"),
   A("bioenergy", "bio-energy lance", "arcane", "ranged", 7, 4, "bioenergy", ["marksman"])],
  ("bioship", dict(length=16, width=9, center=1.35, scale=1.05)),
  "A siege bioship whose lance rarely misses.")
U("Telepath Bioship", S, 1, 16, 32, 5, 40, "sn_bioship", "liminal", ["Telepath Overseer"], "mixed fighter",
  [A("claws", "bio-claws", "impact", "melee", 5, 2, "claws"),
   A("telepathy", "telepathic assault", "cold", "ranged", 5, 2, "telepathy", ["slows"])],
  ("bioship", dict(length=12, width=10, hull="#a89878", core=2.0, glow=(220, 140, 255, 240))),
  "Species 8472 are powerful telepaths. This bioship floods enemy crews with alien thoughts, leaving them slow and "
  "confused.")
U("Telepath Overseer", S, 2, 32, 44, 5, 90, "sn_bioship", "liminal", [], "mixed fighter",
  [A("claws", "bio-claws", "impact", "melee", 7, 2, "claws"),
   A("telepathy", "telepathic assault", "cold", "ranged", 8, 2, "telepathy", ["slows"])],
  ("bioship", dict(length=14, width=12, hull="#a89878", core=2.4, glow=(220, 140, 255, 240), scale=1.05)),
  "A telepathic overseer that can paralyse a whole bridge crew.")
U("Spawning Pod", S, 1, 16, 28, 5, 34, "sn_bioship", "liminal", ["Fluidic Nursery"], "healer",
  [A("claws", "bio-claws", "impact", "melee", 4, 2, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 4, 2, "bioenergy")],
  ("bioship", dict(length=11, width=9, hull="#cbb991", pod=True)),
  "A soft-bodied pod that secretes healing fluid onto adjacent bioships.", abilities=["heals4"])
U("Fluidic Nursery", S, 2, 30, 38, 5, 90, "sn_bioship", "liminal", [], "healer",
  [A("claws", "bio-claws", "impact", "melee", 5, 2, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 6, 2, "bioenergy")],
  ("bioship", dict(length=13, width=11, hull="#cbb991", pod=True, scale=1.05)),
  "A nursery ship that regrows damaged tissue on adjacent allies and cures infections.",
  abilities=["cures", "heals8"])

# ---- Borg (neutral) ----
B = "sn_borg"
U("Assimilated Vessel", B, 0, 8, 20, 4, 24, "sn_borg", "neutral", ["Borg Drone Ship"], "mixed fighter",
  [A("assimilate", "assimilation", "arcane", "melee", 5, 2, "assimilate", ["assimilate"])],
  ("borg", dict(kind="assimilated", seed=3)),
  "A captured ship that has been grafted with Borg technology. Slow and weak, but any ship it destroys outside a "
  "planet's orbit is assimilated into a new vessel for the Collective.")
U("Borg Drone Ship", B, 1, 15, 32, 4, 50, "sn_borg", "neutral", [], "mixed fighter",
  [A("assimilate", "assimilation", "arcane", "melee", 7, 3, "assimilate", ["assimilate"])],
  ("borg", dict(kind="probe", scale=0.75, seed=4)),
  "A vessel fully rebuilt by the Collective, carrying many drones.")
U("Borg Probe", B, 1, 15, 30, 7, 36, "sn_borg", "neutral", ["Borg Sphere"], "scout",
  [A("cutting", "cutting beam", "arcane", "melee", 5, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 4, 2, "tractor", ["slows"])],
  ("borg", dict(kind="probe", scale=0.85, seed=5)),
  "A fast Borg scout. Its tractor beam holds targets until heavier ships arrive.",
  costs={"forest": 1, "hills": 1})
U("Borg Sphere", B, 2, 28, 46, 7, 80, "sn_borg", "neutral", [], "scout",
  [A("cutting", "cutting beam", "arcane", "melee", 7, 3, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("borg", dict(kind="sphere", scale=0.85, seed=6)),
  "A fast-moving Borg sphere that is often deployed ahead of a cube.", costs={"forest": 1, "hills": 1})
U("Borg Cube", B, 1, 16, 42, 4, 42, "sn_borg", "neutral", ["Borg Tactical Cube"], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 8, 2, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 5, 2, "borg_t")],
  ("borg", dict(kind="cube", scale=0.62, seed=7)),
  "Resistance is futile. The Collective builds cubes faster than anyone can destroy them: the most common Borg ship "
  "and the backbone of every Borg fleet.")
U("Borg Tactical Cube", B, 2, 32, 60, 4, 100, "sn_borg", "neutral", ["Borg Unimatrix Cube"], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 11, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 8, 2, "borg_t")],
  ("borg", dict(kind="cube", scale=0.82, seed=8, armor=True)),
  "A cube wrapped in extra armor plating, built to hold the line against Species 8472 and Starfleet alike.")
U("Borg Unimatrix Cube", B, 3, 60, 90, 4, 150, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 14, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 10, 2, "borg_t"),
   A("tractor", "tractor beam", "impact", "ranged", 10, 2, "tractor", ["slows"])],
  ("borg", dict(kind="cube", scale=1.0, seed=9, armor=True)),
  "A command cube housing a whole unimatrix of drones. It repairs itself, even in the middle of battle.",
  abilities=["regenerates"])
U("Borg Pyramid", B, 1, 16, 34, 4, 40, "sn_borg", "neutral", ["Borg Diamond"], "archer",
  [A("cutting", "cutting beam", "arcane", "melee", 5, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("borg", dict(kind="pyramid", scale=0.85, seed=10)),
  "A Borg support vessel that uses its tractor beam to slow and hold enemy ships.")
U("Borg Diamond", B, 2, 32, 48, 4, 90, "sn_borg", "neutral", [], "archer",
  [A("cutting", "cutting beam", "arcane", "melee", 7, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 8, 2, "tractor", ["slows"])],
  ("borg", dict(kind="diamond", scale=0.8, seed=11)),
  "A command vessel that links nearby Borg ships more tightly into the Collective.", abilities=["leadership"])
U("Borg Regeneration Node", B, 1, 16, 30, 4, 34, "sn_borg", "neutral", ["Borg Interlink Hub"], "healer",
  [A("cutting", "cutting beam", "arcane", "melee", 4, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 4, 2, "tractor", ["slows"])],
  ("borg", dict(kind="node", scale=0.8, seed=12)),
  "Two linked Borg modules that coordinate repairs on adjacent vessels.", abilities=["heals4"])
U("Borg Interlink Hub", B, 2, 30, 42, 4, 90, "sn_borg", "neutral", [], "healer",
  [A("cutting", "cutting beam", "arcane", "melee", 6, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("borg", dict(kind="node", scale=0.95, seed=13)),
  "A Borg interlink hub that cures and repairs adjacent Borg vessels.", abilities=["cures", "heals8"])

# ---- Hero leaders: every faction is always led by its named character ----
# HEROES[faction id] = (ship type, character name given to the leader at game start)
HEROES = {
    "Federation": ("USS Voyager", "Captain Kathryn Janeway"),
    "Vidiian": ("Sodality Command Ship", "Chief Surgeon Sulan"),
    "Romulan": ("IRW Khazara", "Commander Sela"),
    "Species8472": ("Bioship Alpha", "Valerie Archer"),
    "Borg": ("Queens Vessel", "The Borg Queen"),
}

U("USS Voyager", F, 2, 36, 56, 6, 120, "sn_cruiser", "lawful", [], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 9, 3, "phaser"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 10, 2, "torpedo")],
  ("federation", dict(saucer=(7, 13, 8), neck=(-6, 0, 3.4), secondary=(-6, 9, 3), hull="#c8cdd5",
                      nacelles=[(-20, -7, 8, 2.2), (-20, -7, -8, 2.2)], scale=1.08, cx=37)),
  "An Intrepid-class starship, small and fast, with bio-neural gel packs and variable-geometry nacelles. Captain "
  "Kathryn Janeway has brought her crew through seventy thousand light years of hostile space, and every ship "
  "near her fights harder for it.", abilities=["leadership"])
U("Sodality Command Ship", V, 2, 36, 60, 5, 120, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "particle disruptor", "fire", "melee", 12, 3, "disruptor"),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("vidiian", dict(length=18, width=12, scale=1.06, ridge=True, hull="#5e6a4e")),
  "The command ship of Sulan, a Vidiian surgeon who has spent his life fighting the Phage. He is brilliant, "
  "polite and utterly without mercy, and his captains follow him for the organs his raids bring home.",
  abilities=["leadership"])
U("IRW Khazara", R, 2, 36, 56, 5, 120, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 9, 3, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 18, 1, "plasma")],
  ("romulan", dict(head=(16, 4.5, 3.5), span=19, length=28, double=True, feathers=4, scale=1.06,
                   beak_glow=True, hull="#3f7a5a")),
  "A D’deridex-class warbird under Commander Sela, daughter of Tasha Yar and a Romulan general. Sela is cunning "
  "and patient, and her warbird can vanish into a nebula.", abilities=["leadership", "cloak"])
U("Bioship Alpha", S, 2, 36, 58, 5, 120, "sn_bioship", "liminal", [], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 9, 3, "claws"),
   A("bioenergy", "bio-energy beam", "arcane", "ranged", 9, 2, "bioenergy")],
  ("bioship", dict(length=16, width=13, scale=1.08, core=2.6, hull="#d0bb8c")),
  "The bioship of Valerie Archer, a Species 8472 infiltrator who once wore a human face to study Starfleet. Its "
  "living hull regrows damage, and the bioships around it move as one.", abilities=["leadership", "regenerates"])
U("Queens Vessel", B, 2, 36, 64, 4, 120, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 10, 3, "cutting"),
   A("assimilate", "assimilation", "arcane", "melee", 7, 2, "assimilate", ["assimilate"]),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("borg", dict(kind="diamond", scale=1.12, seed=21)),
  "The vessel of the Borg Queen, the voice of the Collective. She brings order to chaos, and her ship repairs "
  "itself while she directs the drones around her.", abilities=["leadership", "regenerates"])

for _f in FACTIONS:
    _f["leader"] = [HEROES[_f["id"]][0]]
