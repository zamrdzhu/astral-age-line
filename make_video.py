#!/usr/bin/env python3
"""Build video.mp4 for the Astral Age Sprint entry.

Assembles a 40.5-second vertical video (1080x1920, H.264 + AAC) from the
eight original stills in assets/scene-1.webp .. scene-8.webp. Each still
becomes one shot of 5.5 s with a slow Ken Burns zoom/pan (zoom-in and
zoom-out alternate), joined by 0.5 s crossfades. The soundtrack is an
original dreamy synth pad synthesised from scratch with numpy: layered
detuned sine/triangle oscillators playing a slow eight-chord progression,
one chord per shot.

Deterministic: fixed chords, fixed zoom/pan parameters, fixed ffmpeg flags.

Usage: python3 make_video.py   (run from the repository root)
Writes video.mp4 in the repository root.
"""

import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

FPS = 30
SEG_SECONDS = 5.5          # seconds per shot
XFADE_SECONDS = 0.5        # crossfade between shots
N_SHOTS = 8
WIDTH, HEIGHT = 1080, 1920
TOTAL_SECONDS = N_SHOTS * SEG_SECONDS - (N_SHOTS - 1) * XFADE_SECONDS  # 40.5

SCENES = [os.path.join(ASSETS, f"scene-{i}.webp") for i in range(1, N_SHOTS + 1)]

# Gentle horizontal pan drift per shot, in pixels at the 2160-wide
# pre-zoom frame (halved in the 1080-wide output). Alternates direction.
PAN_X = [0, 60, -60, 40, -40, 80, -80, 0]

# Eight-chord dreamy progression in A minor, one chord per shot.
# Frequencies in Hz.
CHORDS = [
    [110.00, 164.81, 196.00, 246.94, 329.63],  # Am9
    [87.31, 130.81, 174.61, 220.00, 261.63],   # Fmaj7
    [130.81, 164.81, 196.00, 246.94, 329.63],  # Cmaj7
    [98.00, 146.83, 196.00, 246.94, 329.63],   # G6
    [110.00, 164.81, 196.00, 246.94, 329.63],  # Am9
    [87.31, 130.81, 174.61, 220.00, 261.63],   # Fmaj7
    [82.41, 123.47, 164.81, 196.00, 246.94],   # Em7
    [110.00, 164.81, 246.94, 261.63, 329.63],  # Am(add9) resolve
]

SAMPLE_RATE = 44100


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def build_shot(scene_path, index, out_path):
    """Render one 5.5 s Ken Burns shot from a still image."""
    frames = int(SEG_SECONDS * FPS)
    zoom_in = (index % 2 == 0)  # shots 1,3,5,7 zoom in; 2,4,6,8 zoom out
    if zoom_in:
        zoom_expr = "min(zoom+0.0007,1.12)"
    else:
        zoom_expr = "if(eq(on,0),1.12,max(zoom-0.0007,1.0))"
    pan = PAN_X[index]
    # Centre the crop on the zoomed frame, drifting slowly sideways.
    x_expr = f"iw/2-(iw/zoom/2)+({pan})*(on/{frames - 1})"
    y_expr = "ih/2-(ih/zoom/2)"
    vf = (
        f"scale=2160:3840,"
        f"zoompan=z='{zoom_expr}':x='{x_expr}':y='{y_expr}'"
        f":d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
    )
    run([
        "ffmpeg", "-v", "error", "-y",
        "-loop", "1", "-i", scene_path,
        "-vf", vf,
        "-frames:v", str(frames),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        out_path,
    ])


