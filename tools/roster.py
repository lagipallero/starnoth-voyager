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
    # melee-only effects (no projectile)
    "boarding":  (None, (255, 120, 80), "boarding", "axe.ogg", "miss-1.ogg"),
    "ram":       (None, (255, 200, 120), "ram", "mace.ogg", "mace-miss.ogg"),
    "assimilate": (None, (70, 255, 110), "assimilate", "magic-dark.ogg", "magic-dark-miss.ogg"),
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
         names="USS Enterprise|USS Defiant|USS Voyager|USS Reliant|USS Excalibur|USS Lexington|USS Hood|USS Yorktown|"
               "USS Intrepid|USS Endeavour|USS Valiant|USS Saratoga|USS Melbourne|USS Farragut|USS Constellation|"
               "USS Potemkin|USS Republic|USS Bozeman|USS Titan|USS Cerritos|USS Kearsarge|USS Archer|USS Discovery|"
               "USS Ahwahnee|USS Merrimack|USS Prometheus|USS Shenzhou|USS Aventine|USS Equinox|USS Thunderchild",
         description="The <bold>text='United Federation of Planets'</bold> fields a versatile, well-rounded fleet. "
                     "Starfleet ships rely on accurate phaser arrays and torpedo spreads, backed by science vessels "
                     "that keep damaged crews in the fight. Strongest in the light of a nearby star.",
         recruit=["Miranda Cruiser", "Oberth Science Vessel", "Danube Runabout", "Steamrunner Frigate",
                  "Saladin Destroyer"],
         leader=["Excelsior Cruiser", "Olympic Hospital Ship", "Saber Interceptor", "Akira Strike Cruiser",
                 "Defiant Escort"],
         pattern="fighter,fighter,archer,mixed fighter,scout,healer"),
    dict(id="Klingon", race="sn_klingon", name="Klingon Empire",
         names="IKS Rotarran|IKS Bortas|IKS Negh'Tev|IKS Ch'Tang|IKS Hegh'ta|IKS Amar|IKS Buruk|IKS Gr'oth|"
               "IKS Koraga|IKS Malpara|IKS Pagh|IKS Qu'Vat|IKS T'Ong|IKS Vorn|IKS Kla'Diyus|IKS Drovana|IKS M'Char|"
               "IKS Toh'Kaht|IKS Ya'Vang|IKS Somraw|IKS Kronos One|IKS Fek'lhr|IKS Qaw'Duj|IKS QIb",
         description="The <bold>text='Klingon Empire'</bold> brings brutal close-range firepower. Disruptor cannons, "
                     "berserk boarding parties and cloaked Birds-of-Prey that strike from nebulae. They fight best "
                     "in the darkness between stars and have no dedicated repair ships.",
         recruit=["D7 Battlecruiser", "BRel Bird of Prey", "Raptor Scout", "Klingon Boarding Shuttle",
                  "Klingon Escort"],
         leader=["Ktinga Battlecruiser", "Kvort Bird of Prey", "Heavy Raptor", "Klingon Assault Transport",
                 "Klingon Torpedo Cruiser"],
         pattern="fighter,fighter,mixed fighter,scout,archer"),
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
    dict(id="Dominion", race="sn_dominion", name="Dominion Alliance",
         names="Jem'Hadar 1|Jem'Hadar 7|Ninth Order|Third Battalion|Vorta Dispatch|Kel Vorta|Gamma Seven|"
               "Ketracel Run|Founder's Hand|Order of Obedience|Cardassian Ninth|Galor Prime|Breen Shroud|"
               "Breen Cold Front|Weyoun's Word|Keevan's Watch|Omet'iklan|Ikat'ika",
         description="The <bold>text='Dominion Alliance'</bold> combines Jem'Hadar shock troops with Cardassian "
                     "cruisers and Breen ships that drain enemy power with energy dampeners. Ketracel tenders keep "
                     "the fleet supplied. A flexible faction mixing lawful, neutral and chaotic ships.",
         recruit=["Jem'Hadar Attack Ship", "Breen Frigate", "Galor Cruiser", "Hideki Fighter", "Ketracel Tender"],
         leader=["Jem'Hadar Battle Cruiser", "Breen Warship", "Keldon Cruiser", "Hideki Wing Leader",
                 "Vorta Command Ship"],
         pattern="fighter,fighter,archer,mixed fighter,scout,healer"),
    dict(id="Borg", race="sn_borg", name="The Borg Collective",
         names="Cube 001|Cube 112|Cube 247|Cube 630|Sphere 9|Sphere 16|Unimatrix 01|Unimatrix 325|Probe 42|"
               "Tactical 13|Node 7|Vinculum 3|Cube 1138|Sphere 74|Diamond 2|Unimatrix Zero",
         description="<bold>text='The Borg Collective'</bold> is slow and relentless. Adaptive shielding shrugs off "
                     "phasers and disruptors, tractor beams pin enemies in place, and fallen foes are assimilated "
                     "into new Borg vessels. Borg are vulnerable to torpedoes, ramming and subspace weapons.",
         recruit=["Assimilated Vessel", "Borg Probe", "Borg Tactical Probe", "Borg Pyramid",
                  "Borg Regeneration Node"],
         leader=["Borg Sphere", "Borg Tactical Sphere", "Borg Diamond", "Borg Interlink Hub"],
         pattern="fighter,fighter,mixed fighter,scout,archer"),
]

