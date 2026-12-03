#!/usr/bin/env python3
"""Master the generated soundtrack (starnoth-ost/*.wav) into the add-on's music folder.

For each track: trim leading/trailing silence, fade out the ending, normalise
loudness (two-pass EBU R128, so dynamics are kept) and encode to Ogg Vorbis.
build.py reads TRACKS to write the in-game playlist.

Usage: python3 tools/ost.py
"""
import glob
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "starnoth-ost")
OUT = os.path.join(ROOT, "Starnoth", "music")
WORK = os.path.join(ROOT, "music-build", "ost")

# (source file prefix, output name, in-game title)
TRACKS = [
    ("Starlit_Horizon_", "sn-starlit-horizon", "Starlit Horizon"),
    ("Drift_Beyond_the_Blue_", "sn-drift-beyond-the-blue", "Drift Beyond the Blue"),
    ("Drift_Within_the_Glow_", "sn-drift-within-the-glow", "Drift Within the Glow"),
    ("Station_Under_Siege_", "sn-station-under-siege", "Station Under Siege"),
    ("Battle_Stations_2026-12-03T014528", "sn-battle-stations-a", "Battle Stations"),
    ("Battle_Stations_2026-12-03T014603", "sn-battle-stations-b", "Battle Stations (Reprise)"),
    ("Border_of_Ash_", "sn-border-of-ash", "Border of Ash"),
]

TARGET_LUFS = -20  # moderate game-music level
FADE_OUT = 6.0     # seconds


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def master(src, name):
    os.makedirs(WORK, exist_ok=True)
    trimmed = os.path.join(WORK, name + "-trim.wav")
    final = os.path.join(WORK, name + ".wav")
    ogg = os.path.join(OUT, name + ".ogg")
    # 1) trim silence at both ends (keep 0.3 s of room at the start)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
                    "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.3,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-55dB,areverse",
                    trimmed], check=True)
    dur = duration(trimmed)
    fade = f"afade=t=out:st={max(0.0, dur - FADE_OUT):.2f}:d={FADE_OUT}"
    # 2) measure loudness, then normalise linearly with the measured values (two-pass)
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", trimmed, "-af",
                           f"{fade},loudnorm=I={TARGET_LUFS}:TP=-2:LRA=18:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    ln = (f"loudnorm=I={TARGET_LUFS}:TP=-2:LRA=18:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
          "linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", trimmed, "-af", f"{fade},{ln}",
                    "-ar", "44100", final], check=True)
    # 3) encode
    os.makedirs(OUT, exist_ok=True)
    subprocess.run(["oggenc", "-Q", "-q", "4", "-o", ogg, final], check=True)
    return ogg, dur, float(m["input_i"])


def main():
    # drop the older FluidSynth renders from the add-on; their sources stay in tools/music.py
    for old in glob.glob(os.path.join(OUT, "*.ogg")):
        os.remove(old)
    for prefix, name, title in TRACKS:
        matches = sorted(glob.glob(os.path.join(SRC, prefix + "*.wav")))
        if not matches:
            print(f"missing: {prefix}*.wav")
            continue
        ogg, dur, lufs = master(matches[0], name)
        print(f"{title:28s} {dur:5.0f}s  was {lufs:5.1f} LUFS -> {TARGET_LUFS}  {os.path.basename(ogg)}")


if __name__ == "__main__":
    main()
