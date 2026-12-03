"""In-game Help text for Starnoth: faction guides, race lore and the era overview.

Wesnoth's Help builds its Eras, Factions and Units/Races pages from the era,
[multiplayer_side] and [race] descriptions, so this text ends up there.
Help markup: <header>text='...'</header>, <bold>text='...'</bold>, <italic>text='...'</italic>,
<ref>dst='...' text='...'</ref>. Avoid straight apostrophes inside text='...' attributes.
"""

# Per-faction guide, keyed by the faction id in roster.FACTIONS.
GUIDES = {
    "Federation": dict(
        lore="The Federation is an alliance of hundreds of worlds bound by a shared charter of peace and "
             "exploration. Flung seventy thousand light years from home, USS Voyager has gathered a small fleet "
             "of Starfleet ships around her. Every hull carries both phasers and torpedoes, shuttles scout far "
             "ahead, and Voyager's holographic doctor keeps the crews alive and turns stolen Borg nanoprobes "
             "into a weapon.",
        strengths=["Every ship has a solid close-range and long-range attack",
                   "Healers: the Oberth heals +4, the Olympic cures and heals +8, the EMH heals +4",
                   "The Emergency Medical Hologram assimilates the ships it destroys (one per game)",
                   "Torpedoes (pierce) are strong against the Borg and Species 8472",
                   "Lawful: +25% damage during Solar High and Solar Wane"],
        weaknesses=["No cloaking ships and no special mobility on rough terrain",
                    "Weaker at night (Deep Dark, Null Watch)",
                    "Few high-damage burst attacks",
                    "Only one Emergency Medical Hologram per game: losing him is permanent"],
        tactics=["Hold a line of Miranda Cruisers and Saladin Destroyers by day and pull back at night.",
                 "Recruit the EMH early, keep him behind the line, and let him finish off weakened ships to "
                 "assimilate them.",
                 "Send Shuttlecraft to grab planets early; they level into skirmishing Delta Flyers.",
                 "Against the Borg and Species 8472, mass Steamrunner and Akira torpedoes. Both resist phasers."],
        key=["Miranda Cruiser", "Emergency Medical Hologram", "Shuttlecraft", "Sovereign Flagship"]),
    "Vidiian": dict(
        lore="The Vidiian Sodality was once a civilization of artists and explorers. Then came the Phage, a "
             "disease that devours its victims' organs and tissue. For two thousand years the Vidiians have "
             "survived by harvesting healthy organs from other species, and their ships have become hunting "
             "vessels: tractor beams to hold, surgical teams to take, and bio-weapons to weaken.",
        strengths=["Harvesting and surgical teams drain: they heal themselves as they hit",
                   "Phage bio-torpedoes poison enemy crews",
                   "Tractor beams slow enemy ships",
                   "Healers: the Medical Ship heals +4, the Surgical Ship cures and heals +8",
                   "Chaotic: +25% damage during Deep Dark and Null Watch"],
        weaknesses=["The Phage: Vidiian hulls are a little weaker than other factions' ships",
                    "No cloaking ships",
                    "Weaker in daylight (Solar High, Solar Wane)",
                    "Poison is useless against the Borg"],
        tactics=["Strike at night. Advance at Ion Dusk and hit hard during Deep Dark.",
                 "Open with Bioweapon Frigates so the Phage wears targets down while you close in.",
                 "Slow a dangerous ship with a Harvester's tractor beam, then drain it with harvesting teams.",
                 "Keep a Medical Ship behind your Warships; drain and heals make a Vidiian line hard to wear down."],
        key=["Vidiian Warship", "Vidiian Harvester", "Vidiian Bioweapon Frigate", "Sodality Flagship"]),
    "Romulan": dict(
        lore="The Romulan Star Empire is secretive, patient and ruthless. Its warbirds rely on cloaking devices "
             "and the dreaded plasma torpedo, a single slow shot that can cripple a ship outright. The Tal Shiar "
             "intelligence service and the enslaved Remans fight alongside the fleet, each in their own shadowy way.",
        strengths=["Huge single-shot plasma torpedoes (fire)",
                   "Several cloaking ships; the Tal Shiar Operative is invisible at night anywhere",
                   "Backstab: Tal Shiar ships deal double damage when an enemy is flanked",
                   "Reman ships drain life with thalaron (arcane) attacks"],
        weaknesses=["Plasma torpedoes have only one strike, so damage is very swingy",
                    "Fragile hulls and no healers",
                    "Almost all damage is fire; enemies that resist fire are tough nuts"],
        tactics=["Focus fire: several plasma torpedoes on one target are more reliable than one each on many.",
                 "Flank with Tal Shiar Infiltrators so their backstab doubles in damage.",
                 "Put Reman Assault Ships at the front. Their drain keeps them healthy without healers.",
                 "Hold nebulae and ion storms: they hide your Birds-of-Prey and Warbirds."],
        key=["Mogai Escort", "Romulan Bird of Prey", "Tal Shiar Infiltrator", "Dderidex Warbird"]),
    "Species8472": dict(
        lore="Species 8472 live in fluidic space, a realm of organic fluid with no stars and no planets. When "
             "the Borg tried to assimilate them, they came through quantum singularities in living bioships and "
             "tore the Collective apart. Their cells reject nanoprobes, their bio-energy weapons cut through any "
             "shield, and they are powerful telepaths. They see every other species as a threat to be purged.",
        strengths=["Bio-energy beams (arcane) devastate the Borg",
                   "Organic hulls resist phasers (blade), plasma (fire) and subspace (arcane)",
                   "Fluidic biology: cannot be assimilated",
                   "Telepath bioships slow their targets",
                   "Liminal: +25% damage at Stellar Dawn and Ion Dusk, and never weakened by the stellar cycle"],
        weaknesses=["Torpedoes (pierce) hurt: nanoprobe-laced warheads are their bane",
                    "Slightly lower base damage than the other factions",
                    "No cloaking ships"],
        tactics=["Time your big attacks for Stellar Dawn and Ion Dusk.",
                 "Hunt the Borg: bio-energy beams hit Borg ships for +20% and assimilation cannot touch you.",
                 "Against the Federation, kill torpedo ships first and keep Spawning Pods close.",
                 "Slow the enemy's best ship with a Telepath Bioship before your Bioships close in."],
        key=["Bioship", "Lancer Bioship", "Telepath Bioship", "Bioship Array"]),
    "Borg": dict(
        lore="The Borg Collective is a hive mind of cybernetic drones that assimilates entire civilizations, and "
             "the Delta Quadrant is its home. Cubes are everywhere. Borg vessels are slow and ugly, but their adaptive shielding learns to resist energy weapons, their "
             "tractor beams hold prey in place, and every ship they destroy can be turned into another Borg vessel. "
             "Resistance is futile.",
        strengths=["Adaptive shields: strong resistance to phasers (blade), plasma (fire) and polaron (cold)",
                   "Assimilation (plague): ships destroyed by it become Assimilated Vessels",
                   "Many tractor beams that slow enemies",
                   "Neutral: unaffected by the stellar cycle",
                   "Cannot be poisoned or assimilated"],
        weaknesses=["Slow: most Borg ships have only 4 moves",
                    "Poor defense everywhere; Borg ships are easy to hit",
                    "Vulnerable to torpedoes (pierce), kinetic (impact) and subspace (arcane) attacks",
                    "Assimilation does not work on ships orbiting a planet or on Species 8472",
                    "Species 8472 bio-energy (arcane) tears through Borg hulls"],
        tactics=["Borg Cubes are your workhorse: cheap, tough and built in numbers. Make them most of your fleet.",
                 "Mix in cheap Assimilated Vessels. Every kill they make adds another ship to your fleet.",
                 "Slow the enemy with Pyramids and Probes, then finish slowed ships with assimilation.",
                 "Drive enemies off planets first; assimilation fails against ships in planet orbit.",
                 "Keep a Regeneration Node with your main group; Borg are slow to retreat for repairs."],
        key=["Borg Cube", "Assimilated Vessel", "Borg Pyramid", "Borg Unimatrix Cube"]),
}