RACES = {
    "sn_federation": ("Federation", "Federation"),
    "sn_klingon": ("Klingon", "Klingons"),
    "sn_romulan": ("Romulan", "Romulans"),
    "sn_dominion": ("Dominion", "Dominion"),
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
U("Danube Runabout", F, 1, 15, 30, 8, 36, "sn_light", "lawful", ["Saber Interceptor"], "scout",
  [A("phaser", "phaser", "blade", "melee", 5, 2, "phaser"),
   A("torpedo", "micro-torpedo", "pierce", "ranged", 4, 3, "torpedo")],
  ("federation", dict(saucer=(0, 0.1, 0.1), shuttle=(8, 3.5), scale=1.0)),
  "Fast, cheap and versatile, runabouts scout ahead of the fleet and claim planets quickly.")
U("Saber Interceptor", F, 2, 26, 40, 9, 80, "sn_light", "lawful", [], "scout",
  [A("phaser", "phaser", "blade", "melee", 7, 3, "phaser"),
   A("torpedo", "micro-torpedo", "pierce", "ranged", 6, 3, "torpedo")],
  ("federation", dict(saucer=(4, 9, 9), nacelles=[(-9, 2, 9, 2.0), (-9, 2, -9, 2.0)], scale=0.95)),
  "A nimble escort that can slip past enemy picket lines.", abilities=["skirmisher"])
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

# ---- Klingon (chaotic) ----
K = "sn_klingon"
U("D7 Battlecruiser", K, 1, 15, 42, 5, 40, "sn_cruiser", "chaotic", ["Ktinga Battlecruiser"], "fighter",
  [A("disruptor", "disruptor cannons", "fire", "melee", 8, 2, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 5, 2, "torpedo")],
  ("klingon", dict(head=(13, 4.5, 4), neck=(0, 10, 2.2), body=(-6, 7, 5), span=11, sweep=-4)),
  "The backbone of the Klingon Defense Force. Built to close the distance and pound enemies with disruptors.",
  id_="D7 Battlecruiser")
U("Ktinga Battlecruiser", K, 2, 32, 58, 5, 100, "sn_cruiser", "chaotic", ["Vorcha Attack Cruiser"], "fighter",
  [A("disruptor", "disruptor cannons", "fire", "melee", 12, 2, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 7, 2, "torpedo")],
  ("klingon", dict(head=(15, 5, 4.5), neck=(0, 12, 2.4), body=(-6, 8, 6), span=13, sweep=-5, scale=1.05)),
  "An upgraded D7 with heavier armor and refitted disruptor banks.")
U("Vorcha Attack Cruiser", K, 3, 50, 76, 5, 150, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor cannons", "fire", "melee", 15, 3, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 9, 3, "torpedo")],
  ("klingon", dict(head=(15, 5, 4.2), neck=(2, 12, 2.6), body=(-6, 10, 6.5), span=15, sweep=-2, scale=1.1)),
  "A frontline attack cruiser whose captains lead from the front.", abilities=["leadership"])
U("BRel Bird of Prey", K, 1, 16, 32, 6, 38, "sn_cloaker", "chaotic", ["Kvort Bird of Prey"], "mixed fighter",
  [A("disruptor", "wing disruptors", "fire", "melee", 6, 3, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 5, 2, "torpedo")],
  ("klingon", dict(head=(11, 4, 3.5), neck=(2, 8, 1.8), body=(-3, 5, 4), span=16, sweep=4, droop=2)),
  "A light raider that can cloak inside nebulae and ion storms to ambush unwary ships.",
  abilities=["cloak"])
U("Kvort Bird of Prey", K, 2, 30, 46, 6, 90, "sn_cloaker", "chaotic", [], "mixed fighter",
  [A("disruptor", "wing disruptors", "fire", "melee", 9, 3, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 7, 2, "torpedo")],
  ("klingon", dict(head=(12, 4.5, 4), neck=(2, 9, 2), body=(-3, 6, 4.5), span=19, sweep=4, droop=3,
                   scale=1.05)),
  "A larger Bird-of-Prey with a stronger cloak and heavier wing disruptors.", abilities=["cloak"])
U("Raptor Scout", K, 1, 14, 30, 8, 34, "sn_light", "chaotic", ["Heavy Raptor"], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 5, 3, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 4, 2, "torpedo")],
  ("klingon", dict(head=(9, 5, 3.5), neck=None, body=(-2, 8, 4), span=8, sweep=-6, scale=0.95,
                   hull="#7a6b52")),
  "A fast scout used to hunt down enemy patrols and claim distant planets.")
