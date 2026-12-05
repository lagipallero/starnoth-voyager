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
                   "Healers: the Nova heals +4; the Nova Refit and the EMH cure and heal +8",
                   "The Emergency Medical Hologram is a one-of-a-kind powerhouse: huge HP, devastating attacks, "
                   "self-repair, and it assimilates the ships it destroys",
                   "Diverse fleet: fast Intrepids, heavy Excelsiors, fragile but hard-hitting Maquis raiders",
                   "Torpedoes (pierce) are strong against the Borg and Species 8472",
                   "Lawful: +25% damage during Solar High and Solar Wane"],
        weaknesses=["No special mobility on rough terrain",
                    "Weaker at night (Deep Dark, Null Watch)",
                    "Excelsiors are slow and cannot enter dense asteroid fields",
                    "Maquis raiders and shuttles are fragile",
                    "Only one Emergency Medical Hologram per game, and he is expensive: losing him is permanent"],
        tactics=["Anchor your line with Excelsior Cruisers and flank with fast Intrepids; pull back at night.",
                 "Recruit the EMH early, keep him behind the line, and let him finish off weakened ships to "
                 "assimilate them.",
                 "Send Shuttlecraft to grab planets early; they level into skirmishing Delta Flyers.",
                 "Against the Borg and Species 8472, mass Maquis torpedoes. Both resist phasers."],
        key=["Intrepid Cruiser", "Excelsior Cruiser", "Emergency Medical Hologram", "Maquis Raider", "Armored Intrepid"]),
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
                    "Weaker in daylight (Solar High, Solar Wane)",
                    "Poison is useless against the Borg"],
        tactics=["Strike at night. Advance at Ion Dusk and hit hard during Deep Dark.",
                 "Open with Phage Frigates so the Phage wears targets down while you close in.",
                 "Slow a dangerous ship with a Harvester's tractor beam, then drain it with harvesting teams.",
                 "Keep a Medical Ship behind your Warships; drain and heals make a Vidiian line hard to wear down."],
        key=["Vidiian Warship", "Vidiian Harvester", "Vidiian Phage Frigate", "Sodality Flagship"]),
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
                    "Slightly lower base damage than the other factions"],
        tactics=["Time your big attacks for Stellar Dawn and Ion Dusk.",
                 "Hunt the Borg: bio-energy beams hit Borg ships for +10% and assimilation cannot touch you.",
                 "Against the Federation, kill torpedo ships first and keep Spawning Pods close.",
                 "Slow the enemy's best ship with a Telepath Bioship before your Bioships close in."],
        key=["Bioship", "Lancer Bioship", "Telepath Bioship", "Bioship Array"]),
    "Borg": dict(
        lore="The Borg Collective is a hive mind of cybernetic drones that assimilates entire civilizations, and "
             "the Delta Quadrant is its home. Cubes are everywhere. Borg vessels are slow and ugly, but their adaptive shielding learns to resist energy weapons, their "
             "tractor beams hold prey in place, and every ship they destroy can be turned into another Borg vessel. "
             "Resistance is futile.",
        strengths=["Adaptive shields: strong resistance to phasers (blade), plasma (fire) and polaron (cold)",
                   "Heavy hulls: Borg ships carry more hit points than other factions' ships",
                   "Borg Assault Cube: a slow, heavily armored tank with devastating fusion beams",
                   "Assimilation (plague): ships destroyed by it become Assimilated Vessels",
                   "Many tractor beams that slow enemies",
                   "Neutral: unaffected by the stellar cycle",
                   "Cannot be poisoned or assimilated"],
        weaknesses=["Slow: most Borg ships have only 4 moves, the Assault Cube only 3",
                    "Poor defense everywhere; Borg ships are easy to hit",
                    "Vulnerable to torpedoes (pierce), kinetic (impact) and subspace (arcane) attacks",
                    "Assimilation does not work on ships orbiting a planet or on Species 8472",
                    "Species 8472 bio-energy (arcane) tears through Borg hulls"],
        tactics=["Borg Cubes are your workhorse: cheap, tough and built in numbers. Make them most of your fleet.",
                 "Mix in cheap Assimilated Vessels. Every kill they make adds another ship to your fleet.",
                 "Slow the enemy with Pyramids and Probes, then finish slowed ships with assimilation.",
                 "Push an Assault Cube at the enemy line and screen it with Cubes; it hits harder than anything else.",
                 "Drive enemies off planets first; assimilation fails against ships in planet orbit.",
                 "Keep a Regeneration Node with your main group; Borg are slow to retreat for repairs."],
        key=["Borg Cube", "Borg Assault Cube", "Assimilated Vessel", "Borg Pyramid", "Borg Unimatrix Cube"]),
}

ERA_OVERVIEW = (
    "Seventy thousand light years from home, USS Voyager and her allies fight for survival in the Delta "
    "Quadrant. Four powers battle for control: the Federation, the Vidiian Sodality, "
    "Species 8472 and the Borg Collective. The rules are standard Wesnoth rules; only the ships, terrain and "
    "maps are new."
)

DAMAGE_TABLE = [
    ("phaser", "blade", "directed energy beams"),
    ("torpedo", "pierce", "photon, quantum and Borg torpedoes"),
    ("kinetic", "impact", "ramming, deflector pulses and tractor beams"),
    ("plasma", "fire", "disruptors"),
    ("polaron", "cold", "dampening fields, sedatives and Species 8472 telepathy"),
    ("subspace", "arcane", "Borg cutting beams, nanoprobes, and Species 8472 bio-energy"),
]

TERRAIN_TABLE = [
    ("Open Space", "flat"), ("Nebula", "forest"), ("Asteroid Field", "hills"),
    ("Dense Asteroids", "mountains; heavy ships cannot enter"), ("Ion Storm", "swamp"),
    ("Plasma Field", "sand"), ("Dust Cloud", "shallow water: slow and hard to defend in"), ("Planetary System", "village: income and repairs (+8 HP per turn)"),
    ("Shipyard / Shipyard Command", "castle / keep: leaders recruit here"), ("Star, Black Hole", "impassable; black holes deal 8 damage to ships that start their turn next to one (never fatal)"),
    ("Warp Trail", "open space: faint lanes charted between shipyards and planets"),
    ("Wormhole", "open space; end a move here to jump to the linked wormhole (if free), arriving with no moves"),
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
    ("Borg", "slow and easy to hit, but resists energy weapons"),
    ("Bioship", "living hull: moves freely through nebulae, resists energy weapons, weak to torpedoes"),
]

TRAITS_TEXT = (
    "Ships get two random traits: <italic>text='reinforced'</italic> (+4 HP), "
    "<italic>text='veteran'</italic> (20% less XP needed), <italic>text='tuned'</italic> "
    "(+1 move, -5% HP), <italic>text='overcharged'</italic> (+1 close-range damage) or "
    "<italic>text='targeting'</italic> (+1 long-range damage). Borg ships always have "
    "<italic>text='collective'</italic> and Species 8472 ships <italic>text='fluidic'</italic>, "
    "plus one random trait."
)
