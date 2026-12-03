#!/usr/bin/env python3
"""Starnoth soundtrack: original atmospheric orchestral pieces, written as MIDI
and rendered with FluidSynth + the MuseScore General soundfont into .ogg files.

Usage: python3 tools/music.py            # render every piece into Starnoth/music/
       python3 tools/music.py --midi     # only write the .mid files (no rendering)

Needs: fluidsynth, oggenc (vorbis-tools), ffmpeg, and soundfonts/MuseScore_General.sf2.
"""
import os
import random
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "Starnoth", "music")
BUILD = os.path.join(ROOT, "music-build")
SOUNDFONT = os.path.join(ROOT, "soundfonts", "MuseScore_General.sf2")
PPQ = 480

# General MIDI programs used by the score
P = dict(strings=48, slow_strings=49, tremolo=44, pizz=45, harp=46, timpani=47, choir=52, oohs=53,
         horn=60, brass=61, trombone=57, tuba=58, trumpet=56, flute=73, clarinet=71, oboe=68,
         bassoon=70, celesta=8, bells=14, cello=42, contrabass=43, violin=40, warm_pad=89,
         halo_pad=94, glock=9, drums=0)

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
QUAL = {
    "": (0, 4, 7), "m": (0, 3, 7), "5": (0, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11),
    "m7": (0, 3, 7, 10), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "add9": (0, 4, 7, 14),
    "madd9": (0, 3, 7, 14), "m9": (0, 3, 7, 10, 14), "maj9": (0, 4, 7, 11, 14),
    "maj7#11": (0, 4, 7, 11, 18), "dim": (0, 3, 6), "m7b5": (0, 3, 6, 10), "aug": (0, 4, 8),
    "7sus4": (0, 5, 7, 10), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9),
}


def pitch(name):
    """'C#4' -> 61 (C4 = 60)."""
    n = NOTE[name[0]]
    i = 1
    while i < len(name) and name[i] in "#b":
        n += 1 if name[i] == "#" else -1
        i += 1
    return n + 12 * (int(name[i:]) + 1)


def chord(sym):
    """'F#m7' / 'D/F#' -> (root pitch class, intervals, bass pitch class)."""
    bass = None
    if "/" in sym:
        sym, b = sym.split("/")
        bass = pitch(b + "0") % 12
    i = 1
    while i < len(sym) and sym[i] in "#b":
        i += 1
    root = pitch(sym[:i] + "0") % 12
    ivs = QUAL[sym[i:]]
    return root, ivs, root if bass is None else bass


def chord_pcs(sym):
    root, ivs, _ = chord(sym)
    return sorted({(root + iv) % 12 for iv in ivs})


# ---------------------------------------------------------------------------
# Score
# ---------------------------------------------------------------------------

class Track:
    def __init__(self, name, program, channel, volume=100, pan=64, reverb=100, chorus=20):
        self.name, self.program, self.channel = name, program, channel
        self.volume, self.pan, self.reverb, self.chorus = volume, pan, reverb, chorus
        self.notes = []   # (start_beat, dur_beats, pitch, velocity)
        self.expr = []    # (beat, value) expression curve points


