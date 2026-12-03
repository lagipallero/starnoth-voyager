"""Download every completed generation in a saved creative_get_flow_run_status result.
Names come from the prompt's opening words; variations are numbered _1.._4 in creation order."""
import json, os, subprocess, sys
KEYS = [("Starship phaser", "phaser"), ("Photon torpedo", "torpedo"), ("Quantum torpedo", "quantum"),
        ("Alien disruptor", "disruptor"), ("Borg cutting", "cutting"), ("Borg torpedo", "borg_t"),
        ("Starship tractor", "tractor"), ("Energy dampening", "dampener"), ("Starship deflector", "pulse"),
        ("Bio-weapon torpedo", "phage"), ("Alien organic bio-energy", "bioenergy"), ("Telepathic", "telepathy"),
        ("Transporter beam", "boarding"), ("Spaceship engines", "ram"), ("Cybernetic assimilation", "assimilate"),
        ("Huge organic alien claws", "claws"), ("Energy blast hitting", "impact_energy"),
        ("Torpedo explosion hitting", "impact_torpedo"), ("Heavy metal starship hull", "impact_metal"),
        ("Wet organic splatter", "impact_organic"), ("A starship exploding", "explosion")]
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "variants")
os.makedirs(out, exist_ok=True)
data = json.load(open(sys.argv[1]))
print("all_completed", data.get("all_completed"), "has_failures", data.get("has_failures"))
gens = sorted(data["generations"], key=lambda g: g.get("created_at_unix_ms", 0))
count = {}
for g in gens:
    name = next((n for k, n in KEYS if g["prompt"].startswith(k)), None)
    if not name or g["status"] != "completed":
        print("skip", g["id"], g["status"], g["prompt"][:30]); continue
    count[name] = count.get(name, 0) + 1
    path = os.path.join(out, f"{name}_{count[name]}.mp3")
    r = subprocess.run(["curl", "-sf", "-o", path, g.get("thumbnail_url") or g["content_url"]])
    print(("ok" if r.returncode == 0 else "FAILED"), os.path.basename(path), g.get("duration_secs"), "s")
