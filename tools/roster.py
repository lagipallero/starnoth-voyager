"""Starnoth unit roster: factions, movetypes, units and their stats.

Edit numbers here and re-run build.py. Damage-type mapping onto Wesnoth's six
engine types (the engine labels stay the same, so descriptions mention both):

    blade  = phaser       (directed energy beams)
    pierce = torpedo      (photon / quantum warheads)
    impact = kinetic      (ramming, tractor shear, mass drivers)
    fire   = plasma       (disruptors)
    cold   = polaron      (polaron beams, energy dampeners)
    arcane = subspace     (Borg cutting beams, nanoprobes, bio-energy)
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
    "sn_borg":    mt([1, 2, 2, 2, 2, 2, 2, 1, 1], [70, 60, 60, 60, 70, 70, 70, 60, 60], [60, 100, 110, 70, 70, 110]),
    # Species 8472: organic hulls shrug off energy weapons; nanoprobe-laced torpedoes (pierce) hurt
    "sn_bioship": mt([1, 1, 2, 3, 2, 2, 3, 1, 1], [60, 50, 50, 40, 60, 70, 80, 40, 40], [80, 110, 100, 90, 100, 80]),
}

# ---------------------------------------------------------------------------
# Weapon effects: (projectile kind, colour, icon kind, hit sound, miss sound)
# ---------------------------------------------------------------------------
FX = {
    "phaser":    ("bolt", (255, 150, 60), "beam", "magic-missile-1.ogg", "magic-missile-1-miss.ogg"),
    "torpedo":   ("ball", (255, 90, 50), "torpedo", "magic-missile-2.ogg", "magic-missile-2-miss.ogg"),
    "quantum":   ("ball", (110, 170, 255), "torpedo", "magic-missile-3.ogg", "magic-missile-3-miss.ogg"),
    "disruptor": ("bolt", (90, 255, 90), "bolt", "lightning.ogg", "lightning-miss.ogg"),
    "spiral":    ("bolt", (255, 190, 80), "bolt", "fire.wav", "flame-big-miss.ogg"),
    "polaron":   ("bolt", (190, 120, 255), "beam", "magic-dark.ogg", "magic-dark-miss.ogg"),
    "polaron_t": ("ball", (200, 140, 255), "torpedo", "magic-dark-big.ogg", "magic-dark-big-miss.ogg"),
    "dampener":  ("ball", (140, 255, 230), "pulse", "magic-faeriefire.ogg", "magic-faeriefire-miss.ogg"),
    "tractor":   ("ball", (110, 190, 255), "tractor", "magic-faeriefire.ogg", "magic-faeriefire-miss.ogg"),
    "cutting":   ("bolt", (70, 255, 110), "beam", "magic-dark-big.ogg", "magic-dark-big-miss.ogg"),
    "borg_t":    ("ball", (80, 255, 120), "torpedo", "magic-missile-2.ogg", "magic-missile-2-miss.ogg"),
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
         names="USS Equinox|USS Rhode Island|USS Prometheus|USS Al-Batani|USS Billings|USS Bellerophon|"
               "USS Dauntless|USS Excelsior|Val Jean|Delta Flyer II|Cochrane|Drake|Sacajawea|Tereshkova|"
               "Chaffee|Alice|USS Intrepid|USS Pathfinder|USS Musashi|USS Pegasus",
         description="The <bold>text='United Federation of Planets'</bold> has come to the Delta Quadrant with "
                     "USS Voyager and the ships that rallied to her. Starfleet relies on accurate phaser arrays and "
                     "torpedo spreads, shuttles that scout ahead, and a holographic doctor who can turn the Borg's own "
                     "nanoprobes against the enemy. Strongest in the light of a nearby star.",
         recruit=["Intrepid Cruiser", "Excelsior Cruiser", "Nova Science Vessel", "Shuttlecraft", "Maquis Raider",
                  "Emergency Medical Hologram"],
         leader=["USS Voyager"],
         pattern="fighter,fighter,archer,scout,fighter,healer"),
    dict(id="Vidiian", race="sn_vidiian", name="Vidiian Sodality",
         names="Dereth|Motura's Hope|Sulan's Hand|Denara|Etheel|Harvester Kel|Phage Run|"
               "Ninth Graft|Rais|Vidiian 117|Vidiian 340|Long Harvest|Second Heart|Donor Fleet 9|"
               "Healer's Due|Grafter Tav|Surgeon Pel|Silent Ward",
         description="The <bold>text='Vidiian Sodality'</bold> is a dying people. For two thousand years the Phage "
                     "has eaten away at their bodies, and they survive by harvesting organs from other species. "
                     "Vidiian ships hold their prey with tractor beams, drain them with surgical boarding teams and "
                     "infect them with Phage bio-weapons. They fight best in the darkness between stars.",
         recruit=["Vidiian Warship", "Vidiian Harvester", "Vidiian Scout", "Vidiian Phage Frigate",
                  "Vidiian Medical Ship"],
         leader=["Sodality Command Ship"],
         pattern="fighter,fighter,mixed fighter,scout,archer,healer"),
    dict(id="Species8472", race="sn_species8472", name="Species 8472",
         names="Fluidic One|Singularity 3|Bioship 8472-A|Bioship 8472-C|The Weed|Undying|Tide of Flesh|Deep Current|"
               "Third Prong|Rift Born|Pale Hunter|Fluid Spawn|Nine as One|Silent Tide|Cold Bloom|Old Swell",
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
         recruit=["Borg Cube", "Assimilated Vessel", "Borg Probe", "Borg Pyramid", "Borg Regeneration Node",
                  "Borg Assault Cube"],
         leader=["Queens Vessel"],
         pattern="fighter,fighter,fighter,mixed fighter,scout,archer,fighter"),
]

RACES = {
    "sn_federation": ("Federation", "Federation"),
    "sn_vidiian": ("Vidiian", "Vidiians"),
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
U("Intrepid Cruiser", F, 1, 16, 36, 7, 40, "sn_cruiser", "lawful", ["Prometheus Cruiser"], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 7, 3, "phaser"),
   A("torpedo", "photons", "pierce", "ranged", 6, 2, "torpedo")],
  ("federation", dict(saucer=(7, 12, 7.5), neck=(-5, 0, 3), secondary=(-5, 8, 2.6),
                      nacelles=[(-18, -6, 7, 2.0), (-18, -6, -7, 2.0)], scale=0.95)),
  "A sister ship of Voyager: fast, agile and packed with bio-neural circuitry. The Intrepid class was built for "
  "long missions far from any starbase.")
U("Prometheus Cruiser", F, 2, 33, 52, 7, 100, "sn_cruiser", "lawful", ["Armored Intrepid"], "fighter",
  [A("phaser", "multi-vector", "blade", "melee", 8, 4, "phaser"),
   A("torpedo", "photons", "pierce", "ranged", 8, 3, "torpedo")],
  ("federation", dict(saucer=(8, 13, 7), secondary=(-7, 9, 3.2), hull="#bfc4cc",
                      nacelles=[(-19, -5, 8.5, 1.8), (-19, -5, -8.5, 1.8), (-15, -3, 4.5, 1.6),
                                (-15, -3, -4.5, 1.6)], scale=1.02)),
  "The USS Prometheus, the experimental tactical cruiser the EMH helped recapture from the Romulans. It can split "
  "into three sections for a multi-vector assault.")
U("Armored Intrepid", F, 3, 54, 78, 5, 150, "sn_cruiser", "lawful", [], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 11, 3, "phaser"),
   A("transphasic", "transphasic", "pierce", "ranged", 12, 3, "quantum")],
  ("federation", dict(saucer=(7, 13, 8), neck=(-6, 0, 3.4), secondary=(-6, 9, 3), hull="#8f949c",
                      nacelles=[(-20, -7, 8, 2.2), (-20, -7, -8, 2.2)], scale=1.1, cx=37, armor=True)),
  "An Intrepid-class ship fitted with the future technology Admiral Janeway brought back in time: retractable "
  "ablative armor and transphasic torpedoes that destroy a Borg cube in a single shot.",
  abilities=["leadership"], resist={"blade": 80, "pierce": 90, "impact": 90, "fire": 80, "cold": 90, "arcane": 90})
U("Nova Science Vessel", F, 1, 16, 28, 5, 34, "sn_cruiser", "lawful", ["Nova Refit"], "healer",
  [A("deflector", "deflector pulse", "impact", "melee", 4, 2, "pulse"),
   A("tractor", "tractor beam", "impact", "ranged", 5, 2, "tractor", ["slows"])],
  ("federation", dict(saucer=(5, 11, 10), secondary=(-5, 6, 4), nacelles=[(-13, -3, 6, 2.0), (-13, -3, -6, 2.0)],
                      scale=0.9)),
  "A small Nova-class science ship like the USS Equinox, built for planetary surveys. Its sickbay patches up "
  "adjacent ships each turn, and its tractor beam can hold an enemy in place.", abilities=["heals4"])
U("Nova Refit", F, 2, 30, 40, 5, 90, "sn_cruiser", "lawful", [], "healer",
  [A("deflector", "deflector pulse", "impact", "melee", 5, 2, "pulse"),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("federation", dict(saucer=(6, 12, 10), secondary=(-5, 7, 4.2), roll_bar=True,
                      nacelles=[(-15, -3, 7, 2.2), (-15, -3, -7, 2.2)], scale=0.95)),
  "A refitted Nova like the USS Rhode Island, commanded by Harry Kim in the future. Its expanded medical bays cure "
  "infections and repair heavy damage on adjacent allies.", abilities=["cures", "heals8"])
U("Shuttlecraft", F, 1, 13, 24, 9, 34, "sn_light", "lawful", ["Delta Flyer"], "scout",
  [A("phaser", "phaser", "blade", "melee", 4, 3, "phaser"),
   A("torpedo", "micro-torpedo", "pierce", "ranged", 4, 2, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), shuttle=(7, 3.2), scale=0.95)),
  "A Type-9 shuttlecraft: small, fast and expendable. Voyager loses them by the dozen, and builds more.")
U("Delta Flyer", F, 2, 26, 40, 9, 80, "sn_light", "lawful", [], "scout",
  [A("phaser", "phaser", "blade", "melee", 7, 3, "phaser"),
   A("torpedo", "photons", "pierce", "ranged", 6, 3, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), arrow=(11, 5), nacelles=[(-11, 3, 6.5, 1.8), (-11, 3, -6.5, 1.8)],
                      scale=0.95, hull="#b7bcc6")),
  "A shuttle hand-built by Voyager's crew, with Borg-derived armor and a parametallic hull. It slips past enemy "
  "picket lines.", abilities=["skirmisher"])
U("Emergency Medical Hologram", F, 2, 60, 90, 6, 150, "sn_light", "lawful", [], "healer",
  [A("nanoprobe", "nanoprobes", "arcane", "melee", 15, 3, "assimilate", ["assimilate"]),
   A("hypospray", "hypospray", "cold", "ranged", 12, 3, "dampener", ["slows"])],
  ("hologram", dict()),
  "Please state the nature of the medical emergency. Voyager's doctor, a hologram running on a mobile emitter. "
  "He cures and repairs adjacent ships, recompiles his own matrix when damaged, and his Borg nanoprobes turn any ship he destroys into an Assimilated Vessel for the "
  "Federation.\n\nUnique: a side can recruit only one Emergency Medical Hologram per game.",
  abilities=["cures", "heals8", "regenerates"], resist={"blade": 120, "pierce": 70, "impact": 70, "fire": 100, "cold": 100, "arcane": 120},
  id_="Emergency Medical Hologram")
U("Maquis Raider", F, 1, 16, 28, 6, 40, "sn_light", "lawful", ["Maquis Strike Raider"], "archer",
  [A("phaser", "phaser", "blade", "melee", 3, 2, "phaser"),
   A("torpedo", "photons", "pierce", "ranged", 7, 3, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), arrow=(10, 5), hull="#9a9282",
                      nacelles=[(-10, 2, 5.5, 1.6), (-10, 2, -5.5, 1.6)])),
  "A small, lightly built raider like Chakotay's Val Jean. The Maquis crew joined Voyager's, and their ships "
  "still hit hard with torpedoes from range, but they cannot take much punishment.")
U("Maquis Strike Raider", F, 2, 30, 40, 6, 90, "sn_light", "lawful", [], "archer",
  [A("phaser", "phaser", "blade", "melee", 5, 2, "phaser"),
   A("torpedo", "salvo", "pierce", "ranged", 9, 4, "torpedo", ["marksman"])],
  ("federation", dict(saucer=(0, 0.1, 0.1), arrow=(12, 6), hull="#9a9282",
                      nacelles=[(-12, 2, 6.5, 1.8), (-12, 2, -6.5, 1.8)], scale=1.05)),
  "A veteran Maquis raider whose crew learned to hit targets in the middle of plasma storms.")

U("Excelsior Cruiser", F, 1, 19, 48, 5, 44, "sn_heavy", "lawful", ["Excelsior Refit"], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 6, 2, "phaser"),
   A("torpedo", "photon spread", "pierce", "ranged", 9, 2, "torpedo")],
  ("federation", dict(saucer=(9, 12, 11), neck=(-8, 4, 3), secondary=(-8, 10, 3.4), hull="#c9ccd2",
                      nacelles=[(-23, -7, 7.5, 2.2), (-23, -7, -7.5, 2.2)], scale=1.0)),
  "An old Excelsior-class cruiser, like Captain Sulu's USS Excelsior: heavy, slow to turn and built to last. "
  "Its thick hull soaks up punishment and its torpedo launchers hit hard, but it struggles through rough terrain.")
U("Excelsior Refit", F, 2, 34, 66, 5, 100, "sn_heavy", "lawful", [], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 8, 2, "phaser"),
   A("torpedo", "photon spread", "pierce", "ranged", 12, 2, "torpedo")],
  ("federation", dict(saucer=(9, 13, 12), neck=(-9, 4, 3.4), secondary=(-9, 11, 3.8), hull="#b4b9c2",
                      nacelles=[(-25, -7, 8.5, 2.4), (-25, -7, -8.5, 2.4)], scale=1.06, cx=37)),
  "A refitted Excelsior with reinforced hull plating and upgraded torpedo launchers: a slow fortress of a ship.")

# ---- Vidiian Sodality (chaotic) ----
# Replaces the Klingons. Same chaotic slot and similar firepower, but with drain (organ harvesting),
# poison (Phage bio-weapons) and a healer.
V = "sn_vidiian"
U("Vidiian Warship", V, 1, 15, 43, 5, 40, "sn_cruiser", "chaotic", ["Vidiian Battle Cruiser"], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 8, 2, "disruptor"),
   A("torpedo", "torpedo", "pierce", "ranged", 5, 2, "torpedo")],
  ("vidiian", dict(length=14, width=9)),
  "The standard Vidiian warship: an angular, heavily armed hull that closes in fast and pounds its prey at close "
  "range.")
U("Vidiian Battle Cruiser", V, 2, 32, 60, 5, 100, "sn_cruiser", "chaotic", ["Sodality Flagship"], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 12, 2, "disruptor"),
   A("torpedo", "torpedo", "pierce", "ranged", 7, 2, "torpedo")],
  ("vidiian", dict(length=16, width=11, scale=1.05)),
  "A larger Vidiian warship with reinforced armor and heavier disruptor banks.")
U("Sodality Flagship", V, 3, 50, 78, 5, 150, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 15, 3, "disruptor"),
   A("torpedo", "torpedo", "pierce", "ranged", 9, 3, "torpedo")],
  ("vidiian", dict(length=19, width=13, scale=1.1, ridge=True)),
  "A capital ship of the Vidiian Sodality. Its commanders coordinate the harvest fleets around it.",
  abilities=["leadership"])
U("Vidiian Harvester", V, 1, 17, 37, 5, 40, "sn_light", "chaotic", ["Vidiian Harvest Ship"], "mixed fighter",
  [A("boarding", "harvesters", "blade", "melee", 6, 3, "boarding", ["drains"]),
   A("tractor", "tractor beam", "impact", "ranged", 4, 2, "tractor", ["slows"])],
  ("vidiian", dict(form="harvester", length=12, width=8, hull="#7a5e48")),
  "A harvesting ship. Its tractor beam holds a victim in place while surgical teams beam aboard to take the organs "
  "the Phage has destroyed in their own bodies.")
U("Vidiian Harvest Ship", V, 2, 31, 52, 5, 90, "sn_light", "chaotic", [], "mixed fighter",
  [A("boarding", "harvesters", "blade", "melee", 8, 3, "boarding", ["drains"]),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("vidiian", dict(form="harvester", length=14, width=10, hull="#7a5e48", scale=1.05)),
  "A veteran harvest ship whose crews have taken organs from a hundred species.")
U("Vidiian Scout", V, 1, 14, 32, 8, 34, "sn_light", "chaotic", ["Vidiian Interceptor"], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 5, 3, "disruptor"),
   A("torpedo", "torpedo", "pierce", "ranged", 4, 2, "torpedo")],
  ("vidiian", dict(form="scout", length=12, width=7, scale=0.95, hull="#8a9480")),
  "A fast patrol ship that roams the Delta Quadrant looking for healthy crews to harvest.")
U("Vidiian Interceptor", V, 2, 26, 45, 8, 80, "sn_light", "chaotic", [], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 7, 3, "disruptor"),
   A("torpedo", "torpedo", "pierce", "ranged", 6, 2, "torpedo")],
  ("vidiian", dict(form="scout", length=13, width=8.5, hull="#8a9480")),
  "An up-gunned patrol ship that runs down fleeing prey.")
U("Vidiian Phage Frigate", V, 1, 16, 35, 5, 40, "sn_cruiser", "chaotic", ["Vidiian Plague Cruiser"], "archer",
  [A("disruptor", "disruptor", "fire", "melee", 4, 2, "disruptor"),
   A("phage", "bio-torpedo", "pierce", "ranged", 5, 2, "phage", ["poison"])],
  ("vidiian", dict(form="bioweapon", length=13, width=11, hull="#5a5f3c", scale=1.15)),
  "A frigate that fires torpedoes laced with the Phage. Infected crews keep weakening until they are cured or "
  "reach a planet.")
U("Vidiian Plague Cruiser", V, 2, 30, 50, 5, 90, "sn_cruiser", "chaotic", [], "archer",
  [A("disruptor", "disruptor", "fire", "melee", 6, 2, "disruptor"),
   A("phage", "bio-torpedo", "pierce", "ranged", 7, 3, "phage", ["poison"])],
  ("vidiian", dict(form="bioweapon", length=15, width=12, hull="#5a5f3c", scale=1.2)),
  "A heavy bio-weapon carrier. Few crews survive a full Phage barrage.")
U("Vidiian Medical Ship", V, 1, 16, 30, 5, 34, "sn_cruiser", "chaotic", ["Vidiian Surgical Ship"], "healer",
  [A("boarding", "surgical team", "blade", "melee", 4, 2, "boarding", ["drains"]),
   A("disruptor", "disruptor", "fire", "ranged", 4, 2, "disruptor")],
  ("vidiian", dict(form="medical", length=12, width=10, hull="#a9a796")),
  "The Vidiians are the finest surgeons in the quadrant. Their medical ships patch up adjacent ships every turn.",
  abilities=["heals4"])
U("Vidiian Surgical Ship", V, 2, 30, 41, 5, 90, "sn_cruiser", "chaotic", [], "healer",
  [A("boarding", "surgical team", "blade", "melee", 5, 2, "boarding", ["drains"]),
   A("disruptor", "disruptor", "fire", "ranged", 6, 2, "disruptor")],
  ("vidiian", dict(form="medical", length=14, width=12, hull="#a9a796", scale=1.05)),
  "A floating surgical bay. It cures infections and repairs heavy damage on adjacent allies.",
  abilities=["cures", "heals8"])

# ---- Species 8472 (liminal) ----
# Replaces the Dominion. Liminal ships peak at Stellar Dawn and Ion Dusk and never take a time-of-day
# penalty (about +8% on average), so base damage is a little lower than the other factions'.
# Bio-energy (arcane) shreds the Borg; nanoprobe-laced torpedoes (pierce) are their weakness.
S = "sn_species8472"
U("Bioship", S, 1, 16, 40, 5, 40, "sn_bioship", "liminal", ["Battle Bioship"], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 6, 3, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 5, 2, "bioenergy")],
  ("bioship", dict(length=13, width=10)),
  "A living ship grown in fluidic space. Its three hooked prongs tear into enemy hulls, and its organic armor shrugs "
  "off energy weapons.")
U("Battle Bioship", S, 2, 32, 56, 5, 100, "sn_bioship", "liminal", ["Bioship Array"], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 9, 3, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 7, 3, "bioenergy")],
  ("bioship", dict(length=15, width=12, scale=1.05)),
  "A mature bioship. A single one can cripple a Borg cube.")
U("Bioship Array", S, 3, 52, 74, 5, 150, "sn_bioship", "liminal", [], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 12, 3, "claws"),
   A("bioenergy", "focus beam", "arcane", "ranged", 11, 3, "bioenergy")],
  ("bioship", dict(length=17, width=12, scale=1.1, core=2.4, prongs=5)),
  "The lead ship of a bioship formation. Linked together, nine of them can destroy a planet.",
  abilities=["leadership"])
U("Singularity Scout", S, 1, 15, 30, 8, 34, "sn_bioship", "liminal", ["Singularity Hunter"], "scout",
  [A("claws", "bio-claws", "impact", "melee", 5, 2, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 4, 2, "bioenergy")],
  ("bioship", dict(form="scout", length=11, width=8, scale=1.05, hull="#9fb08a", glow=(170, 255, 150, 240))),
  "A small bioship that slips out of fluidic space through a quantum singularity to scout ahead of the swarm.")
U("Singularity Hunter", S, 2, 26, 40, 9, 80, "sn_bioship", "liminal", [], "scout",
  [A("claws", "bio-claws", "impact", "melee", 7, 2, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 5, 3, "bioenergy")],
  ("bioship", dict(form="scout", length=12, width=9, scale=1.15, hull="#9fb08a", glow=(170, 255, 150, 240))),
  "A hunter that moves through enemy lines as if they were not there.", abilities=["skirmisher"])
U("Lancer Bioship", S, 1, 16, 32, 5, 40, "sn_bioship", "liminal", ["Siege Bioship"], "archer",
  [A("claws", "bio-claws", "impact", "melee", 4, 2, "claws"),
   A("bioenergy", "bio-lance", "arcane", "ranged", 6, 3, "bioenergy")],
  ("bioship", dict(form="lancer", length=12, width=8, hull="#b08868", glow=(255, 140, 70, 245))),
  "A bioship with an elongated central prong that focuses its bio-energy into a long-range lance.")
U("Siege Bioship", S, 2, 30, 46, 5, 90, "sn_bioship", "liminal", [], "archer",
  [A("claws", "bio-claws", "impact", "melee", 6, 2, "claws"),
   A("bioenergy", "bio-lance", "arcane", "ranged", 7, 4, "bioenergy", ["marksman"])],
  ("bioship", dict(form="lancer", length=13, width=9.5, center=1.12, hull="#b08868", glow=(255, 140, 70, 245), scale=1.05)),
  "A siege bioship whose lance rarely misses.")
U("Telepath Bioship", S, 1, 16, 32, 5, 40, "sn_bioship", "liminal", ["Telepath Overseer"], "mixed fighter",
  [A("claws", "bio-claws", "impact", "melee", 5, 2, "claws"),
   A("telepathy", "telepathy", "cold", "ranged", 5, 2, "telepathy", ["slows"])],
  ("bioship", dict(form="telepath", length=12, width=11, hull="#a890a8", core=2.0, glow=(220, 140, 255, 240))),
  "Species 8472 are powerful telepaths. This bioship floods enemy crews with alien thoughts, leaving them slow and "
  "confused.")
U("Telepath Overseer", S, 2, 32, 44, 5, 90, "sn_bioship", "liminal", [], "mixed fighter",
  [A("claws", "bio-claws", "impact", "melee", 7, 2, "claws"),
   A("telepathy", "telepathy", "cold", "ranged", 8, 2, "telepathy", ["slows"])],
  ("bioship", dict(form="telepath", length=14, width=13, hull="#a890a8", core=2.4, glow=(220, 140, 255, 240), scale=1.05)),
  "A telepathic overseer that can paralyse a whole bridge crew.")
U("Spawning Pod", S, 1, 16, 28, 5, 34, "sn_bioship", "liminal", ["Fluidic Nursery"], "healer",
  [A("claws", "bio-claws", "impact", "melee", 4, 2, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 4, 2, "bioenergy")],
  ("bioship", dict(form="pod", length=11, width=10, hull="#d8c89a", glow=(255, 240, 160, 240), scale=1.15)),
  "A soft-bodied pod that secretes healing fluid onto adjacent bioships.", abilities=["heals4"])
U("Fluidic Nursery", S, 2, 30, 38, 5, 90, "sn_bioship", "liminal", [], "healer",
  [A("claws", "bio-claws", "impact", "melee", 5, 2, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 6, 2, "bioenergy")],
  ("bioship", dict(form="pod", length=12, width=11, hull="#d8c89a", glow=(255, 240, 160, 240), big=True, scale=1.25)),
  "A nursery ship that regrows damaged tissue on adjacent allies and cures infections.",
  abilities=["cures", "heals8"])

# ---- Borg (neutral) ----
B = "sn_borg"
U("Assimilated Vessel", B, 0, 8, 24, 4, 24, "sn_borg", "neutral", ["Borg Drone Ship"], "mixed fighter",
  [A("assimilate", "assimilation", "arcane", "melee", 5, 2, "assimilate", ["assimilate"])],
  ("borg", dict(kind="assimilated", seed=3)),
  "A captured ship that has been grafted with Borg technology. Slow and weak, but any ship it destroys outside a "
  "planet's orbit is assimilated into a new vessel for the Collective.")
U("Borg Drone Ship", B, 1, 15, 38, 4, 50, "sn_borg", "neutral", [], "mixed fighter",
  [A("assimilate", "assimilation", "arcane", "melee", 7, 3, "assimilate", ["assimilate"])],
  ("borg", dict(kind="probe", scale=0.75, seed=4)),
  "A vessel fully rebuilt by the Collective, carrying many drones.")
U("Borg Probe", B, 1, 15, 34, 7, 36, "sn_borg", "neutral", ["Borg Sphere"], "scout",
  [A("cutting", "cutting beam", "arcane", "melee", 5, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 4, 2, "tractor", ["slows"])],
  ("borg", dict(kind="probe", scale=0.85, seed=5)),
  "A fast Borg scout. Its tractor beam holds targets until heavier ships arrive.",
  costs={"forest": 1, "hills": 1})
U("Borg Sphere", B, 2, 28, 52, 7, 80, "sn_borg", "neutral", [], "scout",
  [A("cutting", "cutting beam", "arcane", "melee", 7, 3, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("borg", dict(kind="sphere", scale=0.85, seed=6)),
  "A fast-moving Borg sphere that is often deployed ahead of a cube.", costs={"forest": 1, "hills": 1})
U("Borg Cube", B, 1, 16, 48, 4, 42, "sn_borg", "neutral", ["Borg Tactical Cube"], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 8, 2, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 5, 2, "borg_t")],
  ("borg", dict(kind="cube", scale=0.62, seed=7)),
  "Resistance is futile. The Collective builds cubes faster than anyone can destroy them: the most common Borg ship "
  "and the backbone of every Borg fleet.")
U("Borg Tactical Cube", B, 2, 32, 70, 4, 100, "sn_borg", "neutral", ["Borg Unimatrix Cube"], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 11, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 8, 2, "borg_t")],
  ("borg", dict(kind="cube", scale=0.82, seed=8, armor=True)),
  "A cube wrapped in extra armor plating, built to hold the line against Species 8472 and Starfleet alike.")
U("Borg Unimatrix Cube", B, 3, 60, 102, 4, 150, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 14, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 10, 2, "borg_t"),
   A("tractor", "tractor beam", "impact", "ranged", 10, 2, "tractor", ["slows"])],
  ("borg", dict(kind="cube", scale=1.0, seed=9, armor=True)),
  "A command cube housing a whole unimatrix of drones. It repairs itself, even in the middle of battle.",
  abilities=["regenerates"])
U("Borg Pyramid", B, 1, 16, 40, 4, 40, "sn_borg", "neutral", ["Borg Diamond"], "archer",
  [A("cutting", "cutting beam", "arcane", "melee", 5, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("borg", dict(kind="pyramid", scale=0.85, seed=10)),
  "A Borg support vessel that uses its tractor beam to slow and hold enemy ships.")
U("Borg Diamond", B, 2, 32, 56, 4, 90, "sn_borg", "neutral", [], "archer",
  [A("cutting", "cutting beam", "arcane", "melee", 7, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 8, 2, "tractor", ["slows"])],
  ("borg", dict(kind="diamond", scale=0.8, seed=11)),
  "A command vessel that links nearby Borg ships more tightly into the Collective.", abilities=["leadership"])
U("Borg Regeneration Node", B, 1, 16, 34, 4, 34, "sn_borg", "neutral", ["Borg Interlink Hub"], "healer",
  [A("cutting", "cutting beam", "arcane", "melee", 4, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 4, 2, "tractor", ["slows"])],
  ("borg", dict(kind="node", scale=0.8, seed=12)),
  "Two linked Borg modules that coordinate repairs on adjacent vessels.", abilities=["heals4"])
U("Borg Interlink Hub", B, 2, 30, 48, 4, 90, "sn_borg", "neutral", [], "healer",
  [A("cutting", "cutting beam", "arcane", "melee", 6, 2, "cutting"),
   A("tractor", "tractor beam", "impact", "ranged", 6, 2, "tractor", ["slows"])],
  ("borg", dict(kind="node", scale=0.95, seed=13)),
  "A Borg interlink hub that cures and repairs adjacent Borg vessels.", abilities=["cures", "heals8"])

U("Borg Assault Cube", B, 2, 40, 84, 3, 120, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "fusion beam", "arcane", "melee", 16, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 12, 2, "borg_t")],
  ("borg", dict(kind="cube", scale=0.95, seed=14, siege=True)),
  "A siege cube: armor plating several layers deep around a core of fusion beam emitters. It crawls across the "
  "sector at half the speed of a normal cube, and whatever it reaches does not survive. The Collective's tank.",
  resist={"blade": 50, "pierce": 90, "impact": 100, "fire": 60, "cold": 60, "arcane": 100})

# ---- Hero leaders: every faction is always led by its named character ----
# HEROES[faction id] = (ship type, character name given to the leader at game start)
HEROES = {
    "Federation": ("USS Voyager", "Kathryn Janeway"),
    "Vidiian": ("Sodality Command Ship", "Surgeon Sulan"),
    "Species8472": ("Bioship Alpha", "Valerie Archer"),
    "Borg": ("Queens Vessel", "The Borg Queen"),
}

U("USS Voyager", F, 2, 36, 56, 6, 120, "sn_cruiser", "lawful", [], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 9, 3, "phaser"),
   A("torpedo", "photons", "pierce", "ranged", 10, 2, "torpedo")],
  ("federation", dict(saucer=(7, 13, 8), neck=(-6, 0, 3.4), secondary=(-6, 9, 3), hull="#c8cdd5",
                      nacelles=[(-20, -7, 8, 2.2), (-20, -7, -8, 2.2)], scale=1.08, cx=37)),
  "An Intrepid-class starship, small and fast, with bio-neural gel packs and variable-geometry nacelles. Captain "
  "Kathryn Janeway has brought her crew through seventy thousand light years of hostile space, and every ship "
  "near her fights harder for it.", abilities=["leadership"])
U("Sodality Command Ship", V, 2, 36, 64, 5, 120, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 12, 3, "disruptor"),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("vidiian", dict(length=18, width=12, scale=1.06, ridge=True, hull="#5e6a4e")),
  "The command ship of Sulan, a Vidiian surgeon who has spent his life fighting the Phage. He is brilliant, "
  "polite and utterly without mercy, and his captains follow him for the organs his raids bring home.",
  abilities=["leadership"])
U("Bioship Alpha", S, 2, 36, 58, 5, 120, "sn_bioship", "liminal", [], "fighter",
  [A("claws", "bio-claws", "impact", "melee", 9, 3, "claws"),
   A("bioenergy", "bio-beam", "arcane", "ranged", 9, 2, "bioenergy")],
  ("bioship", dict(length=16, width=13, scale=1.08, core=2.6, hull="#d0bb8c", crest=True)),
  "The bioship of Valerie Archer, a Species 8472 infiltrator who once wore a human face to study Starfleet. Its "
  "living hull regrows damage, and the bioships around it move as one.", abilities=["leadership", "regenerates"])
U("Queens Vessel", B, 2, 36, 72, 4, 120, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 10, 3, "cutting"),
   A("assimilate", "assimilation", "arcane", "melee", 7, 2, "assimilate", ["assimilate"]),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("borg", dict(kind="diamond", scale=1.12, seed=21)),
  "The vessel of the Borg Queen, the voice of the Collective. She brings order to chaos, and her ship repairs "
  "itself while she directs the drones around her.", abilities=["leadership", "regenerates"])

for _f in FACTIONS:
    _f["leader"] = [HEROES[_f["id"]][0]]