class Score:
    def __init__(self, title, tempo, seed=1):
        self.title, self.tempo = title, tempo
        self.tracks = []
        self.rnd = random.Random(seed)
        self.tempo_changes = []

    def track(self, name, program, **kw):
        ch = len([t for t in self.tracks])
        if ch >= 9:
            ch += 1  # skip the GM percussion channel
        t = Track(name, P[program], kw.pop("channel", ch), **kw)
        self.tracks.append(t)
        return t

    def note(self, t, start, dur, p, vel, human=True):
        if isinstance(p, str):
            p = pitch(p)
        if human:
            start += self.rnd.uniform(-0.015, 0.015)
            vel += self.rnd.randint(-4, 4)
        t.notes.append((max(0.0, start), dur, p, max(1, min(127, int(vel)))))

    def swell(self, t, points):
        t.expr.extend(points)

    # ---- writing helpers ----
    def melody(self, t, start, text, vel=80, transpose=0, legato=1.02):
        """'D4:2 A4:2 r:1 B4:1.5' -> notes; returns the end beat."""
        b = start
        for tok in text.split():
            name, dur = tok.split(":")
            dur = float(dur)
            if name != "r":
                v = vel
                if name.endswith("!"):
                    name, v = name[:-1], vel + 14
                self.note(t, b, dur * legato, pitch(name) + transpose, v)
            b += dur
        return b

    def pad(self, t, start, chords, beats, low, high, voices=4, vel=60, overlap=0.15):
        """Sustained, smoothly voice-led chords: one chord per `beats` beats."""
        prev = None
        b = start
        for sym in chords:
            pcs = chord_pcs(sym)
            cands = [p for p in range(low, high + 1) if p % 12 in pcs]
            if prev is None:
                step = max(1, len(cands) // voices)
                voicing = cands[::step][:voices]
            else:
                voicing, used = [], set()
                for v in prev:
                    best = min((c for c in cands if c not in used), key=lambda c: abs(c - v))
                    voicing.append(best)
                    used.add(best)
                # make sure every chord tone appears if there is room
                missing = [pc for pc in pcs if pc not in {v % 12 for v in voicing}]
                for pc in missing:
                    dup = [v for v in voicing if [w % 12 for w in voicing].count(v % 12) > 1]
                    if not dup:
                        break
                    v = dup[0]
                    opts = [c for c in cands if c % 12 == pc]
                    if opts:
                        voicing[voicing.index(v)] = min(opts, key=lambda c: abs(c - v))
            for p in voicing:
                self.note(t, b, beats + overlap, p, vel)
            prev = sorted(voicing)
            b += beats
        return b

    def bass(self, t, start, chords, beats, octave=2, vel=70, pattern=None):
        b = start
        for sym in chords:
            _, _, bpc = chord(sym)
            p = bpc + 12 * (octave + 1)
            if pattern is None:
                self.note(t, b, beats + 0.1, p, vel)
            else:
                for off, dur, dv in pattern:
                    if off < beats:
                        self.note(t, b + off, dur, p, vel + dv)
            b += beats
        return b

    def arpeggio(self, t, start, chords, beats, low, rate=0.5, shape=(0, 1, 2, 3, 2, 1), vel=55, span=2,
                 ring=1.5):
        b = start
        for sym in chords:
            pcs = chord_pcs(sym)
            tones = [p for p in range(low, low + 12 * span + 1) if p % 12 in pcs]
            k = 0
            x = 0.0
            while x < beats - 1e-6:
                p = tones[shape[k % len(shape)] % len(tones)]
                self.note(t, b + x, rate * ring, p, vel + (6 if k % len(shape) == 0 else 0))
                x += rate
                k += 1
            b += beats
        return b

    def roll(self, t, start, beats, p, v0, v1, rate=0.125):
        """Timpani/cymbal roll with a crescendo."""
        n = int(beats / rate)
        for i in range(n):
            self.note(t, start + i * rate, rate * 1.5, p, v0 + (v1 - v0) * i / max(1, n - 1), human=False)

    # ---- MIDI output ----
    def write_midi(self, path):
        def vlq(n):
            out = [n & 0x7F]
            n >>= 7
            while n:
                out.append((n & 0x7F) | 0x80)
                n >>= 7
            return bytes(reversed(out))

        def chunk(events):
            events.sort(key=lambda e: (e[0], e[1]))
            data, last = b"", 0
            for tick, _, raw in events:
                data += vlq(tick - last) + raw
                last = tick
            data += vlq(0) + b"\xff\x2f\x00"
            return b"MTrk" + struct.pack(">I", len(data)) + data

        tick = lambda beat: int(round(beat * PPQ))  # noqa: E731
        tracks = []
        meta = [(0, 0, b"\xff\x03" + vlq(len(self.title)) + self.title.encode())]
        for beat, bpm in [(0, self.tempo)] + self.tempo_changes:
            us = int(60_000_000 / bpm)
            meta.append((tick(beat), 1, b"\xff\x51\x03" + us.to_bytes(3, "big")))
        tracks.append(chunk(meta))
        for t in self.tracks:
            ch = t.channel
            ev = [(0, 0, bytes([0xC0 | ch, t.program])),
                  (0, 0, bytes([0xB0 | ch, 7, t.volume])),
                  (0, 0, bytes([0xB0 | ch, 10, t.pan])),
                  (0, 0, bytes([0xB0 | ch, 91, t.reverb])),
                  (0, 0, bytes([0xB0 | ch, 93, t.chorus]))]
            pts = sorted(t.expr) or [(0, 110)]
            # expression curve, interpolated every 1/4 beat
            for (b0, v0), (b1, v1) in zip(pts, pts[1:] + [pts[-1]]):
                steps = max(1, int((b1 - b0) * 4))
                for i in range(steps):
                    b = b0 + (b1 - b0) * i / steps
                    v = int(v0 + (v1 - v0) * i / steps)
                    ev.append((tick(b), 1, bytes([0xB0 | ch, 11, max(0, min(127, v))])))
            for start, dur, p, vel in t.notes:
                if not 0 <= p <= 127:
                    continue
                ev.append((tick(start), 3, bytes([0x90 | ch, p, vel])))
                ev.append((tick(start + dur), 2, bytes([0x80 | ch, p, 0])))
            tracks.append(chunk(ev))
        with open(path, "wb") as f:
            f.write(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), PPQ) + b"".join(tracks))