ERA_OVERVIEW = (
    "Seventy thousand light years from home, USS Voyager and her allies fight for survival in the Delta "
    "Quadrant. Five powers battle for control: the Federation, the Vidiian Sodality, the Romulan Star Empire, "
    "Species 8472 and the Borg Collective. The rules are standard Wesnoth rules; only the ships, terrain and "
    "maps are new."
)

DAMAGE_TABLE = [
    ("phaser", "blade", "directed energy beams"),
    ("torpedo", "pierce", "photon, quantum and Borg torpedoes"),
    ("kinetic", "impact", "ramming, deflector pulses and tractor beams"),
    ("plasma", "fire", "disruptors and plasma torpedoes"),
    ("polaron", "cold", "dampening fields, sedatives and Species 8472 telepathy"),
    ("subspace", "arcane", "Borg cutting beams, nanoprobes, Species 8472 bio-energy and thalaron radiation"),
]

TERRAIN_TABLE = [
    ("Open Space", "flat"), ("Nebula", "forest; cloaking ships hide here"), ("Asteroid Field", "hills"),
    ("Dense Asteroids", "mountains; heavy ships cannot enter"), ("Ion Storm", "swamp; cloaking ships hide here"),
    ("Plasma Field", "sand"), ("Dust Cloud", "shallow water: slow and hard to defend in"), ("Planetary System", "village: income and repairs (+8 HP per turn)"),
    ("Shipyard / Shipyard Command", "castle / keep: leaders recruit here"), ("Star, Black Hole", "impassable"),
]

TIME_TABLE = [
    ("Stellar Dawn", "neutral"), ("Solar High", "lawful +25%, chaotic -25%"),
    ("Solar Wane", "lawful +25%, chaotic -25%"), ("Ion Dusk", "neutral"),
    ("Deep Dark", "chaotic +25%, lawful -25%"), ("Null Watch", "chaotic +25%, lawful -25%"),
    ("Liminal ships", "+25% at Stellar Dawn and Ion Dusk, no penalty at other times"),
]

HULLS = [
    ("Cruiser", "the standard hull, average everywhere"),
    ("Heavy", "armored and slow; cannot enter dense asteroids"),
    ("Light craft", "fast and agile, but fragile against kinetic attacks"),
    ("Cloaker", "moves freely through nebulae and defends well there"),
    ("Borg", "slow and easy to hit, but resists energy weapons"),
    ("Bioship", "living hull: moves freely through nebulae, resists energy weapons, weak to torpedoes"),
]

TRAITS_TEXT = (
    "Ships get two random traits: <italic>text='reinforced hull'</italic> (+4 HP), "
    "<italic>text='veteran crew'</italic> (20% less XP needed), <italic>text='tuned engines'</italic> "
    "(+1 move, -5% HP), <italic>text='overcharged weapons'</italic> (+1 close-range damage) or "
    "<italic>text='targeting scanners'</italic> (+1 long-range damage). Borg ships always have "
    "<italic>text='collective'</italic> and Species 8472 ships <italic>text='fluidic biology'</italic>, "
    "plus one random trait."
)
