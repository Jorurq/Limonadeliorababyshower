"""Genera una melodía suave estilo caja musical para el baby shower.

Melodía: "Twinkle, Twinkle, Little Star" (dominio público, tradición folclórica).
Salida: WAV mono 22050 Hz con envolventes de decaimiento y reverberación ligera.
"""
import numpy as np
import wave

SR = 22050  # frecuencia de muestreo

# Melodía (nota, duración en corcheas) — Twinkle Twinkle Little Star
N = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
    "G4": 392.00, "A4": 440.00, "B4": 493.88, "C5": 523.25,
    "G3": 196.00, "E5": 659.26, "D5": 587.33, "A3": 220.00,
}
MELODY = [
    ("C4", 2), ("C4", 2), ("G4", 2), ("G4", 2), ("A4", 2), ("A4", 2), ("G4", 4),
    ("F4", 2), ("F4", 2), ("E4", 2), ("E4", 2), ("D4", 2), ("D4", 2), ("C4", 4),
    ("G4", 2), ("G4", 2), ("F4", 2), ("F4", 2), ("E4", 2), ("E4", 2), ("D4", 4),
    ("G4", 2), ("G4", 2), ("F4", 2), ("F4", 2), ("E4", 2), ("E4", 2), ("D4", 4),
    ("C4", 2), ("C4", 2), ("G4", 2), ("G4", 2), ("A4", 2), ("A4", 2), ("G4", 4),
    ("F4", 2), ("F4", 2), ("E4", 2), ("E4", 2), ("D4", 2), ("D4", 2), ("C4", 4),
]

EIGHTH = 0.42  # segundos por corchea (tempo lento y suave)


def bell(freq: float, dur: float) -> np.ndarray:
    """Nota estilo caja musical: seno fundamental + parciales suaves + decaimiento."""
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    # parciales inarmonicos suaves caracteristicos de caja musical
    tone = (
        1.00 * np.sin(2 * np.pi * freq * t)
        + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t)
        + 0.15 * np.sin(2 * np.pi * freq * 3.01 * t)
        + 0.08 * np.sin(2 * np.pi * freq * 4.2 * t)
    )
    env = np.exp(-3.2 * t) * (1 - np.exp(-120 * t))  # ataque rápido, decaimiento largo
    return tone * env


def render() -> np.ndarray:
    gap = 0.06
    total = sum(d * EIGHTH for _, d in MELODY) + 2.5
    buf = np.zeros(int(SR * total))
    pos = 0.0
    for note, beats in MELODY:
        dur = beats * EIGHTH - gap
        idx = int(pos * SR)
        seg = bell(N[note], dur)
        end = min(idx + len(seg), len(buf))
        buf[idx:end] += seg[: end - idx]
        pos += beats * EIGHTH
    # Reverberación ligera (eco suave)
    echo = np.zeros_like(buf)
    d = int(0.18 * SR)
    echo[d:] = buf[:-d] * 0.28
    d2 = int(0.36 * SR)
    echo[d2:] += buf[:-d2] * 0.14
    buf = buf + echo
    # Normalizar suave con headroom
    buf = buf / np.max(np.abs(buf)) * 0.62
    return buf


def main() -> None:
    audio = render()
    pcm = (audio * 32767).astype(np.int16)
    out = "/home/z/my-project/public/babyshower-music.wav"
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    import os
    print(f"OK {out} {os.path.getsize(out)/1024:.0f} KB, {len(audio)/SR:.1f}s")


if __name__ == "__main__":
    main()