# ---------------------------------------------------------------------------
# The pieces (all original material)
# ---------------------------------------------------------------------------

def main_theme():
    """'Starnoth' — the main theme: from a shimmering void to a full orchestral statement and back."""
    s = Score("Starnoth", 66, seed=11)
    pad = s.track("strings", "slow_strings", volume=100, pan=64)
    vlns = s.track("violins", "strings", volume=92, pan=40)
    choir = s.track("choir", "oohs", volume=78, pan=80)
    halo = s.track("halo", "halo_pad", volume=62, pan=64)
    cel = s.track("celesta", "celesta", volume=72, pan=90)
    harp = s.track("harp", "harp", volume=82, pan=30)
    horn = s.track("horn", "horn", volume=104, pan=56)
    brass = s.track("brass", "brass", volume=90, pan=70)
    trb = s.track("trombones", "trombone", volume=82, pan=80)
    flute = s.track("flute", "flute", volume=84, pan=48)
    cb = s.track("basses", "contrabass", volume=82, pan=60)
    timp = s.track("timpani", "timpani", volume=94, pan=64)

    intro = ["Dadd9", "Dadd9", "Bm7", "Bm7", "Gmaj7", "Gmaj7", "A7sus4", "A"]
    a = ["D", "A/C#", "Bm", "G", "Em7", "A7sus4", "D", "Dadd9",
         "G", "D/F#", "Em7", "Bm", "Gmaj7", "A", "Bm7", "A7sus4"]
    climax = ["Bm", "G", "D", "A", "G", "A", "Dadd9", "Dadd9"]
    outro = ["Gmaj7", "Gmaj7", "Dadd9", "Dadd9", "Bm7", "Gmaj7", "Dadd9", "Dadd9"]
    form = intro + a + climax + outro
    bars = len(form)
    # strings & pads throughout
    s.pad(pad, 0, form, 4, 50, 74, voices=4, vel=62)
    s.pad(halo, 0, form, 4, 62, 79, voices=3, vel=48)
    s.bass(cb, 0, form, 4, octave=2, vel=72)
    # choir enters with the theme, opens up at the climax
    s.pad(choir, 32, a + climax, 4, 60, 76, voices=3, vel=58)
    # celesta and harp shimmer
    s.arpeggio(cel, 0, intro, 4, 74, rate=0.5, shape=(0, 2, 4, 3, 5, 2, 4, 1), vel=46, span=2, ring=3)
    s.arpeggio(harp, 16, intro[4:] + a, 4, 50, rate=0.5, shape=(0, 1, 2, 3, 4, 3, 2, 1), vel=52, span=2)
    s.arpeggio(cel, 32 + 64 + 32, outro, 4, 74, rate=0.5, shape=(0, 2, 4, 3, 5, 2, 4, 1), vel=42, span=2,
               ring=3)
    # the theme on solo horn
    theme1 = "D4:2 A4:2 B4:1.5 A4:0.5 F#4:2 G4:1 A4:1 E5:2 D5:4 r:4 "
    theme2 = "B4:2 A4:1 G4:1 F#4:3 E4:1 G4:2 F#4:1 E4:1 D4:4 r:4 "
    theme3 = "G4:2 A4:2 B4:2 D5:2 E5:3 D5:1 B4:2 A4:2 F#4:2 G4:1 A4:1 B4:4 A4:4 r:4"
    s.melody(horn, 32, theme1 + theme2 + theme3, vel=76)
    # counter-line in violins during the second half of A
    s.melody(vlns, 64, "D5:4 C#5:4 B4:4 F#5:4 E5:2 D5:2 C#5:4 D5:4 E5:4", vel=56)
    # climax: theme in brass an octave up, trombone chords, timpani rolls
    c0 = 32 + 64
    s.melody(brass, c0, "B4:2 F#5:2 G5:1.5 F#5:0.5 D5:2 G5:1 A5:1 B5:2 A5:4 "
                        "G5:2 F#5:1 E5:1 F#5:4 A5!:4 D5:8", vel=88)
    s.pad(trb, c0, climax, 4, 43, 60, voices=3, vel=72)
    s.pad(vlns, c0, climax, 4, 67, 86, voices=3, vel=74)
    s.roll(timp, c0 - 2, 2, pitch("A2"), 40, 95)
    s.note(timp, c0, 2, pitch("D2"), 110)
    s.roll(timp, c0 + 14, 2, pitch("A2"), 50, 100)
    s.note(timp, c0 + 16, 2, pitch("A2"), 105)
    s.roll(timp, c0 + 22, 2, pitch("A2"), 50, 105)
    s.note(timp, c0 + 24, 4, pitch("D2"), 115)
    # outro: flute remembers the motif
    o0 = c0 + 32
    s.melody(flute, o0 + 4, "D5:2 A5:2 B5:1.5 A5:0.5 F#5:4 r:2 E5:2 D5:8", vel=62)
    # dynamics
    end = bars * 4
    s.swell(pad, [(0, 40), (16, 80), (32, 92), (c0, 118), (o0, 100), (end - 8, 70), (end, 30)])
    s.swell(halo, [(0, 60), (c0, 100), (end, 40)])
    s.swell(choir, [(32, 50), (c0, 115), (o0, 70), (end, 20)])
    s.swell(cel, [(0, 90), (32, 70), (o0, 90), (end, 50)])
    s.swell(harp, [(16, 70), (c0, 100)])
    s.swell(horn, [(32, 95), (96, 110)])
    s.swell(brass, [(c0, 80), (c0 + 16, 120), (o0, 100)])
    s.swell(trb, [(c0, 60), (c0 + 24, 115), (o0, 80)])
    s.swell(vlns, [(64, 70), (c0, 105), (o0, 60)])
    s.swell(cb, [(0, 70), (c0, 115), (end, 40)])
    s.swell(flute, [(o0, 90)])
    return s


