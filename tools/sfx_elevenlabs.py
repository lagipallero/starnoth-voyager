#!/usr/bin/env python3
"""Starnoth weapon and explosion sounds, generated with the ElevenLabs sound-effects API.

Each weapon gets one "shot" sound; a few shared "impact" sounds are mixed in for hits. A hit is the shot with
its impact layered in near the end; a miss is the shot alone, a little quieter. Ships that are destroyed use
one explosion. Interface sounds (buttons, menus, turn bell) are left to Wesnoth.

The raw ElevenLabs files are kept in sfx-source/elevenlabs/ (part of the project), so rebuilding needs no API
access. The current set was generated through the ElevenLabs plugin (Sound Effects v3, four variations each, on
the "Starnoth sound effects" canvas, see nodes.json): every variation is in variants/NAME_N.mp3 and picks.json
says which one is used (pick.py chose them by measurement; edit picks.json to swap, then run with --offline).
Sounds with no file at all are requested from the API. Use --force NAME (or --force all) to regenerate.

API key: the ELEVENLABS_API_KEY environment variable, or the file ~/.config/elevenlabs/key.

Usage: python3 tools/sfx_elevenlabs.py [--force NAME|all] [--offline]
Needs ffmpeg and oggenc (brew install ffmpeg vorbis-tools).
"""
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "sfx-source", "elevenlabs")
OUT = os.path.join(ROOT, "Starnoth", "sounds")
SR = 44100
API = "https://api.elevenlabs.io/v1/sound-generation"

STYLE = "sci-fi starship weapon sound effect, clean, no music, no voices"

# name: (prompt, duration in seconds)
SHOTS = {
    "phaser": ("Starship phaser beam firing: a bright, sustained, humming energy beam with a crackling edge", 1.2),
    "torpedo": ("Photon torpedo launch from a starship: a deep pulse thump, then a glowing projectile whooshing away", 1.2),
    "quantum": ("Quantum torpedo launch: a heavy resonant thump with a shimmering, crystalline whoosh trailing off", 1.3),
    "disruptor": ("Alien disruptor cannon: three rapid, harsh, crackling energy bolts", 1.0),
    "cutting": ("Borg cutting beam: a harsh, buzzing, grinding green energy beam slicing through metal", 1.3),
    "borg_t": ("Borg torpedo launch: a low mechanical clunk and a dull, heavy projectile whoosh", 1.2),
    "tractor": ("Starship tractor beam engaging: a deep humming beam with a rising, wavering shimmer", 1.5),
    "dampener": ("Energy dampening field: a wobbling, descending electronic tone that drains power", 1.4),
    "pulse": ("Deflector pulse: a deep, round sci-fi whomp of force", 1.0),
    "phage": ("Bio-weapon torpedo: a wet, gurgling launch with bubbling organic fluid", 1.3),
    "bioenergy": ("Alien organic bio-energy beam: a shimmering, chorused, breathing energy pulse", 1.4),
    "telepathy": ("Telepathic attack: eerie, whispering, detuned voices swelling, ghostly and alien", 1.8),
    "boarding": ("Transporter beam sparkle as a boarding team beams aboard, followed by quick metal clangs", 1.4),
    "ram": ("Spaceship engines roaring as it rams another ship", 1.0),
    "assimilate": ("Borg assimilation: mechanical whirring, clicking servos and a cybernetic hiss", 1.4),
    "claws": ("Huge organic alien claws tearing and ripping through a metal hull", 0.9),
}
IMPACTS = {
    "impact_energy": ("Energy blast hitting a starship's shields: a sharp crackling impact with a short sizzle", 1.0),
    "impact_torpedo": ("Torpedo explosion hitting a starship hull: a deep boom with debris, short tail", 1.6),
    "impact_metal": ("Heavy metal hull impact: a crunching clang with groaning metal", 1.0),
    "impact_organic": ("Wet organic splatter impact with a fizzing hiss", 0.9),
}
EXPLOSION = {"explosion": ("A starship exploding in space: a massive warp core breach boom with secondary "
                           "blasts and a long rumbling tail", 3.5)}

# weapon effect -> (shot, impact or None, seconds into the shot where the impact lands)
RECIPES = {
    "phaser": ("phaser", "impact_energy", 0.45), "torpedo": ("torpedo", "impact_torpedo", 0.5),
    "quantum": ("quantum", "impact_torpedo", 0.5), "disruptor": ("disruptor", "impact_energy", 0.4),
    "cutting": ("cutting", "impact_metal", 0.5), "borg_t": ("borg_t", "impact_torpedo", 0.5),
    "tractor": ("tractor", None, 0), "dampener": ("dampener", "impact_energy", 0.6),
    "pulse": ("pulse", "impact_energy", 0.3), "phage": ("phage", "impact_organic", 0.5),
    "bioenergy": ("bioenergy", "impact_energy", 0.55), "telepathy": ("telepathy", None, 0),
    "boarding": ("boarding", "impact_metal", 0.7), "ram": ("ram", "impact_metal", 0.45),
    "assimilate": ("assimilate", "impact_metal", 0.7), "claws": ("claws", "impact_metal", 0.2),
}
HIT_DB, MISS_DB, EXPLODE_DB = -18, -22, -17
DIE_SOUND = "sn-explode.ogg"


