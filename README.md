# Starnoth

A Star Trek themed multiplayer add-on for [Battle for Wesnoth](https://www.wesnoth.org/) 1.18, set in the
Delta Quadrant of the Voyager era.
It keeps Wesnoth's rules (hexes, time of day, villages, recruiting, XP, traits) and replaces
the units, terrain and maps. There is no campaign. The soundtrack is original (see Music below).

## Install and play

You need Battle for Wesnoth 1.18 (Steam or [wesnoth.org](https://www.wesnoth.org/)).

**Players (macOS):** get `Starnoth-1.0a-macOS.zip`, unzip it, and double-click
**Install Starnoth.command**. The first time, macOS asks you to allow it once (the zip's
`READ ME FIRST.txt` shows how). The installer finds Wesnoth, starts it once if it has never been
run, installs the add-on, asks whether to add the starmap route line, and offers to open the game.
**Uninstall Starnoth.command** removes everything again.

**From this repository:** run `./install.sh`. It copies `Starnoth/` into Wesnoth's add-on folder
(the Steam build is sandboxed under `~/Library/Containers/org.wesnoth.Wesnoth/`). Re-run it after
every rebuild (see [REBUILDING.md](REBUILDING.md)). `./install.sh --uninstall` removes it,
`--no-overrides` skips the route line. If the script can't find Wesnoth's folder, look in Wesnoth's
Game Version dialog under Paths → User Data, then run `./install.sh "<that path>"`.

**Making the player zip:** `./tools/package.sh` builds `dist/Starnoth-<version>-macOS.zip` from the
current build (the add-on, the installer, the uninstaller and a read-me). Share that file.

Then in Wesnoth, go to Multiplayer → Local Game, choose the **Starnoth** era, and pick a
**Starnoth** map or **Starnoth (Delta Quadrant)** for a random one.

## Factions and characters

Each faction is always led by its own hero. Recruits start at level 1 (the Borg also have a cheap level 0)
and level up as in normal Wesnoth. The full stats of every ship are in [FACTIONS.txt](FACTIONS.txt)
and in the in-game Help.

### United Federation of Planets

**Leader: Captain Kathryn Janeway**, aboard **USS Voyager**, an Intrepid-class starship (leadership, 6 moves). Alignment: lawful.

Stranded seventy thousand light years from home, Voyager has gathered a small fleet around her: sister ships, Maquis raiders and shuttles, all of them ships seen in the series. Every hull carries both phasers and torpedoes, shuttles scout far ahead, and the ship's holographic doctor keeps crews alive and turns stolen Borg nanoprobes into a weapon.

| Recruit | Role | Upgrade path |
|---|---|---|
| Intrepid Cruiser | frontline | Intrepid Cruiser → Prometheus Cruiser → Armored Intrepid |
| Nova Science Vessel | support | Nova Science Vessel → Nova Refit |
| Shuttlecraft | scout | Shuttlecraft → Delta Flyer |
| Maquis Raider | ranged | Maquis Raider → Maquis Strike Raider |
| Emergency Medical Hologram | support (unique) | none: one per side per game |

**Strengths:** every ship has a solid close-range and long-range attack; healers: the Nova and the EMH heal +4, the Nova Refit cures and heals +8; the EMH's nanoprobes assimilate the ships he destroys; torpedoes (pierce) are strong against the Borg and Species 8472; lawful: +25% damage during Solar High and Solar Wane.  
**Weaknesses:** weaker at night (Deep Dark, Null Watch); few high-damage burst attacks; only one EMH per game, so losing him is permanent.

### Vidiian Sodality

**Leader: Surgeon Sulan**, aboard the **Sodality Command Ship** (leadership). Alignment: chaotic.

For two thousand years the Phage has devoured the Vidiians' bodies, and they survive by harvesting organs from other species. Their ships are hunters: tractor beams to hold, surgical teams to take, and Phage bio-weapons to weaken.

| Recruit | Role | Upgrade path |
|---|---|---|
| Vidiian Warship | frontline | Vidiian Warship → Vidiian Battle Cruiser → Sodality Flagship |
| Vidiian Harvester | raider | Vidiian Harvester → Vidiian Harvest Ship |
| Vidiian Scout | scout | Vidiian Scout → Vidiian Interceptor |
| Vidiian Phage Frigate | ranged | Vidiian Phage Frigate → Vidiian Plague Cruiser |
| Vidiian Medical Ship | support | Vidiian Medical Ship → Vidiian Surgical Ship |

**Strengths:** harvesting and surgical teams drain (heal themselves as they hit); Phage bio-torpedoes poison; tractor beams slow; healers: the Medical Ship heals +4, the Surgical Ship cures and heals +8; chaotic: +25% damage during Deep Dark and Null Watch.  
**Weaknesses:** the Phage: slightly weaker hulls than other factions; weaker in daylight; poison does nothing to the Borg.

### Species 8472

**Leader: Valerie Archer**, aboard **Bioship Alpha** (leadership, regenerates). Alignment: liminal.

Species 8472 come from fluidic space, a realm with no stars at all. When the Borg tried to assimilate them, they came through quantum singularities in living bioships and tore the Collective apart. Their cells reject nanoprobes and they are powerful telepaths.

| Recruit | Role | Upgrade path |
|---|---|---|
| Bioship | frontline | Bioship → Battle Bioship → Bioship Array |
| Singularity Scout | scout | Singularity Scout → Singularity Hunter |
| Lancer Bioship | ranged | Lancer Bioship → Siege Bioship |
| Telepath Bioship | support | Telepath Bioship → Telepath Overseer |
| Spawning Pod | support | Spawning Pod → Fluidic Nursery |

**Strengths:** bio-energy beams (arcane) devastate the Borg; organic hulls resist phasers, plasma and subspace; cannot be assimilated; telepath bioships slow their targets; liminal: +25% damage at Stellar Dawn and Ion Dusk and never weakened by the stellar cycle.  
**Weaknesses:** torpedoes (pierce) do +20% damage (nanoprobe warheads); slightly lower base damage to make up for liminal.

### The Borg Collective

**Leader: The Borg Queen**, aboard the **Queen’s Vessel** (leadership, self-repair). Alignment: neutral.

The Borg Collective is a hive mind of cybernetic drones, and the Delta Quadrant is its home. Cubes are everywhere: the Borg Cube is a cheap level-1 ship and the backbone of every Borg fleet. Adaptive shielding learns to resist energy weapons, tractor beams hold prey in place, and every ship they destroy can be turned into another Borg vessel. Resistance is futile.

| Recruit | Role | Upgrade path |
|---|---|---|
| Borg Cube | frontline (most common) | Borg Cube → Borg Tactical Cube → Borg Unimatrix Cube |
| Assimilated Vessel | frontline | Assimilated Vessel → Borg Drone Ship |
| Borg Probe | scout | Borg Probe → Borg Sphere |
| Borg Pyramid | ranged | Borg Pyramid → Borg Diamond |
| Borg Regeneration Node | support | Borg Regeneration Node → Borg Interlink Hub |

**Strengths:** adaptive shields: strong resistance to phasers (blade), plasma (fire) and polaron (cold); assimilation (plague): ships destroyed by it become Assimilated Vessels; many tractor beams that slow enemies; neutral: unaffected by the stellar cycle; cannot be poisoned or assimilated.  
**Weaknesses:** slow: most Borg ships have only 4 moves; poor defense everywhere; vulnerable to torpedoes (pierce), kinetic (impact) and subspace (arcane) attacks, including Species 8472 bio-energy; assimilation does not work on ships orbiting a planet or on Species 8472.

## Random map: Starnoth (Delta Quadrant)

Besides the four hand-made maps, **Starnoth (Delta Quadrant)** builds a new map for every game with Wesnoth's own
random map generator, set up for space: asteroid ridges and dense asteroid belts, open space, nebula basins,
ion storms, plasma fields, dust clouds, planetary systems and shipyards linked by faint warp trails, plus a few
stars, a black hole and a pair of linked wormholes.
In the game setup screen, use the generator settings to choose the number of fleets (2 to 4 work well), the
sector's size and the number of planets, and regenerate the map until the starting positions look fair:
random sectors are not mirrored like the hand-made maps. The terrain rules live in `tools/build.py`
(`random_sector_cfg`).

## Rule mapping

Weapon types use Wesnoth's damage types, so the game still shows the original labels:

| Starnoth | Wesnoth |
|----------|---------|
| phaser | blade |
| torpedo | pierce |
| kinetic (ramming, tractor beams) | impact |
| plasma / disruptor | fire |
| polaron / dampener / telepathy | cold |
| subspace (Borg cutting beam, nanoprobes, bio-energy) | arcane |

| Terrain | Behaves like |
|---------|--------------|
| Open Space | flat |
| Nebula | forest |
| Asteroid Field / Dense Asteroids | hills / mountains |
| Ion Storm | swamp |
| Plasma Field | sand |
| Dust Cloud | shallow water |
| Planetary System | village: income and repairs |
| Shipyard / Shipyard Command | its own terrain: castle / keep, where leaders recruit |
| Star, Black Hole | impassable; a black hole deals 8 damage to ships that start their turn next to it (never below 1 HP) |
| Warp Trail | flat, exactly like Open Space: faint lanes charted between the shipyards (mirrored on the hand-made maps) |
| Wormhole | flat; end a move on it to jump to the linked wormhole if no ship is on it, arriving with no moves left |

Time of day is a "stellar cycle": Stellar Dawn → Solar High → Solar Wane → Ion Dusk →
Deep Dark → Null Watch, with the usual lawful, chaotic and liminal bonuses.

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

## Sound effects

Weapon and explosion sounds were generated with ElevenLabs Sound Effects v3: one shot sound per weapon (phasers,
photon/quantum/Borg torpedoes, disruptors, Borg cutting beams, tractor and dampener beams, deflector pulses,
Phage torpedoes, Species 8472 bio-beams and telepathy, boarding teams, assimilation, bio-claws) plus shared
energy, torpedo, metal and organic impacts and a ship explosion. A hit is the shot with its impact mixed in; a
miss is the shot alone. They are levelled to the same loudness and ship inside the add-on (`Starnoth/sounds/`).
Interface sounds (buttons, menus, turn bell) are Wesnoth's own.

All four variations of every sound are kept in `sfx-source/elevenlabs/variants/`, and `picks.json` says which
one the game uses. To swap one, change its number there and run `python3 tools/sfx_elevenlabs.py --offline`,
then `python3 tools/build.py --no-art` and `./install.sh`.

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