def build_video(tmpdir):
    """Render the 8 shots and join them with crossfades."""
    segments = []
    for i, scene in enumerate(SCENES):
        seg = os.path.join(tmpdir, f"seg-{i}.mp4")
        build_shot(scene, i, seg)
        segments.append(seg)

    inputs = []
    for seg in segments:
        inputs += ["-i", seg]
    # xfade chain: offsets 5.0, 10.0, ... 35.0 (SEG - XFADE apart).
    filt = ""
    prev = "0:v"
    for i in range(1, N_SHOTS):
        # Fade i starts one (SEG - XFADE) step after the previous one.
        offset = i * (SEG_SECONDS - XFADE_SECONDS)
        label = f"x{i}" if i < N_SHOTS - 1 else "vout"
        filt += f"[{prev}][{i}:v]xfade=transition=fade:duration={XFADE_SECONDS}:offset={offset:.1f}[{label}];"
        prev = label
    filt = filt.rstrip(";")
    silent = os.path.join(tmpdir, "video-silent.mp4")
    run([
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", filt,
        "-map", "[vout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        silent,
    ])
    return silent


def synth_pad(wav_path):
    """Synthesise the original dreamy synth-pad soundtrack as 16-bit WAV."""
    total_samples = int(TOTAL_SECONDS * SAMPLE_RATE)
    t = np.arange(total_samples, dtype=np.float64) / SAMPLE_RATE
    mix = np.zeros(total_samples, dtype=np.float64)

    slot = TOTAL_SECONDS / N_SHOTS  # one chord per shot
    for ci, chord in enumerate(CHORDS):
        start = int(ci * slot * SAMPLE_RATE)
        end = int(min((ci + 1) * slot, TOTAL_SECONDS) * SAMPLE_RATE)
        # Overlap neighbouring chords by 0.8 s for a smooth blend.
        ov = int(0.8 * SAMPLE_RATE)
        lo = max(0, start - ov)
        hi = min(total_samples, end + ov)
        tt = t[lo:hi] - t[lo]
        dur = (hi - lo) / SAMPLE_RATE
        # Raised-cosine attack/release envelope over the (overlapped) slot.
        env = np.ones_like(tt)
        atk = int(1.2 * SAMPLE_RATE)
        rel = int(1.2 * SAMPLE_RATE)
        env[:atk] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(atk) / atk)
        env[-rel:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(rel) / rel)
        # Slow shimmer tremolo, different phase per chord.
        lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * tt + ci)
        chord_sig = np.zeros_like(tt)
        for f in chord:
            # Layered detuned oscillators: sine + soft triangle-ish harmonics.
            for detune in (0.9983, 1.0, 1.0017):
                ff = f * detune
                chord_sig += np.sin(2 * np.pi * ff * tt)
                chord_sig += 0.30 * np.sin(2 * np.pi * ff * 2 * tt)
                chord_sig += 0.12 * np.sin(2 * np.pi * ff * 3 * tt)
            # Faint high sparkle an octave and a fifth above.
            chord_sig += 0.10 * np.sin(2 * np.pi * f * 4.02 * tt)
        chord_sig /= (len(chord) * 3.0)
        # Gentle sub root an octave below the chord root.
        chord_sig += 0.25 * np.sin(2 * np.pi * (chord[0] / 2.0) * tt)
        mix[lo:hi] += chord_sig * env * lfo

    # Master fade in (2 s) and fade out (3 s).
    fi = int(2.0 * SAMPLE_RATE)
    fo = int(3.0 * SAMPLE_RATE)
    mix[:fi] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi)
    mix[-fo:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(fo) / fo)
    # Normalise and widen to stereo with a fixed per-channel balance.
    peak = np.max(np.abs(mix))
    mix = mix / peak * 0.65
    left = (mix * 0.98).astype(np.float64)
    right = (mix * 1.0).astype(np.float64)
    stereo = np.stack([left, right], axis=1)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767).astype(np.int16)

    import wave
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())


def main():
    out_path = os.path.join(HERE, "video.mp4")
    with tempfile.TemporaryDirectory(prefix="astral-age-") as tmpdir:
        silent = build_video(tmpdir)
        wav_path = os.path.join(tmpdir, "pad.wav")
        synth_pad(wav_path)
        run([
            "ffmpeg", "-v", "error", "-y",
            "-i", silent, "-i", wav_path,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
            "-movflags", "+faststart",
            out_path,
        ])
    print(out_path)


if __name__ == "__main__":
    main()