def sound_names(fx):
    return f"sn-{fx}.ogg", f"sn-{fx}-miss.ogg"


def available():
    """Weapon effects that have finished sounds, so build.py can use them (others keep Wesnoth's)."""
    return {fx for fx in RECIPES if all(os.path.exists(os.path.join(OUT, n)) for n in sound_names(fx))}


# ---------------------------------------------------------------------------
# ElevenLabs
# ---------------------------------------------------------------------------

def api_key():
    key = os.environ.get("ELEVENLABS_API_KEY")
    path = os.path.expanduser("~/.config/elevenlabs/key")
    if not key and os.path.exists(path):
        key = open(path).read().strip()
    if not key:
        raise SystemExit("No ElevenLabs API key: set ELEVENLABS_API_KEY or put the key in ~/.config/elevenlabs/key")
    return key


def generate(name, prompt, duration, key):
    body = json.dumps({"text": f"{prompt}. {STYLE}", "duration_seconds": duration,
                       "prompt_influence": 0.5}).encode()
    req = urllib.request.Request(API + "?output_format=mp3_44100_128", data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json",
                                          "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs refused '{name}': HTTP {e.code} {e.read()[:300].decode(errors='replace')}")
    os.makedirs(SRC, exist_ok=True)
    with open(os.path.join(SRC, name + ".mp3"), "wb") as f:
        f.write(data)
    print(f"  generated {name} ({len(data) // 1024} KB)")


# ---------------------------------------------------------------------------
# processing
# ---------------------------------------------------------------------------

PICKS = os.path.join(SRC, "picks.json")


def source(name):
    """The chosen file for a sound: the picked variation, or a single NAME.mp3 from the API."""
    picks = json.load(open(PICKS)) if os.path.exists(PICKS) else {}
    if name in picks:
        return os.path.join(SRC, "variants", f"{name}_{picks[name]}.mp3")
    return os.path.join(SRC, name + ".mp3")


def load(name):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", source(name), "-f", "s16le",
                          "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    # trim leading/trailing near-silence, short fades so nothing clicks
    loud = np.where(np.abs(x) > 0.01)[0]
    if len(loud):
        x = x[max(0, loud[0] - int(SR * 0.005)):loud[-1] + int(SR * 0.05)]
    f = min(len(x) // 4, int(SR * 0.006))
    x[:f] *= np.linspace(0, 1, f)
    tail = min(len(x) // 3, int(SR * 0.12))
    x[-tail:] *= np.linspace(1, 0, tail) ** 2
    return x


def level(x, rms_db, ceiling=0.85):
    """Scale so the audible part of the sound (not its silent tail) sits at rms_db, with a soft limiter: short,
    sharp sounds are not pushed into distortion."""
    hop = int(SR * 0.01)
    env = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same"))
    audible = x[env > 0.1 * env.max()] if env.max() > 0 else x
    x = x * 10 ** (rms_db / 20) / (np.sqrt(np.mean(audible ** 2)) + 1e-9)
    x = x * min(1.0, 1.6 * ceiling / (np.abs(x).max() + 1e-9))  # never drive the limiter more than ~4 dB
    knee = ceiling * 0.8
    over = np.abs(x) > knee
    x[over] = np.sign(x[over]) * (knee + (ceiling - knee) * np.tanh((np.abs(x[over]) - knee) / (ceiling - knee)))
    return x


def mix_at(a, b, at):
    i = int(SR * at)
    n = max(len(a), i + len(b))
    out = np.zeros(n, np.float32)
    out[:len(a)] += a
    out[i:i + len(b)] += b
    return out


def write_ogg(path, x):
    tmp = path[:-4] + ".tmp.wav"
    import wave
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["oggenc", "-Q", "-q", "4", "-o", path, tmp], check=True)
    os.remove(tmp)


def build(force=(), offline=False):
    wanted = {**SHOTS, **IMPACTS, **EXPLOSION}
    missing = [n for n in wanted if n in force or "all" in force or not os.path.exists(source(n))]
    if missing and not offline:
        key = api_key()
        print(f"Requesting {len(missing)} sound(s) from ElevenLabs...")
        for n in missing:
            generate(n, *wanted[n], key)
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    done = 0
    for fx, (shot, impact, at) in RECIPES.items():
        if not os.path.exists(source(shot)) or (impact and not os.path.exists(source(impact))):
            continue
        s = load(shot)
        hit = mix_at(level(s.copy(), -20), level(load(impact), -19), min(at, len(s) / SR)) if impact else s.copy()
        h, m = sound_names(fx)
        write_ogg(os.path.join(OUT, h), level(hit, HIT_DB))
        write_ogg(os.path.join(OUT, m), level(s, MISS_DB))
        done += 1
    if os.path.exists(source("explosion")):
        write_ogg(os.path.join(OUT, DIE_SOUND), level(load("explosion"), EXPLODE_DB))
    print(f"Wrote hit/miss sounds for {done} weapon effects and the explosion to {OUT}")


if __name__ == "__main__":
    args = sys.argv[1:]
    force = [args[i + 1] for i, a in enumerate(args) if a == "--force" and i + 1 < len(args)]
    build(force, offline="--offline" in args)
