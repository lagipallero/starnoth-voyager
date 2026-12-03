# Starnoth

A Star Trek themed multiplayer add-on for [Battle for Wesnoth](https://www.wesnoth.org/) 1.18.
It keeps Wesnoth's rules (hexes, time of day, villages, recruiting, XP, traits) and replaces
the units, terrain and maps. There is no campaign. The soundtrack is original (see Music below).

## Install and play

1. Install Wesnoth 1.18 (Steam or wesnoth.org) and start it once.
2. Run `./install.sh`. It copies `Starnoth/` into Wesnoth's add-on folder (the Steam build is
   sandboxed under `~/Library/Containers/org.wesnoth.Wesnoth/`). Re-run it after every rebuild
   (see [REBUILDING.md](REBUILDING.md)). If the script can't
   find the folder, look in Wesnoth's Game Version dialog under Paths → User Data, then run
   `./install.sh "<that path>"`.
3. In Wesnoth, go to Multiplayer → Local Game, choose the **Starnoth** era, then pick a
   **Starnoth** map.

## Factions and characters

Each faction is always led by its own hero. Recruits start at level 1 (the Borg also have a cheap level 0)
and level up as in normal Wesnoth. The full stats of every ship are in [FACTIONS.txt](FACTIONS.txt)
and in the in-game Help.

### United Federation of Planets

**Leader: Admiral Picard**, aboard the **USS Enterprise** (leadership). Alignment: lawful.

The Federation is an alliance of hundreds of worlds bound by a shared charter of peace and exploration. Starfleet is not built for war, yet its ships are the most versatile in the quadrant: every hull carries both phasers and torpedoes, and its science and hospital ships keep battered crews in the fight long after other fleets would have retreated.

| Recruit | Role | Upgrade path |
|---|---|---|
| Miranda Cruiser | frontline | Miranda Cruiser → Excelsior Cruiser → Sovereign Flagship |
| Oberth Science Vessel | support | Oberth Science Vessel → Olympic Hospital Ship |
| Danube Runabout | scout | Danube Runabout → Saber Interceptor |
| Steamrunner Frigate | ranged | Steamrunner Frigate → Akira Strike Cruiser |
| Saladin Destroyer | frontline | Saladin Destroyer → Defiant Escort |

**Strengths:** every ship has a solid close-range and long-range attack; healers: the Oberth heals +4, the Olympic cures and heals +8; torpedoes (pierce) are strong against the Borg; lawful: +25% damage during Solar High and Solar Wane.  
**Weaknesses:** no cloaking ships and no special mobility on rough terrain; weaker at night (Deep Dark, Null Watch); few high-damage burst attacks.

### Klingon Empire

**Leader: Chancellor Martok**, aboard the **IKS Negh’Var** (leadership). Alignment: chaotic.

The Klingon Empire is a warrior culture that lives for honor and glory in battle. Its ships are rugged and heavily armed at close range, and its captains would rather ram an enemy than retreat. Klingon Birds-of-Prey pioneered tactical cloaking, appearing out of nebulae to strike without warning.

| Recruit | Role | Upgrade path |
|---|---|---|
| D7 Battlecruiser | frontline | D7 Battlecruiser → K’t’inga Battlecruiser → Vor’cha Attack Cruiser |
| B’rel Bird-of-Prey | raider | B’rel Bird-of-Prey → K’vort Bird-of-Prey |
| Raptor Scout | scout | Raptor Scout → Heavy Raptor |
| Klingon Boarding Shuttle | frontline | Klingon Boarding Shuttle → Klingon Assault Transport |
| Klingon Escort | ranged | Klingon Escort → Klingon Torpedo Cruiser |

**Strengths:** hard-hitting close-range disruptors (fire); berserk boarding parties that fight until one side is destroyed; birds-of-Prey cloak inside nebulae and ion storms; chaotic: +25% damage during Deep Dark and Null Watch.  
**Weaknesses:** no healers: damaged ships must retreat to planets; weak long-range attacks; weaker in daylight (Solar High, Solar Wane).

### Romulan Star Empire

**Leader: Commander Sela**, aboard the **IRW Khazara** (leadership, cloaking). Alignment: chaotic.

The Romulan Star Empire is secretive, patient and ruthless. Its warbirds rely on cloaking devices and the dreaded plasma torpedo, a single slow shot that can cripple a ship outright. The Tal Shiar intelligence service and the enslaved Remans fight alongside the fleet, each in their own shadowy way.

| Recruit | Role | Upgrade path |
|---|---|---|
| Mogai Escort | frontline | Mogai Escort → Valdore Warbird → D’deridex Warbird |
| Romulan Bird-of-Prey | raider | Romulan Bird-of-Prey → Shrike Warbird |
| Talon Scout | scout | Talon Scout → Norexan Recon Ship |
| Tal Shiar Infiltrator | raider | Tal Shiar Infiltrator → Tal Shiar Operative |
| Reman Assault Ship | frontline | Reman Assault Ship → Reman Warbird |

**Strengths:** huge single-shot plasma torpedoes (fire); several cloaking ships; the Tal Shiar Operative is invisible at night anywhere; backstab: Tal Shiar ships deal double damage when an enemy is flanked; reman ships drain life with thalaron (arcane) attacks.  
**Weaknesses:** plasma torpedoes have only one strike, so damage is very swingy; fragile hulls and no healers; almost all damage is fire; enemies that resist fire are tough nuts.

### Dominion Alliance

