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
             "exploration. Starfleet is not built for war, yet its ships are the most versatile in the quadrant: "
             "every hull carries both phasers and torpedoes, and its science and hospital ships keep battered "
             "crews in the fight long after other fleets would have retreated.",
        strengths=["Every ship has a solid close-range and long-range attack",
                   "Healers: the Oberth heals +4, the Olympic cures and heals +8",
                   "Torpedoes (pierce) are strong against the Borg",
                   "Lawful: +25% damage during Solar High and Solar Wane"],
        weaknesses=["No cloaking ships and no special mobility on rough terrain",
                    "Weaker at night (Deep Dark, Null Watch)",
                    "Few high-damage burst attacks"],
        tactics=["Hold a line of Miranda Cruisers and Saladin Destroyers by day and pull back at night.",
                 "Park an Oberth behind the front line; its heals keep your cheap cruisers alive.",
                 "Use Danube Runabouts to grab planets early, then let them level into skirmishing Sabers.",
                 "Against the Borg, mass Steamrunner and Akira torpedoes. Borg shields shrug off phasers."],
        key=["Miranda Cruiser", "Oberth Science Vessel", "Saladin Destroyer", "Sovereign Flagship"]),
    "Klingon": dict(
        lore="The Klingon Empire is a warrior culture that lives for honor and glory in battle. Its ships are "
             "rugged and heavily armed at close range, and its captains would rather ram an enemy than retreat. "
             "Klingon Birds-of-Prey pioneered tactical cloaking, appearing out of nebulae to strike without warning.",
        strengths=["Hard-hitting close-range disruptors (fire)",
                   "Berserk boarding parties that fight until one side is destroyed",
                   "Birds-of-Prey cloak inside nebulae and ion storms",
                   "Chaotic: +25% damage during Deep Dark and Null Watch"],
        weaknesses=["No healers: damaged ships must retreat to planets",
                    "Weak long-range attacks",
                    "Weaker in daylight (Solar High, Solar Wane)"],
        tactics=["Strike at night. Advance at Ion Dusk and hit hard during Deep Dark.",
                 "Hide Birds-of-Prey in nebulae near enemy planets and ambush the ships that come to claim them.",
                 "Send Boarding Shuttles against healers and archers that have weak close-range attacks.",
                 "Use Klingon Escorts to soften up targets before your battlecruisers move in."],
        key=["D7 Battlecruiser", "BRel Bird of Prey", "Klingon Boarding Shuttle", "Vorcha Attack Cruiser"]),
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
    "Dominion": dict(
        lore="The Dominion rules the Gamma Quadrant through the shapeshifting Founders. Its fleets are crewed by "
             "the genetically engineered Jem'Hadar, kept loyal by the drug ketracel-white, and commanded by the "
             "Vorta. In this war it fights alongside the Cardassian Union and the Breen Confederacy.",
        strengths=["Polaron weapons (cold) that few factions resist",
                   "Breen energy dampeners slow enemy ships",
                   "Healers: the Ketracel Tender heals +4, the Vorta Command Ship cures and heals +8",
                   "Mixed alignments: Jem'Hadar are neutral, Cardassians lawful, Breen chaotic"],
        weaknesses=["No cloaking ships",
                    "Cardassian and Breen ships are each strong only at their own time of day",
                    "Jem'Hadar lack the heavy armor of other frontline ships"],
        tactics=["Lead with Jem'Hadar Attack Ships. They are neutral, so they fight equally well day and night.",
                 "Slow the toughest enemy ship with a Breen Frigate before attacking it.",
                 "Use Galor Cruisers by day and Breen Frigates by night.",
                 "Keep a Ketracel Tender beside your front line."],
        key=["Jem'Hadar Attack Ship", "Breen Frigate", "Galor Cruiser", "Jem'Hadar Battleship"]),
    "Borg": dict(
        lore="The Borg Collective is a hive mind of cybernetic drones that assimilates entire civilizations. Borg "
             "vessels are slow and ugly, but their adaptive shielding learns to resist energy weapons, their "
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
                    "Assimilation does not work on ships orbiting a planet"],
        tactics=["Recruit cheap Assimilated Vessels early. Every kill they make adds another ship to your fleet.",
                 "Slow the enemy with Pyramids and Probes, then finish slowed ships with assimilation.",
                 "Drive enemies off planets first; assimilation fails against ships in planet orbit.",
                 "Keep a Regeneration Node with your main group; Borg are slow to retreat for repairs."],
        key=["Assimilated Vessel", "Borg Tactical Probe", "Borg Pyramid", "Borg Cube"]),
}

ERA_OVERVIEW = (
    "Five spacefaring powers battle for control of the quadrant: the Federation, the Klingon Empire, the "
    "Romulan Star Empire, the Dominion Alliance and the Borg Collective. The rules are standard Wesnoth "
    "rules; only the ships, terrain and maps are new."
)

DAMAGE_TABLE = [
    ("phaser", "blade", "directed energy beams"),
    ("torpedo", "pierce", "photon, quantum and Borg torpedoes"),
    ("kinetic", "impact", "ramming, deflector pulses and tractor beams"),
    ("plasma", "fire", "disruptors and plasma torpedoes"),
    ("polaron", "cold", "polaron beams and Breen energy dampeners"),
    ("subspace", "arcane", "Borg cutting beams, assimilation and thalaron radiation"),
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
]

HULLS = [
    ("Cruiser", "the standard hull, average everywhere"),
    ("Heavy", "armored and slow; cannot enter dense asteroids"),
    ("Light craft", "fast and agile, but fragile against kinetic attacks"),
    ("Cloaker", "moves freely through nebulae and defends well there"),
    ("Borg", "slow and easy to hit, but resists energy weapons"),
]

TRAITS_TEXT = (
    "Ships get two random traits: <italic>text='reinforced hull'</italic> (+4 HP), "
    "<italic>text='veteran crew'</italic> (20% less XP needed), <italic>text='tuned engines'</italic> "
    "(+1 move, -5% HP), <italic>text='overcharged weapons'</italic> (+1 close-range damage) or "
    "<italic>text='targeting scanners'</italic> (+1 long-range damage). Borg ships always have "
    "<italic>text='collective'</italic> plus one random trait."
)
