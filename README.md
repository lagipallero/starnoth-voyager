# Starnoth: Voyager

A Star Trek: Voyager themed multiplayer add-on for [Battle for Wesnoth](https://www.wesnoth.org/) 1.18,
set in the Delta Quadrant.

- Keeps Wesnoth's rules and replaces the units, terrain, maps, sounds and music.
- Includes 4 multiplayer maps and a random map generator.

## Install (macOS)

Tested on macOS Tahoe 26.7.3. You need Battle for Wesnoth 1.18 (Steam or [wesnoth.org](https://www.wesnoth.org/)).

1. Unzip `Starnoth-1.1-macOS.zip`.
2. Double-click **Install Starnoth.command**.
3. If macOS blocks it, go to **System Settings → Privacy & Security** and click **Open Anyway**.
4. Wait for the installer in Terminal to finish.
5. Start Wesnoth, go to **Multiplayer → Local Game**, and choose the **Starnoth** era.

To remove it, double-click **Uninstall Starnoth.command**. To install from this repository instead,
run `./install.sh` (see [REBUILDING.md](REBUILDING.md)).

## Install (Windows, beta)

**Download [Starnoth-1.1-Windows.zip](https://github.com/lagipallero/starnoth-voyager/releases/download/v1.1-windows-beta/Starnoth-1.1-Windows.zip)**
from the [Windows beta release](https://github.com/lagipallero/starnoth-voyager/releases/tag/v1.1-windows-beta).
You need Battle for Wesnoth 1.18 (Steam or [wesnoth.org](https://www.wesnoth.org/)).

1. Right-click `Starnoth-1.1-Windows.zip`, choose **Extract All...**, and open the extracted folder.
2. Double-click **Install Starnoth.bat**.
3. If Windows shows "Windows protected your PC", click **More info → Run anyway**.
4. Wait for the installer in the console window to finish.
5. Start Wesnoth, go to **Multiplayer → Local Game**, and choose the **Starnoth** era.

To remove it, double-click **Uninstall Starnoth.bat**. The add-on is installed into
`Documents\My Games\Wesnoth1.18\data\add-ons\Starnoth`.

## Factions

| Faction | Leader | Alignment | Style |
|---|---|---|---|
| United Federation of Planets | Captain Kathryn Janeway (USS Voyager) | lawful | varied fleet: fast Intrepids, heavy Excelsiors, fragile but hard-hitting Maquis raiders, and a one-of-a-kind EMH |
| Vidiian Sodality | Surgeon Sulan | chaotic | draining, poison and slowing |
| Species 8472 | Valerie Archer (Bioship Alpha) | liminal | tough organic hulls that resist energy weapons; can't be assimilated |
| The Borg Collective | The Borg Queen | neutral | cheap, slow, heavily armored cubes and an Assault Cube tank; assimilation turns kills into Borg ships |

### Recruits

| Faction | Recruits (cost in gold) |
|---|---|
| Federation | Intrepid Cruiser 16, Excelsior Cruiser 19, Nova Science Vessel 16, Shuttlecraft 13, Maquis Raider 16, Emergency Medical Hologram 70 |
| Vidiian | Warship 15, Harvester 17, Scout 14, Phage Frigate 16, Medical Ship 16 |
| Species 8472 | Bioship 16, Singularity Scout 15, Lancer Bioship 16, Telepath Bioship 16, Spawning Pod 16 |
| Borg | Borg Cube 14, Assimilated Vessel 8, Borg Probe 15, Borg Pyramid 15, Borg Regeneration Node 15, Borg Assault Cube 40 |

**Special units:**

- **Emergency Medical Hologram** (Federation, level 2, one per game): 90 HP, 15×3 nanoprobes that assimilate
  what they destroy, 12×3 slowing hypospray; cures, heals +8 and repairs itself.
- **Borg Assault Cube** (Borg, level 2): the Collective's tank. 84 HP, only 3 moves, 16×3 fusion beam and
  12×2 torpedoes, with heavier armor than any other Borg ship.
- **Excelsior Cruiser** (Federation): a slow heavy cruiser with 48 HP and 9×2 torpedoes; can't enter dense
  asteroid fields. Advances to the Excelsior Refit.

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
Run `./install.sh --remove-overrides` (Windows: `powershell -ExecutionPolicy Bypass -File install.ps1 -RemoveOverrides`) to restore the original footprints, then restart Wesnoth.