U("Heavy Raptor", K, 2, 26, 42, 8, 80, "sn_light", "chaotic", [], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 7, 3, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 6, 2, "torpedo")],
  ("klingon", dict(head=(10, 5.5, 4), neck=None, body=(-2, 9, 5), span=10, sweep=-6, scale=1.0,
                   hull="#7a6b52")),
  "An up-gunned Raptor with an enlarged warp core.")
U("Klingon Boarding Shuttle", K, 1, 19, 34, 5, 40, "sn_light", "chaotic", ["Klingon Assault Transport"],
  "fighter",
  [A("boarding", "bat'leth boarding party", "blade", "melee", 4, 4, "boarding", ["berserk"])],
  ("klingon", dict(head=(7, 5, 4.5), neck=None, body=(-3, 7, 5), span=6, sweep=-5, scale=0.9,
                   hull="#5e5a50")),
  "Klingon warriors who beam aboard enemy ships and fight to the death. Once they engage, they do not stop.")
U("Klingon Assault Transport", K, 2, 32, 48, 5, 90, "sn_light", "chaotic", [], "fighter",
  [A("boarding", "bat'leth boarding party", "blade", "melee", 6, 4, "boarding", ["berserk"])],
  ("klingon", dict(head=(9, 6, 5), neck=None, body=(-4, 9, 6), span=8, sweep=-5, scale=1.0, hull="#5e5a50")),
  "A transport packed with seasoned warriors who die with honor and take their enemies with them.")
U("Klingon Escort", K, 1, 15, 34, 5, 40, "sn_cruiser", "chaotic", ["Klingon Torpedo Cruiser"], "archer",
  [A("disruptor", "disruptor", "fire", "melee", 5, 2, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 6, 3, "torpedo")],
  ("klingon", dict(head=(12, 5, 4.5), neck=(2, 9, 2.6), body=(-4, 6, 4.5), span=10, sweep=-2, hull="#4f5e4a")),
  "A torpedo escort that supports the battle line from range.")