def deep_space():
    """'Deep Space' — slow exploration: harp, warm pads, a lyrical flute and a cello counter-melody."""
    s = Score("Deep Space", 56, seed=22)
    pad = s.track("strings", "slow_strings", volume=96, pan=64)
    warm = s.track("warm", "warm_pad", volume=70, pan=64)
    harp = s.track("harp", "harp", volume=86, pan=36)
    flute = s.track("flute", "flute", volume=88, pan=50)
    cello = s.track("cello", "cello", volume=90, pan=82)
    horn = s.track("horn", "horn", volume=86, pan=70)
    clar = s.track("clarinet", "clarinet", volume=80, pan=40)
    cb = s.track("basses", "contrabass", volume=72, pan=60)
    choir = s.track("choir", "oohs", volume=66, pan=90)
    cel = s.track("celesta", "celesta", volume=60, pan=96)

    prog = ["Gmaj7", "Cmaj7#11", "Em9", "Cmaj7#11", "Am7", "D7sus4", "Gmaj7", "Gmaj7",
            "Ebmaj7", "Fadd9", "Gadd9", "Em7", "Cmaj7#11", "Am7", "D7sus4", "D"]
    form = prog + prog + ["Cmaj7#11", "Cmaj7#11", "Gmaj7", "Gmaj7"]
    s.pad(pad, 0, form, 4, 48, 72, voices=4, vel=58)
    s.pad(warm, 0, form, 4, 55, 76, voices=3, vel=50)
    s.bass(cb, 0, form, 4, octave=2, vel=64)
    s.arpeggio(harp, 0, form, 4, 50, rate=0.5, shape=(0, 2, 4, 5, 4, 2, 3, 1), vel=50, span=2, ring=2.5)
    # flute melody (first pass), cello answers (second pass)
    s.melody(flute, 8, "B5:3 A5:0.5 G5:0.5 E5:4 r:4 D5:1 E5:1 G5:2 A5:6 r:2 B5:2 C6:1 B5:1 "
                       "G5:4 r:4 F#5:3 E5:1 D5:4 r:4", vel=64)
    s.melody(clar, 32, "Bb4:2 C5:2 D5:4 G4:4 r:4 E4:2 F#4:2 G4:2 A4:2 F#4:8", vel=58)
    s.melody(cello, 64, "G3:4 D4:2 E4:2 B3:6 r:2 C4:2 E4:2 A4:4 G4:2 F#4:2 D4:8 "
                        "Eb4:4 F4:4 G4:4 B3:4 C4:4 E4:2 F#4:2 D4:8", vel=68)
    s.melody(horn, 96, "D4:4 G4:4 E4:2 D4:2 B3:4 A3:4 B3:8", vel=60)
    s.melody(flute, 96 + 16, "G5:4 A5:2 B5:2 D6:8 B5:4 G5:12", vel=56)
    s.pad(choir, 64, prog, 4, 60, 76, voices=3, vel=50)
    s.arpeggio(cel, 128, ["Cmaj7#11", "Cmaj7#11", "Gmaj7", "Gmaj7"], 4, 79, rate=1, shape=(0, 3, 1, 4, 2),
               vel=40, span=1, ring=3)
    end = len(form) * 4
    s.swell(pad, [(0, 50), (32, 85), (64, 100), (112, 105), (end - 8, 70), (end, 30)])
    s.swell(warm, [(0, 70), (end, 50)])
    s.swell(harp, [(0, 85), (end, 60)])
    s.swell(choir, [(64, 40), (80, 90), (96, 60)])
    s.swell(cb, [(0, 60), (64, 95), (end, 40)])
    return s