**Leader: The Female Changeling**, aboard the **Founder Flagship** (leadership). Alignment: mixed (Jem'Hadar neutral, Cardassians lawful, Breen chaotic).

The Dominion rules the Gamma Quadrant through the shapeshifting Founders. Its fleets are crewed by the genetically engineered Jem'Hadar, kept loyal by the drug ketracel-white, and commanded by the Vorta. In this war it fights alongside the Cardassian Union and the Breen Confederacy.

| Recruit | Role | Upgrade path |
|---|---|---|
| Jem’Hadar Attack Ship | frontline | Jem’Hadar Attack Ship → Jem’Hadar Battle Cruiser → Jem’Hadar Battleship |
| Breen Frigate | raider | Breen Frigate → Breen Warship |
| Galor Cruiser | ranged | Galor Cruiser → Keldon Cruiser |
| Hideki Fighter | scout | Hideki Fighter → Hideki Wing Leader |
| Ketracel Tender | support | Ketracel Tender → Vorta Command Ship |

**Strengths:** polaron weapons (cold) that few factions resist; breen energy dampeners slow enemy ships; healers: the Ketracel Tender heals +4, the Vorta Command Ship cures and heals +8; mixed alignments: Jem'Hadar are neutral, Cardassians lawful, Breen chaotic.  
**Weaknesses:** no cloaking ships; cardassian and Breen ships are each strong only at their own time of day; jem'Hadar lack the heavy armor of other frontline ships.

### The Borg Collective

**Leader: The Borg Queen**, aboard the **Queen’s Vessel** (leadership, self-repair). Alignment: neutral.

The Borg Collective is a hive mind of cybernetic drones that assimilates entire civilizations. Borg vessels are slow and ugly, but their adaptive shielding learns to resist energy weapons, their tractor beams hold prey in place, and every ship they destroy can be turned into another Borg vessel. Resistance is futile.

| Recruit | Role | Upgrade path |
|---|---|---|
| Assimilated Vessel | frontline | Assimilated Vessel → Borg Drone Ship |
| Borg Probe | scout | Borg Probe → Borg Sphere |
| Borg Tactical Probe | frontline | Borg Tactical Probe → Borg Tactical Sphere → Borg Cube |
| Borg Pyramid | ranged | Borg Pyramid → Borg Diamond |
| Borg Regeneration Node | support | Borg Regeneration Node → Borg Interlink Hub |

**Strengths:** adaptive shields: strong resistance to phasers (blade), plasma (fire) and polaron (cold); assimilation (plague): ships destroyed by it become Assimilated Vessels; many tractor beams that slow enemies; neutral: unaffected by the stellar cycle; cannot be poisoned or assimilated.  
**Weaknesses:** slow: most Borg ships have only 4 moves; poor defense everywhere; Borg ships are easy to hit; vulnerable to torpedoes (pierce), kinetic (impact) and subspace (arcane) attacks; assimilation does not work on ships orbiting a planet.

## Rule mapping

Weapon types use Wesnoth's damage types, so the game still shows the original labels:

| Starnoth | Wesnoth |
|----------|---------|
| phaser | blade |
| torpedo | pierce |
| kinetic (ramming, tractor beams) | impact |
| plasma / disruptor | fire |
| polaron / dampener | cold |
| subspace (Borg cutting beam, thalaron) | arcane |

| Terrain | Behaves like |
|---------|--------------|
| Open Space | flat |
| Nebula | forest (cloaking ships hide here) |
| Asteroid Field / Dense Asteroids | hills / mountains |
| Ion Storm | swamp (cloaking ships hide here) |
| Plasma Field | sand |
| Dust Cloud | shallow water |
| Planetary System | village: income and repairs |
| Shipyard / Shipyard Command | its own terrain: castle / keep, where leaders recruit |
| Star, Black Hole | impassable |

Time of day is a "stellar cycle": Stellar Dawn → Solar High → Solar Wane → Ion Dusk →
Deep Dark → Null Watch, with the usual lawful and chaotic bonuses.

## Starmap route line (affects all Wesnoth games)

When you plan a move, Starnoth draws a glowing blue starmap course instead of Wesnoth's footprints:
solid through normal hexes, dashed through hexes costing 2 moves, dotted through hexes costing 3 or more.

**Why it is installed outside the add-on.** Wesnoth keeps its footprint images in its top-level
`images/` folder, and searches that folder before any add-on's images, so a replacement shipped
inside the add-on is never used. The footprint file names are set in Wesnoth's own global
configuration, which an add-on cannot change. The only place Wesnoth looks even earlier is the
`images/` folder in its user-data directory, so `install.sh` copies the 18 route images to:

```
~/Library/Containers/org.wesnoth.Wesnoth/Data/Library/Application Support/Wesnoth_1.18/images/footsteps/
```

**The catch.** That folder is not tied to an add-on, so the course line replaces the footprints in
**every** Wesnoth game, not just Starnoth games. Restart Wesnoth after installing (it caches images).

**To get the original footprints back:**

```sh
./install.sh --remove-overrides
```

The images are generated by `tools/lcars.py` (`build_course`) into `userdata-overrides/images/footsteps/`.

## Music

The soundtrack is seven atmospheric orchestral tracks (about 3–4 minutes each) generated with
Higgsfield/Suno from the prompts in this project, shuffled during Starnoth games: **Starlit Horizon**,
**Drift Beyond the Blue**, **Drift Within the Glow**,
**Station Under Siege**, **Battle Stations** (two takes) and **Border of Ash**.

## Rebuilding

Rebuilding info is in [REBUILDING.md](REBUILDING.md).

## Notes

- Star Trek names belong to Paramount. Keep this add-on for private games, and don't upload it
  to the official Wesnoth add-on server.
- To do: unit portraits, animated sprites.