U("Klingon Torpedo Cruiser", K, 2, 30, 48, 5, 90, "sn_cruiser", "chaotic", [], "archer",
  [A("disruptor", "disruptor", "fire", "melee", 7, 2, "disruptor"),
   A("torpedo", "torpedo barrage", "pierce", "ranged", 9, 3, "torpedo")],
  ("klingon", dict(head=(14, 5.5, 5), neck=(2, 11, 2.8), body=(-5, 7, 5), span=12, sweep=-2, hull="#4f5e4a",
                   scale=1.05)),
  "A heavy cruiser built around forward torpedo launchers.")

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

# ---- Dominion (mixed alignments) ----
D = "sn_dominion"
U("Jem'Hadar Attack Ship", D, 1, 15, 38, 6, 40, "sn_cruiser", "neutral", ["Jem'Hadar Battle Cruiser"], "fighter",
  [A("polaron", "polaron beam", "cold", "melee", 7, 3, "polaron"),
   A("torpedo", "polaron torpedo", "cold", "ranged", 6, 2, "polaron_t")],
  ("jemhadar", dict(length=12, width=6.5)),
  "Small, fast and fearless. Jem'Hadar attack ships press the attack without regard for losses.",
  id_="Jemhadar Attack Ship")
U("Jem'Hadar Battle Cruiser", D, 2, 32, 56, 5, 100, "sn_cruiser", "neutral", ["Jem'Hadar Battleship"], "fighter",
  [A("polaron", "polaron beam", "cold", "melee", 10, 3, "polaron"),
   A("torpedo", "polaron torpedo", "cold", "ranged", 8, 2, "polaron_t"),
   A("ram", "ramming run", "impact", "melee", 20, 1, "ram")],
  ("jemhadar", dict(length=15, width=9, scale=1.05)),
  "A larger Jem'Hadar cruiser. Its crews will ram the enemy if ordered to.", id_="Jemhadar Battle Cruiser")
U("Jem'Hadar Battleship", D, 3, 54, 80, 5, 150, "sn_heavy", "neutral", [], "fighter",
  [A("polaron", "polaron beam", "cold", "melee", 13, 3, "polaron"),
   A("torpedo", "polaron torpedo", "cold", "ranged", 11, 3, "polaron_t")],
  ("jemhadar", dict(length=19, width=12, scale=1.08)),
  "A massive battleship that anchors Dominion assaults.", abilities=["leadership"], id_="Jemhadar Battleship")
U("Breen Frigate", D, 1, 16, 34, 5, 40, "sn_cruiser", "chaotic", ["Breen Warship"], "mixed fighter",
  [A("disruptor", "disruptor", "fire", "melee", 5, 2, "disruptor"),
   A("dampener", "energy dampener", "cold", "ranged", 6, 2, "dampener", ["slows"])],
  ("breen", dict(length=12, width=10)),
  "Breen ships carry energy dampeners that drain a target's power, leaving it crippled and slow.")
U("Breen Warship", D, 2, 32, 48, 5, 90, "sn_cruiser", "chaotic", [], "mixed fighter",
  [A("disruptor", "disruptor", "fire", "melee", 8, 2, "disruptor"),
   A("dampener", "energy dampener", "cold", "ranged", 9, 2, "dampener", ["slows"])],
  ("breen", dict(length=15, width=12, scale=1.05)),
  "A heavy Breen warship whose dampener can shut down an entire flagship.")
U("Galor Cruiser", D, 1, 16, 40, 5, 40, "sn_cruiser", "lawful", ["Keldon Cruiser"], "archer",
  [A("phaser", "phaser", "blade", "melee", 4, 2, "phaser"),
   A("spiral", "spiral-wave disruptor", "fire", "ranged", 6, 3, "spiral")],
  ("cardassian", dict(length=14, head=5, wing=8)),
  "A Cardassian cruiser whose spiral-wave disruptor makes it a dependable line ship.")