def nebula_drift():
    """'Nebula Drift' — floating, lydian colours: tremolo strings, celesta, choir and distant bells."""
    s = Score("Nebula Drift", 50, seed=33)
    trem = s.track("tremolo", "tremolo", volume=78, pan=64)
    pad = s.track("strings", "slow_strings", volume=90, pan=60)
    halo = s.track("halo", "halo_pad", volume=78, pan=64)
    choir = s.track("choir", "oohs", volume=74, pan=84)
    cel = s.track("celesta", "celesta", volume=70, pan=96)
    bells = s.track("bells", "bells", volume=58, pan=30)
    clar = s.track("clarinet", "clarinet", volume=84, pan=44)
    oboe = s.track("oboe", "oboe", volume=76, pan=74)
    harp = s.track("harp", "harp", volume=74, pan=24)
    cb = s.track("basses", "contrabass", volume=66, pan=60)

    prog = ["Ebmaj7#11", "Ebmaj7#11", "Dmaj7#11", "Dmaj7#11", "Cmaj7#11", "Bbadd9", "Abmaj7", "Bb7sus4",
            "Ebmaj7#11", "Gm7", "Cm9", "Abmaj7", "Fm9", "Dbmaj7", "Ebadd9", "Ebadd9"]
    form = prog + prog
    s.pad(pad, 0, form, 4, 48, 70, voices=4, vel=52)
    s.pad(halo, 0, form, 4, 60, 80, voices=4, vel=50)
    s.pad(trem, 16, form[4:], 4, 72, 88, voices=3, vel=40)
    s.bass(cb, 0, form, 4, octave=2, vel=58)
    s.arpeggio(cel, 0, form, 4, 72, rate=0.75, shape=(4, 2, 0, 3, 1, 5, 2), vel=40, span=2, ring=4)
    s.arpeggio(harp, 32, form[8:24], 4, 55, rate=1, shape=(0, 2, 4, 1, 3), vel=46, span=2, ring=3)
    for b in (0, 22, 48, 70, 96, 118):
        s.note(bells, b, 6, pitch("Bb5") if b % 44 else pitch("Eb5"), 52)
    s.melody(clar, 16, "G4:3 A4:1 Bb4:4 r:4 D5:2 C5:2 A4:8 r:4 G4:2 F4:2 Eb4:4 D4:4 Eb4:8", vel=60)
    s.melody(oboe, 64, "Bb5:4 A5:2 G5:2 D5:8 r:4 Eb5:2 F5:2 G5:4 C5:4 Bb4:8 r:8 Ab4:4 Bb4:4 G4:8", vel=56)
    s.pad(choir, 48, form[12:28], 4, 62, 79, voices=3, vel=48)
    end = len(form) * 4
    s.swell(pad, [(0, 40), (24, 80), (64, 95), (96, 90), (end - 8, 60), (end, 20)])
    s.swell(halo, [(0, 80), (end, 40)])
    s.swell(trem, [(16, 30), (48, 80), (80, 60), (end, 20)])
    s.swell(choir, [(48, 30), (72, 90), (end - 16, 70), (end, 10)])
    s.swell(cel, [(0, 90), (end, 50)])
    return s


