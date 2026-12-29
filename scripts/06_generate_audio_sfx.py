"""Generate procedural WAV sound effects for Portal Gate Animation (24 fps, Shots 1-6)."""
import math
import os
import random
import struct
import wave

SAMPLE_RATE = 44100
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "audio")


def write_wav(filename: str, samples: list[float]) -> str:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, filename)
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for s in samples:
            clamped = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(clamped * 32767.0)))
        wf.writeframes(bytes(frames))
    return path


def gen_car_arrive_brake(duration: float = 2.5) -> list[float]:
    """Soft sedan engine hum + gentle brake squeak/hiss near end (frames 1-60)."""
    n = int(SAMPLE_RATE * duration)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        # Engine pitch drops as car slows down (t = 0..2.3s)
        freq = 82.0 - 26.0 * min(1.0, t / 2.2)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        engine = 0.18 * math.sin(phase) + 0.09 * math.sin(2.0 * phase) + 0.04 * math.sin(3.0 * phase)
        # Road tire whoosh
        noise = (random.random() * 2.0 - 1.0) * 0.06 * max(0.0, 1.0 - t / 2.3)
        # Gentle brake stop around 2.0 - 2.35s
        brake = 0.0
        if 1.95 <= t <= 2.35:
            bt = (t - 1.95) / 0.40
            env = math.sin(math.pi * bt)
            brake = 0.05 * env * math.sin(2.0 * math.pi * 620.0 * t)
        fade_in = min(1.0, t / 0.25)
        fade_out = min(1.0, (duration - t) / 0.15) if t > duration - 0.15 else 1.0
        out.append((engine + noise + brake) * fade_in * fade_out)
    return out


def gen_car_door(duration: float = 0.6) -> list[float]:
    """Clean car door latch click + soft thud."""
    n = int(SAMPLE_RATE * duration)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        click = 0.35 * math.exp(-t * 45.0) * math.sin(2.0 * math.pi * 240.0 * t)
        thud = 0.25 * math.exp(-t * 18.0) * math.sin(2.0 * math.pi * 78.0 * t)
        rattle = (random.random() * 2.0 - 1.0) * 0.08 * math.exp(-t * 30.0)
        out.append(click + thud + rattle)
    return out


def gen_barrier_beep_motor(duration: float = 1.6) -> list[float]:
    """Electronic confirmation beep followed by smooth barrier motor hum."""
    n = int(SAMPLE_RATE * duration)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        beep = 0.0
        if 0.0 <= t <= 0.18:
            env = math.sin(math.pi * (t / 0.18))
            beep = 0.28 * env * math.sin(2.0 * math.pi * 1050.0 * t)
        motor = 0.0
        if 0.15 <= t <= 1.45:
            mt = (t - 0.15) / 1.30
            env = math.sin(math.pi * mt)
            motor = 0.14 * env * (math.sin(2.0 * math.pi * 145.0 * t) + 0.4 * math.sin(2.0 * math.pi * 290.0 * t))
        out.append(beep + motor)
    return out


def gen_car_depart(duration: float = 4.8) -> list[float]:
    """Sedan accelerating smoothly away through the portal (Shots 5-6)."""
    n = int(SAMPLE_RATE * duration)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 58.0 + 48.0 * min(1.0, t / 2.8)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        engine = 0.16 * math.sin(phase) + 0.08 * math.sin(2.0 * phase)
        # Distance attenuation after 2.0s
        dist_atten = 1.0 if t < 2.0 else max(0.0, 1.0 - (t - 2.0) / 2.8)
        fade_in = min(1.0, t / 0.2)
        out.append((engine * dist_atten * fade_in))
    return out


def gen_ambience_afternoon(duration: float = 14.2) -> list[float]:
    """Very light afternoon breeze ambience for Shot 1-6."""
    n = int(SAMPLE_RATE * duration)
    out = []
    lp = 0.0
    alpha = 0.015
    for i in range(n):
        t = i / SAMPLE_RATE
        wn = random.random() * 2.0 - 1.0
        lp = lp + alpha * (wn - lp)
        mod = 0.6 + 0.4 * math.sin(2.0 * math.pi * 0.25 * t)
        fade_in = min(1.0, t / 0.5)
        fade_out = min(1.0, (duration - t) / 0.5) if t > duration - 0.5 else 1.0
        out.append(lp * 0.12 * mod * fade_in * fade_out)
    return out


if __name__ == "__main__":
    random.seed(42)
    files = [
        write_wav("car_arrive_brake.wav", gen_car_arrive_brake()),
        write_wav("car_door_open.wav", gen_car_door()),
        write_wav("car_door_close.wav", gen_car_door()),
        write_wav("barrier_beep_motor.wav", gen_barrier_beep_motor()),
        write_wav("car_depart.wav", gen_car_depart()),
        write_wav("ambience_afternoon.wav", gen_ambience_afternoon()),
    ]
    for f in files:
        print("Generated:", f)