U("Keldon Cruiser", D, 2, 30, 52, 5, 90, "sn_cruiser", "lawful", [], "archer",
  [A("phaser", "phaser", "blade", "melee", 6, 2, "phaser"),
   A("spiral", "spiral-wave disruptor", "fire", "ranged", 9, 3, "spiral")],
  ("cardassian", dict(length=16, head=6, wing=10, scale=1.05)),
  "An up-armored Galor variant with a reinforced disruptor emitter.")
U("Hideki Fighter", D, 1, 13, 26, 8, 32, "sn_light", "lawful", ["Hideki Wing Leader"], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 5, 2, "spiral"),
   A("spiral", "disruptor", "fire", "ranged", 4, 2, "spiral")],
  ("cardassian", dict(length=9, head=3.5, wing=7, hull="#a58c62", scale=0.9)),
  "A small Cardassian patrol fighter.")
U("Hideki Wing Leader", D, 2, 26, 36, 8, 80, "sn_light", "lawful", [], "scout",
  [A("disruptor", "disruptor", "fire", "melee", 6, 3, "spiral"),
   A("spiral", "disruptor", "fire", "ranged", 5, 3, "spiral")],
  ("cardassian", dict(length=10, head=4, wing=8, hull="#a58c62")),
  "A veteran Hideki pilot who coordinates the fighters around them.", abilities=["leadership"])
U("Ketracel Tender", D, 1, 16, 28, 5, 34, "sn_cruiser", "neutral", ["Vorta Command Ship"], "healer",
  [A("ram", "deflector ram", "impact", "melee", 4, 2, "ram"),
   A("polaron", "polaron beam", "cold", "ranged", 4, 2, "polaron")],
  ("ketracel", dict(length=12)),
  "A supply ship that carries ketracel-white to the Jem'Hadar and makes field repairs to adjacent ships.",
  abilities=["heals4"])
U("Vorta Command Ship", D, 2, 30, 38, 5, 90, "sn_cruiser", "neutral", [], "healer",
  [A("ram", "deflector ram", "impact", "melee", 5, 2, "ram"),
   A("polaron", "polaron beam", "cold", "ranged", 7, 2, "polaron")],
  ("ketracel", dict(length=14, command=True, scale=1.05)),
  "A Vorta supervisor's ship. Its well-stocked bays cure and repair adjacent allies.",
  abilities=["cures", "heals8"])

# ---- Borg (neutral) ----
B = "sn_borg"
U("Assimilated Vessel", B, 0, 8, 20, 4, 24, "sn_borg", "neutral", ["Borg Drone Ship"], "fighter",
  [A("assimilate", "assimilation", "arcane", "melee", 5, 2, "assimilate", ["assimilate"])],
  ("borg", dict(kind="assimilated", seed=3)),
  "A captured ship that has been grafted with Borg technology. Slow and weak, but any ship it destroys outside a "
  "planet's orbit is assimilated into a new vessel for the Collective.")
U("Borg Drone Ship", B, 1, 15, 32, 4, 50, "sn_borg", "neutral", [], "fighter",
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
U("Borg Tactical Probe", B, 1, 17, 42, 4, 42, "sn_borg", "neutral", ["Borg Tactical Sphere"], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 8, 2, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 6, 2, "borg_t")],
  ("borg", dict(kind="probe", scale=1.0, seed=7)),
  "A heavily armed Borg probe that cuts through enemy hulls.")
U("Borg Tactical Sphere", B, 2, 32, 60, 4, 100, "sn_borg", "neutral", ["Borg Cube"], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 11, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 8, 2, "borg_t")],
  ("borg", dict(kind="sphere", scale=1.0, seed=8)),
  "A tactical sphere with reinforced armor and adaptive shielding.")