def red_alert():
    """'Red Alert' — tension for battle: pulsing low strings, horn calls, timpani and a rising dissonance."""
    s = Score("Red Alert", 84, seed=44)
    low = s.track("low strings", "strings", volume=104, pan=60)
    cb = s.track("basses", "contrabass", volume=86, pan=64)
    trem = s.track("tremolo", "tremolo", volume=84, pan=50)
    pad = s.track("strings", "slow_strings", volume=90, pan=70)
    horn = s.track("horns", "horn", volume=104, pan=56)
    trb = s.track("trombones", "trombone", volume=92, pan=80)
    tuba = s.track("tuba", "tuba", volume=84, pan=64)
    timp = s.track("timpani", "timpani", volume=100, pan=64)
    choir = s.track("choir", "choir", volume=76, pan=84)
    halo = s.track("halo", "halo_pad", volume=66, pan=64)
    perc = s.track("perc", "drums", channel=9, volume=92, pan=64)

    a = ["Dm", "Dm", "Bb", "Bb", "Gm", "Gm", "A7sus4", "A"]
    b = ["Dm", "Bb", "Gm", "A", "Dm", "Eb", "Bb", "A"]
    c = ["Gm", "Eb", "Bb", "F", "Gm", "Eb", "A7sus4", "A"]
    form = a + a + b + c + b + a
    pulse = [(x * 0.5, 0.45, (10 if x % 4 == 0 else 0) - (6 if x % 2 else 0)) for x in range(8)]
    # pulsing low strings and basses throughout (the heartbeat of the ship)
    s.bass(low, 0, form, 4, octave=2, vel=74, pattern=pulse)
    s.bass(cb, 0, form, 4, octave=2, vel=70, pattern=[(0, 1.9, 6), (2, 1.9, 0)])
    s.pad(pad, 0, form, 4, 50, 72, voices=4, vel=58)
    s.pad(halo, 0, form, 4, 62, 80, voices=3, vel=46)
    # high tremolo pedal that tightens into a dissonance
    s.note(trem, 16, 32, pitch("A5"), 46)
    s.note(trem, 16, 32, pitch("D6"), 40)
    s.note(trem, 64, 32, pitch("Bb5"), 52)
    s.note(trem, 64, 32, pitch("A5"), 50)
    s.note(trem, 160, 32, pitch("A5"), 56)
    s.note(trem, 160, 32, pitch("Bb5"), 50)
    # horn calls
    call = "D4:1 A4:3 r:4 G4:1 Bb4:1 A4:6 r:4 "
    s.melody(horn, 32, call + call.replace("A4:6", "E5:6"), vel=82)
    s.melody(horn, 64, "D5:2 C#5:2 D5:4 F5:4 E5:4 D5:2 Bb4:2 G4:4 A4:8", vel=88)
    s.melody(horn, 96, "G4:2 Bb4:2 D5:4 Eb5:4 D5:4 Bb4:2 C5:2 D5:4 C#5:4 A4:4 "
                       "G4:2 Bb4:2 D5:4 Eb5:4 G5:4 F5:2 E5:2 E5:4 A4:4", vel=96)
    # trombone/tuba chords on the big sections
    s.pad(trb, 64, b + c + b, 4, 43, 62, voices=3, vel=70)
    s.bass(tuba, 64, b + c + b, 4, octave=2, vel=72)
    s.pad(choir, 96, c, 4, 60, 76, voices=3, vel=60)
    # timpani hits and rolls at phrase ends, cymbal swells into each section
    for sec in range(0, len(form) * 4, 32):
        s.roll(timp, sec + 28, 4, pitch("A2"), 35, 100)
        s.note(timp, sec + 32, 2, pitch("D2"), 112)
        s.roll(perc, sec + 29, 3, 49, 25, 85, rate=0.125)  # crash cymbal swell
    for x in range(64, 192, 8):
        s.note(timp, x + 6, 0.5, pitch("D2"), 70)
        s.note(timp, x + 6.5, 0.5, pitch("D2"), 80)
    end = len(form) * 4
    s.swell(low, [(0, 70), (32, 85), (64, 100), (128, 112), (160, 95), (end - 4, 80), (end, 40)])
    s.swell(cb, [(0, 75), (64, 105), (end, 50)])
    s.swell(pad, [(0, 50), (64, 90), (96, 110), (end, 40)])
    s.swell(trem, [(16, 40), (48, 90), (64, 60), (96, 100), (160, 60), (end, 100)])
    s.swell(horn, [(32, 90), (96, 118)])
    s.swell(trb, [(64, 70), (96, 115), (160, 90)])
    s.swell(choir, [(96, 40), (124, 110)])
    return s


