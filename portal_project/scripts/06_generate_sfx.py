import math
import os
import random
import struct
import wave

PROJECT_ROOT = r"d:\gim\blender\portal_project"
OUT_WAV = os.path.join(PROJECT_ROOT, "audio", "sfx_portal_full.wav")

SAMPLE_RATE = 48000
DURATION_SEC = 16.0
NUM_SAMPLES = int(SAMPLE_RATE * DURATION_SEC)


def clamp(v, lo=-0.98, hi=0.98):
    return lo if v < lo else (hi if v > hi else v)


def add_stereo_sample(buf_l, buf_r, idx, val, pan=0.0):
    if 0 <= idx < NUM_SAMPLES:
        g_l = math.sqrt(0.5 * (1.0 - pan))
        g_r = math.sqrt(0.5 * (1.0 + pan))
        buf_l[idx] += val * g_l
        buf_r[idx] += val * g_r


def synth_engine(buf_l, buf_r, t0, t1, f0, f1, amp, pan0=0.0, pan1=0.0):
    i0 = max(0, int(t0 * SAMPLE_RATE))
    i1 = min(NUM_SAMPLES, int(t1 * SAMPLE_RATE))
    phase1 = 0.0
    phase2 = 0.0
    total = max(1, i1 - i0)
    for idx in range(i0, i1):
        u = (idx - i0) / total
        freq = f0 + (f1 - f0) * u
        pan = pan0 + (pan1 - pan0) * u
        env = min(1.0, u / 0.08) * min(1.0, (1.0 - u) / 0.10)
        phase1 += 2.0 * math.pi * freq / SAMPLE_RATE
        phase2 += 2.0 * math.pi * (freq * 2.0) / SAMPLE_RATE
        sig = (0.65 * math.sin(phase1) + 0.25 * math.sin(phase2) + 0.10 * math.sin(phase1 * 3.0)) * env * amp
        add_stereo_sample(buf_l, buf_r, idx, sig, pan=pan)


def synth_footstep(buf_l, buf_r, t_start, amp=0.22, pan=0.15):
    i0 = int(t_start * SAMPLE_RATE)
    dur_n = int(0.09 * SAMPLE_RATE)
    rng = random.Random(int(t_start * 1000))
    lp = 0.0
    for k in range(dur_n):
        u = k / dur_n
        env = math.exp(-u * 14.0)
        thud = math.sin(2.0 * math.pi * (115.0 - 55.0 * u) * (k / SAMPLE_RATE))
        noise = rng.uniform(-1.0, 1.0)
        lp = 0.75 * lp + 0.25 * noise
        sig = (0.70 * thud + 0.30 * lp) * env * amp
        add_stereo_sample(buf_l, buf_r, i0 + k, sig, pan=pan)


def synth_door_click(buf_l, buf_r, t_start, amp=0.28, pan=0.2):
    i0 = int(t_start * SAMPLE_RATE)
    dur_n = int(0.05 * SAMPLE_RATE)
    for k in range(dur_n):
        u = k / dur_n
        env = math.exp(-u * 28.0)
        sig = (math.sin(2.0 * math.pi * 1200.0 * (k / SAMPLE_RATE)) * 0.5 + math.sin(2.0 * math.pi * 420.0 * (k / SAMPLE_RATE)) * 0.5) * env * amp
        add_stereo_sample(buf_l, buf_r, i0 + k, sig, pan=pan)


def synth_door_thud(buf_l, buf_r, t_start, amp=0.35, pan=0.1):
    i0 = int(t_start * SAMPLE_RATE)
    dur_n = int(0.14 * SAMPLE_RATE)
    for k in range(dur_n):
        u = k / dur_n
        env = math.exp(-u * 16.0)
        sig = (math.sin(2.0 * math.pi * (95.0 - 45.0 * u) * (k / SAMPLE_RATE)) * 0.8 + math.sin(2.0 * math.pi * 240.0 * (k / SAMPLE_RATE)) * 0.2) * env * amp
        add_stereo_sample(buf_l, buf_r, i0 + k, sig, pan=pan)


def synth_beep(buf_l, buf_r, t_start, freq, dur=0.14, amp=0.22, pan=0.25):
    i0 = int(t_start * SAMPLE_RATE)
    dur_n = int(dur * SAMPLE_RATE)
    for k in range(dur_n):
        u = k / dur_n
        env = min(1.0, u / 0.08) * math.exp(-u * 5.0)
        sig = math.sin(2.0 * math.pi * freq * (k / SAMPLE_RATE)) * env * amp
        add_stereo_sample(buf_l, buf_r, i0 + k, sig, pan=pan)


def synth_bird_chirp(buf_l, buf_r, t_start, amp=0.08, pan=-0.45):
    for offset, f_base in ((0.0, 2600.0), (0.14, 2950.0)):
        i0 = int((t_start + offset) * SAMPLE_RATE)
        dur_n = int(0.09 * SAMPLE_RATE)
        for k in range(dur_n):
            u = k / dur_n
            env = math.sin(math.pi * u)
            freq = f_base + 500.0 * math.sin(math.pi * u)
            sig = math.sin(2.0 * math.pi * freq * (k / SAMPLE_RATE)) * env * amp
            add_stereo_sample(buf_l, buf_r, i0 + k, sig, pan=pan)


def generate():
    os.makedirs(os.path.dirname(OUT_WAV), exist_ok=True)
    buf_l = [0.0] * NUM_SAMPLES
    buf_r = [0.0] * NUM_SAMPLES

    synth_engine(buf_l, buf_r, 0.05, 2.95, f0=82.0, f1=48.0, amp=0.14, pan0=-0.1, pan1=0.0)
    synth_engine(buf_l, buf_r, 2.90, 11.45, f0=46.0, f1=46.0, amp=0.05, pan0=0.0, pan1=0.0)
    for t_step in (3.08, 3.38, 3.68, 3.98, 4.28, 4.55):
        synth_footstep(buf_l, buf_r, t_step, amp=0.22, pan=0.20)
    synth_door_click(buf_l, buf_r, 6.50, amp=0.24, pan=0.15)
    synth_bird_chirp(buf_l, buf_r, 7.55, amp=0.07, pan=-0.50)
    synth_door_thud(buf_l, buf_r, 8.80, amp=0.30, pan=0.15)
    for t_step in (9.08, 9.35, 9.62, 9.88):
        synth_footstep(buf_l, buf_r, t_step, amp=0.19, pan=0.25)
    synth_beep(buf_l, buf_r, 10.00, freq=880.0, dur=0.11, amp=0.20, pan=0.25)
    synth_beep(buf_l, buf_r, 10.11, freq=1174.66, dur=0.16, amp=0.22, pan=0.25)
    synth_engine(buf_l, buf_r, 10.00, 11.05, f0=140.0, f1=165.0, amp=0.07, pan0=0.25, pan1=0.25)
    synth_engine(buf_l, buf_r, 11.40, 15.85, f0=52.0, f1=108.0, amp=0.18, pan0=0.0, pan1=0.75)

    with wave.open(OUT_WAV, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray(NUM_SAMPLES * 4)
        for i in range(NUM_SAMPLES):
            sl = int(clamp(buf_l[i]) * 32767.0)
            sr = int(clamp(buf_r[i]) * 32767.0)
            struct.pack_into("<hh", frames, i * 4, sl, sr)
        wf.writeframes(frames)

    print(f"Generated {OUT_WAV} ({DURATION_SEC:.2f}s @ {SAMPLE_RATE} Hz)")


if __name__ == "__main__":
    generate()
