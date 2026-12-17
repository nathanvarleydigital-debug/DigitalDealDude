#!/usr/bin/env python3
"""Build original audio loops and ready-to-upload, self-contained product ZIPs."""

from __future__ import annotations

import array
import csv
import math
import random
import wave
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
DOWNLOADS = ROOT / "downloads"
SAMPLE_RATE = 22050
BARS = 4
BEATS_PER_BAR = 4
MAX_PEAK = 0.86

LOOPS = [
    {
        "slug": "soft-current-92bpm-Am",
        "bpm": 92,
        "root": 45,
        "chords": [[0, 3, 7, 10], [5, 9, 0, 4], [0, 4, 7, 11], [7, 11, 2, 4]],
        "style": "soft",
        "seed": 4092,
    },
    {
        "slug": "paper-drum-96bpm-Dm",
        "bpm": 96,
        "root": 50,
        "chords": [[0, 3, 7, 10], [8, 0, 3, 7], [3, 7, 10, 2], [10, 2, 5, 9]],
        "style": "paper",
        "seed": 4196,
    },
    {
        "slug": "slow-spark-88bpm-C",
        "bpm": 88,
        "root": 48,
        "chords": [[0, 4, 7, 11], [9, 0, 4, 7], [5, 9, 0, 4], [7, 11, 2, 5]],
        "style": "spark",
        "seed": 4288,
    },
    {
        "slug": "green-room-100bpm-G",
        "bpm": 100,
        "root": 55,
        "chords": [[0, 4, 7, 11], [5, 9, 0, 4], [7, 11, 2, 5], [2, 6, 9, 0]],
        "style": "room",
        "seed": 4300,
    },
    {
        "slug": "late-light-84bpm-Em",
        "bpm": 84,
        "root": 52,
        "chords": [[0, 3, 7, 10], [8, 0, 3, 7], [3, 7, 10, 2], [10, 2, 5, 9]],
        "style": "late",
        "seed": 4484,
    },
]


def midi_hz(note: int) -> float:
    return 440.0 * (2 ** ((note - 69) / 12))