def neutral_zone():
    """'The Neutral Zone' — a dark, watchful brass chorale over low drones and distant voices."""
    s = Score("The Neutral Zone", 58, seed=55)
    pad = s.track("strings", "slow_strings", volume=96, pan=62)
    halo = s.track("halo", "halo_pad", volume=70, pan=64)
    choir = s.track("choir", "choir", volume=74, pan=84)
    horn = s.track("horns", "horn", volume=92, pan=56)
    trb = s.track("trombones", "trombone", volume=90, pan=78)
    tuba = s.track("tuba", "tuba", volume=84, pan=64)
    cello = s.track("cello", "cello", volume=88, pan=40)
    cb = s.track("basses", "contrabass", volume=78, pan=60)
    timp = s.track("timpani", "timpani", volume=88, pan=64)
    harp = s.track("harp", "harp", volume=70, pan=24)
    bells = s.track("bells", "bells", volume=54, pan=96)

    a = ["Cm", "Cm", "Abmaj7", "Abmaj7", "Fm", "Fm", "G7sus4", "G"]
    b = ["Cm", "Ab", "Eb", "Bb", "Fm", "Db", "G7sus4", "G"]
    c = ["Abmaj7", "Fm9", "Cm", "Cm", "Abmaj7", "Fm9", "G7sus4", "Cm"]
    form = a + b + b + c
    s.pad(pad, 0, form, 4, 43, 67, voices=4, vel=58)
    s.pad(halo, 0, form, 4, 55, 74, voices=3, vel=46)
    s.bass(cb, 0, form, 4, octave=2, vel=66)
    s.arpeggio(harp, 0, a, 4, 48, rate=1, shape=(0, 2, 1, 3), vel=44, span=2, ring=3)
    s.melody(cello, 16, "C4:4 Eb4:2 D4:2 C4:8 r:4 G3:2 Ab3:2 Bb3:4 C4:4 G3:8", vel=62)
    # brass chorale
    s.pad(trb, 32, b + b, 4, 43, 62, voices=3, vel=66)
    s.bass(tuba, 32, b + b, 4, octave=2, vel=66)
    s.melody(horn, 32, "G4:4 Ab4:4 G4:4 F4:4 Ab4:4 F4:4 D4:8 "
                       "G4:2 Ab4:2 Bb4:4 Bb4:4 D5:4 C5:4 Ab4:4 B4:8", vel=74)
    s.pad(choir, 64, b + c, 4, 55, 72, voices=3, vel=54)
    s.melody(cello, 96, "Eb4:4 F4:4 G4:8 Ab4:4 F4:4 D4:4 B3:4 C4:8 r:8", vel=60)
    for x in (0, 30, 62, 94, 124):
        s.note(bells, x, 6, pitch("G5") if x % 60 else pitch("C5"), 46)
    s.roll(timp, 60, 4, pitch("G2"), 30, 90)
    s.note(timp, 64, 3, pitch("C2"), 100)
    s.roll(timp, 92, 4, pitch("G2"), 30, 80)
    s.note(timp, 96, 3, pitch("C2"), 90)
    end = len(form) * 4
    s.swell(pad, [(0, 45), (32, 85), (64, 100), (96, 85), (end - 6, 60), (end, 20)])
    s.swell(halo, [(0, 70), (end, 40)])
    s.swell(trb, [(32, 60), (64, 105), (96, 70)])
    s.swell(horn, [(32, 80), (56, 110), (96, 80)])
    s.swell(choir, [(64, 40), (90, 100), (end, 30)])
    s.swell(cb, [(0, 60), (64, 100), (end, 40)])
    return s


