# Starnoth: Voyager

A Star Trek: Voyager themed multiplayer add-on for [Battle for Wesnoth](https://www.wesnoth.org/) 1.18,
set in the Delta Quadrant.

- Keeps Wesnoth's rules and replaces the units, terrain, maps, sounds and music.
- Includes 4 multiplayer maps and a random map generator.

## Install (macOS)

Tested on macOS Tahoe 26.7.3. You need Battle for Wesnoth 1.18 (Steam or [wesnoth.org](https://www.wesnoth.org/)).

1. Unzip `Starnoth-1.0a-macOS.zip`.
2. Double-click **Install Starnoth.command**.
3. If macOS blocks it, go to **System Settings → Privacy & Security** and click **Open Anyway**.
4. Wait for the installer in Terminal to finish.
5. Start Wesnoth, go to **Multiplayer → Local Game**, and choose the **Starnoth** era.

To remove it, double-click **Uninstall Starnoth.command**. To install from this repository instead,
run `./install.sh` (see [REBUILDING.md](REBUILDING.md)).

## Factions

| Faction | Leader | Alignment | Style |
|---|---|---|---|
| United Federation of Planets | Captain Kathryn Janeway (USS Voyager) | lawful | balanced ships with phasers and torpedoes, healers |
| Vidiian Sodality | Surgeon Sulan | chaotic | draining, poison and slowing |
| Species 8472 | Valerie Archer (Bioship Alpha) | liminal | bio-energy that devastates the Borg, can't be assimilated |
| The Borg Collective | The Borg Queen | neutral | slow, tough cubes; assimilation turns kills into Borg ships |

Full unit stats are in [FACTIONS.txt](FACTIONS.txt) and the in-game Help.

## Rules at a glance

Damage types: phaser = blade, torpedo = pierce, kinetic = impact, plasma/disruptor = fire,
polaron/telepathy = cold, subspace = arcane.

Terrain: Open Space and Warp Trails = flat, Nebula = forest, Asteroids = hills/mountains, Ion Storm = swamp,
Plasma Field = sand, Dust Cloud = shallow water, Planetary System = village, Shipyard = castle/keep.
Stars and black holes are impassable (black holes damage adjacent ships); wormholes teleport to their pair.

Time of day is a "stellar cycle": Stellar Dawn → Solar High → Solar Wane → Ion Dusk → Deep Dark → Null Watch.

## Optional: Warp-trail mod

The installer replaces Wesnoth's movement footprints with a blue starmap course line. Wesnoth only allows
this from its user-data `images/` folder, so it affects **every** Wesnoth game, not just Starnoth.
Run `./install.sh --remove-overrides` to restore the original footprints, then restart Wesnoth.

## Sound and music

Weapon sounds were made with ElevenLabs Sound Effects; the seven-track orchestral soundtrack was made with
Higgsfield/Suno. See [REBUILDING.md](REBUILDING.md) for swapping sounds and rebuilding the add-on.