U("Borg Cube", B, 3, 60, 92, 4, 150, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 14, 3, "cutting"),
   A("torpedo", "Borg torpedo", "pierce", "ranged", 10, 2, "borg_t"),
   A("tractor", "tractor beam", "impact", "ranged", 10, 2, "tractor", ["slows"])],
  ("borg", dict(kind="cube", scale=1.0, seed=9)),
  "Resistance is futile. A Borg cube repairs itself, even in the middle of battle.",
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
    "Federation": ("USS Enterprise", "Admiral Picard"),
    "Klingon": ("IKS Neghvar", "Chancellor Martok"),
    "Romulan": ("IRW Khazara", "Commander Sela"),
    "Dominion": ("Founder Flagship", "The Female Changeling"),
    "Borg": ("Queens Vessel", "The Borg Queen"),
}

U("USS Enterprise", F, 2, 36, 60, 5, 120, "sn_cruiser", "lawful", [], "fighter",
  [A("phaser", "phaser array", "blade", "melee", 10, 3, "phaser"),
   A("torpedo", "quantum torpedo", "pierce", "ranged", 11, 2, "quantum")],
  ("federation", dict(saucer=(8, 13, 9), neck=(-4, 2, 3), secondary=(-8, 9, 3), hull="#c8cdd5",
                      nacelles=[(-22, -6, 8.5, 2.4), (-22, -6, -8.5, 2.4)], scale=1.1, cx=37)),
  "The Sovereign-class flagship of Starfleet under the command of Admiral Picard. Its crew is the best in the "
  "fleet, and nearby ships fight harder knowing the Enterprise is with them.", abilities=["leadership"])
U("IKS Neghvar", K, 2, 36, 64, 5, 120, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor cannons", "fire", "melee", 13, 3, "disruptor"),
   A("torpedo", "photon torpedo", "pierce", "ranged", 7, 2, "torpedo")],
  ("klingon", dict(head=(16, 5.5, 4.5), neck=(2, 13, 2.8), body=(-7, 11, 7), span=16, sweep=-3, scale=1.08,
                   hull="#5b6b4a")),
  "The flagship of the Klingon Empire, commanded by Chancellor Martok. Martok leads from the front, and every "
  "warrior near him fights for glory.", abilities=["leadership"])
U("IRW Khazara", R, 2, 36, 56, 5, 120, "sn_cruiser", "chaotic", [], "fighter",
  [A("disruptor", "disruptor", "fire", "melee", 9, 3, "disruptor"),
   A("plasma", "plasma torpedo", "fire", "ranged", 18, 1, "plasma")],
  ("romulan", dict(head=(16, 4.5, 3.5), span=19, length=28, double=True, feathers=4, scale=1.06,
                   beak_glow=True, hull="#3f7a5a")),
  "A D’deridex-class warbird under Commander Sela, daughter of Tasha Yar and a Romulan general. Sela is cunning "
  "and patient, and her warbird can vanish into a nebula.", abilities=["leadership", "cloak"])
U("Founder Flagship", D, 2, 36, 62, 5, 120, "sn_cruiser", "neutral", [], "fighter",
  [A("polaron", "polaron beam", "cold", "melee", 10, 3, "polaron"),
   A("torpedo", "polaron torpedo", "cold", "ranged", 9, 3, "polaron_t")],
  ("jemhadar", dict(length=18, width=12, scale=1.0, hull="#8a7aa8")),
  "The command ship of the Female Changeling, leader of the Founders. The Jem’Hadar around her would die without "
  "hesitation to carry out her will.", abilities=["leadership"])
U("Queens Vessel", B, 2, 36, 64, 4, 120, "sn_borg", "neutral", [], "fighter",
  [A("cutting", "cutting beam", "arcane", "melee", 10, 3, "cutting"),
   A("assimilate", "assimilation", "arcane", "melee", 7, 2, "assimilate", ["assimilate"]),
   A("tractor", "tractor beam", "impact", "ranged", 7, 2, "tractor", ["slows"])],
  ("borg", dict(kind="diamond", scale=1.12, seed=21)),
  "The vessel of the Borg Queen, the voice of the Collective. She brings order to chaos, and her ship repairs "
  "itself while she directs the drones around her.", abilities=["leadership", "regenerates"])

for _f in FACTIONS:
    _f["leader"] = [HEROES[_f["id"]][0]]