PIECES = {
    "sn-starnoth-theme": main_theme,
    "sn-deep-space": deep_space,
    "sn-nebula-drift": nebula_drift,
    "sn-red-alert": red_alert,
    "sn-neutral-zone": neutral_zone,
}


def render(name, score):
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    mid = os.path.join(BUILD, name + ".mid")
    raw = os.path.join(BUILD, name + "-raw.wav")
    norm = os.path.join(BUILD, name + ".wav")
    ogg = os.path.join(OUT, name + ".ogg")
    score.write_midi(mid)
    if "--midi" in sys.argv:
        return mid
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "44100",
                    "-o", "synth.reverb.room-size=0.92", "-o", "synth.reverb.damp=0.25",
                    "-o", "synth.reverb.width=1.0", "-o", "synth.reverb.level=0.85",
                    "-o", "synth.chorus.active=1", "-o", "synth.polyphony=512",
                    "-F", raw, SOUNDFONT, mid], check=True)
    # gentle mastering: trim silence at the start, fade the tail, normalise loudness for game music
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-60dB,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-65dB,areverse,"
                    "highpass=f=32,equalizer=f=75:t=q:w=1.2:g=-4,equalizer=f=3500:t=q:w=1.5:g=1.5,"
                    "loudnorm=I=-20:TP=-2:LRA=14",
                    "-ar", "44100", norm], check=True)
    subprocess.run(["oggenc", "-Q", "-q", "5", "-o", ogg, norm], check=True)
    return ogg


def main():
    if "--midi" not in sys.argv and not os.path.exists(SOUNDFONT):
        sys.exit(f"Soundfont missing: {SOUNDFONT}")
    for name, fn in PIECES.items():
        path = render(name, fn())
        print("wrote", path)


if __name__ == "__main__":
    main()