def add_note(buf: list[float], start: float, duration: float, frequency: float,
             amplitude: float, voice: str = "soft", pan: float = 0.0) -> None:
    first = max(0, round(start * SAMPLE_RATE))
    count = min(round(duration * SAMPLE_RATE), len(buf) // 2 - first)
    if count <= 0:
        return
    phase = random.random() * math.tau
    attack = min(0.055, duration * 0.22)
    decay = min(0.28, duration * 0.36)
    sustain = 0.68 if voice == "pad" else 0.42
    left_gain = math.sqrt((1.0 - pan) / 2.0) * 1.414
    right_gain = math.sqrt((1.0 + pan) / 2.0) * 1.414

    for offset in range(count):
        t = offset / SAMPLE_RATE
        if t < attack:
            envelope = t / max(attack, 1e-5)
        elif t < attack + decay:
            envelope = 1.0 - (1.0 - sustain) * ((t - attack) / max(decay, 1e-5))
        else:
            remaining = duration - t
            release = min(0.28, duration * 0.25)
            envelope = sustain * min(1.0, max(0.0, remaining / max(release, 1e-5)))
        vibrato = 1.0 + (0.0015 * math.sin(math.tau * 4.7 * t) if voice == "pad" else 0.0)
        fundamental = math.sin(math.tau * frequency * vibrato * t + phase)
        if voice == "pluck":
            sample = fundamental * 0.72 + math.sin(math.tau * frequency * 2.01 * t + phase) * 0.2
        elif voice == "bass":
            sample = fundamental * 0.83 + math.sin(math.tau * frequency * 0.5 * t + phase) * 0.17
        else:
            sample = fundamental * 0.72 + math.sin(math.tau * frequency * 2.0 * t + phase) * 0.18
            sample += math.sin(math.tau * frequency * 3.0 * t + phase) * 0.06
        value = sample * envelope * amplitude
        index = (first + offset) * 2
        buf[index] += value * left_gain
        buf[index + 1] += value * right_gain


def add_kick(buf: list[float], start: float, strength: float = 0.45) -> None:
    first = round(start * SAMPLE_RATE)
    count = min(round(0.25 * SAMPLE_RATE), len(buf) // 2 - first)
    for offset in range(count):
        t = offset / SAMPLE_RATE
        env = math.exp(-t * 18)
        freq = 83 - 34 * min(1.0, t / 0.18)
        value = math.sin(math.tau * freq * t) * env * strength
        index = (first + offset) * 2
        buf[index] += value * 0.71
        buf[index + 1] += value * 0.71


def add_noise_hit(buf: list[float], start: float, duration: float,
                  amplitude: float, seed: int, tone: float = 0.0) -> None:
    rng = random.Random(seed)
    first = round(start * SAMPLE_RATE)
    count = min(round(duration * SAMPLE_RATE), len(buf) // 2 - first)
    previous = 0.0
    for offset in range(count):
        t = offset / SAMPLE_RATE
        raw = rng.uniform(-1.0, 1.0)
        filtered = (raw - previous) if tone < 0 else (raw + previous * tone)
        previous = raw
        env = math.exp(-t * (13 if duration > 0.1 else 40))
        value = filtered * env * amplitude
        index = (first + offset) * 2
        buf[index] += value * 0.68
        buf[index + 1] += value * 0.68


def make_loop(loop: dict) -> Path:
    random.seed(loop["seed"])
    beat = 60.0 / loop["bpm"]
    total = beat * BEATS_PER_BAR * BARS
    frames = round(total * SAMPLE_RATE)
    audio = [0.0] * (frames * 2)
    root = loop["root"]
    style = loop["style"]

    pad_amp = 0.09 if style in {"soft", "late"} else 0.065
    for bar, chord in enumerate(loop["chords"]):
        start = bar * BEATS_PER_BAR * beat
        duration = BEATS_PER_BAR * beat - 0.02
        for voice_index, interval in enumerate(chord):
            octave = 0 if voice_index < 3 else 1
            midi = root + interval + octave * 12
            pan = [-0.48, -0.16, 0.23, 0.51][voice_index]
            add_note(audio, start, duration, midi_hz(midi), pad_amp, "pad", pan)
        bass_note = root - 12 + chord[0]
        for position in (0, 2):
            add_note(audio, start + position * beat, beat * 0.72,
                     midi_hz(bass_note), 0.12, "bass", -0.04)

    # A quiet, syncopated upper motif makes each loop distinct while leaving room for voice.
    motif = [7, 10, 12, 10, 14, 12, 10, 7] if style != "spark" else [12, 7, 16, 12, 14, 7, 12, 16]
    for step, interval in enumerate(motif):
        start = step * beat * 0.5 + (beat * 0.25 if style == "paper" and step % 2 else 0)
        if start > total - 0.25:
            continue
        note = root + interval + 12
        add_note(audio, start, beat * (0.28 if style == "paper" else 0.42),
                 midi_hz(note), 0.042, "pluck", -0.28 if step % 2 else 0.28)

    for beat_index in range(BARS * BEATS_PER_BAR):
        start = beat_index * beat
        bar_beat = beat_index % BEATS_PER_BAR
        if style in {"soft", "late"}:
            if bar_beat in (0, 2):
                add_kick(audio, start, 0.34 if style == "late" else 0.38)
            if bar_beat in (1, 3):
                add_noise_hit(audio, start, 0.12, 0.055, loop["seed"] + beat_index, 0.22)
        else:
            if bar_beat in (0, 2):
                add_kick(audio, start, 0.48 if style == "room" else 0.41)
            if bar_beat in (1, 3):
                add_noise_hit(audio, start, 0.16, 0.11, loop["seed"] + beat_index, 0.1)
            if style == "paper":
                add_noise_hit(audio, start + beat * 0.5, 0.045, 0.026, loop["seed"] + beat_index + 88, -0.4)

    # Consistent light high-frequency ticks, intentionally quiet under speech.
    for eighth in range(BARS * BEATS_PER_BAR * 2):
        start = eighth * beat * 0.5
        if start >= total - 0.02:
            continue
        strength = 0.017 if style in {"soft", "late"} else 0.026
        add_noise_hit(audio, start, 0.025, strength, loop["seed"] + 200 + eighth, -0.72)

    # A short tail fade avoids an abrupt cut in simple playback players.
    fade_samples = round(0.055 * SAMPLE_RATE)
    for offset in range(fade_samples):
        factor = 1 - offset / fade_samples
        frame = frames - fade_samples + offset
        audio[frame * 2] *= factor
        audio[frame * 2 + 1] *= factor

    peak = max(abs(value) for value in audio) or 1.0
    scale = MAX_PEAK / peak
    pcm = array.array("h")
    for value in audio:
        pcm.append(max(-32768, min(32767, round(value * scale * 32767))))

    target = SOURCE / "studio-sounds" / f"{loop['slug']}.wav"
    target.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(target), "wb") as file:
        file.setnchannels(2)
        file.setsampwidth(2)
        file.setframerate(SAMPLE_RATE)
        file.writeframes(pcm.tobytes())
    return target


def make_archives() -> list[Path]:
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    products = [
        ("creators-toolkit", "the-creators-toolkit.zip"),
        ("studio-sounds", "studio-sounds-vol-01.zip"),
        ("good-brand-guide", "the-good-brand-guide.zip"),
        ("focus-flow-presets", "focus-flow-kit.zip"),
    ]
    archives = []
    for folder, filename in products:
        source_dir = SOURCE / folder
        target = DOWNLOADS / filename
        with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as archive:
            for path in sorted(source_dir.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(source_dir.parent))
        archives.append(target)
    return archives


def write_manifest(archives: list[Path], loops: list[Path]) -> None:
    rows = [
        ("Product", "Download file", "Contents", "Status"),
        ("The Creator's Toolkit", "the-creators-toolkit.zip", "Printable project workbook, projects CSV, content calendar CSV, idea backlog CSV", "Ready"),
        ("Studio Sounds Vol. 01", "studio-sounds-vol-01.zip", "Five original stereo WAV loops, loop notes CSV, license", "Ready"),
        ("The Good Brand Guide", "the-good-brand-guide.zip", "Printable positioning, messaging, voice, and visual direction workbook", "Ready"),
        ("Focus Flow Kit", "focus-flow-kit.zip", "Four editable session presets in JSON, printable planner, weekly tracker CSV", "Ready"),
    ]
    manifest = ROOT / "PRODUCT-CATALOG.csv"
    with manifest.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file, lineterminator="\n").writerows(rows)
    lines = [
        "# DigitalDealDude — Digital download catalog",
        "",
        "Original product files, ready to upload to digital products in Shopify. Attach the ZIP matching each product title.",
        "",
        "| Product | Download | Size |",
        "|---|---|---:|",
    ]
    for archive in archives:
        lines.append(f"| {archive.stem.replace('-', ' ').title()} | `downloads/{archive.name}` | {archive.stat().st_size:,} bytes |")
    lines.extend(["", "## Audio technical details", "", ""])
    for loop_path, spec in zip(loops, LOOPS):
        with wave.open(str(loop_path), "rb") as file:
            seconds = file.getnframes() / file.getframerate()
        lines.append(f"- `{loop_path.name}` — {spec['bpm']} BPM, 22.05 kHz, 16-bit stereo, {seconds:.2f} seconds.")
    lines.extend([
        "",
        "All product copy and audio loops in this catalog are original. Product licenses are included with the relevant files.",
        "No Shopify product upload or paid download fulfillment is configured by these files; upload each ZIP to Shopify and configure the digital-download delivery app for the product.",
        "",
    ])
    (ROOT / "DOWNLOADS.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    loops = [make_loop(spec) for spec in LOOPS]
    archives = make_archives()
    write_manifest(archives, loops)
    for path in [*loops, *archives]:
        print(f"{path.relative_to(ROOT)}\t{path.stat().st_size:,} bytes")
    print("Created products/DOWNLOADS.md and products/PRODUCT-CATALOG.csv")


if __name__ == "__main__":
    main()
