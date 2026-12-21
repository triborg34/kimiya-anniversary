#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تولید یک ملودی آرام و عاشقانه (پیانوی نرم) به صورت WAV بدون هیچ کتابخانه بیرونی."""
import math
import struct
import wave
import os

SR = 22050
DUR_TOTAL = 19.2          # طول کل حلقه


def note_freq(n):
    """فاصله نیم‌پرده از لا۴ (A4=440)"""
    return 440.0 * (2.0 ** (n / 12.0))


# نام نت‌ها نسبت به A4
N = {"C3": -9, "D3": -7, "E3": -5, "F3": -4, "G3": -2, "A3": 0,
     "Bb3": 1, "C4": 3, "D4": 5, "E4": 7, "F4": 8, "G4": 10,
     "A4": 12, "Bb4": 13, "C5": 15, "D5": 17, "E5": 19, "F5": 20}


# آکوردها: (نت‌های آکورد برای آرپژ، نت ملودی)
CHORDS = [
    (["F3", "A3", "C4", "A3"], ["C5", "A4", "F5"]),
    (["C4", "E4", "G4", "E4"], ["E5", "C5", "G4"]),
    (["D3", "F3", "A3", "F3"], ["D5", "A4", "F5"]),
    (["Bb3", "D4", "F4", "D4"], ["F5", "D5", "Bb4"]),
]

BAR = 2.4        # طول هر آکورد (ثانیه)
STEP = 0.3       # طول هر نت آرپژ


def add_tone(buf, start, dur, freq, amp, harm=3, decay=3.2):
    """یک نت پیانو مانند با هارمونیک‌های ملایم و افت نمایی"""
    s0 = int(start * SR)
    n = int(dur * SR)
    for i in range(n):
        idx = s0 + i
        if idx >= len(buf):
            break
        t = i / SR
        env = math.exp(-decay * t) * (1.0 - math.exp(-220.0 * t))  # حمله نرم
        v = 0.0
        for h in range(1, harm + 1):
            if freq * h > SR / 2.2:
                break
            v += (1.0 / (h ** 1.9)) * math.sin(2 * math.pi * freq * h * t)
        # ویبراتوی بسیار ملایم
        v *= 1.0 + 0.004 * math.sin(2 * math.pi * 4.5 * t)
        buf[idx] += amp * env * v


def main():
    chords = CHORDS * 2   # دو بار تکرار پیش‌روی آکوردها
    total = BAR * len(chords)
    buf = [0.0] * int(total * SR)

    for ci, (chord, melody) in enumerate(chords):
        t0 = ci * BAR
        # آرپژ آرام (۸ نت)
        for k in range(8):
            n = chord[k % len(chord)]
            add_tone(buf, t0 + k * STEP, 1.6, note_freq(N[n]), 0.17, harm=3, decay=2.6)
        # نت بم (باس) در ابتدای هر آکورد
        add_tone(buf, t0, 2.4, note_freq(N[chord[0]]) / 2.0, 0.13, harm=2, decay=1.5)
        # ملودی روی آکورد
        for k, n in enumerate(melody):
            add_tone(buf, t0 + 0.55 + k * 0.7, 1.9, note_freq(N[n]), 0.16, harm=4, decay=2.0)

    # اکوی نرم برای فضا گرفتن صدا
    d1, g1 = int(0.26 * SR), 0.28
    d2, g2 = int(0.52 * SR), 0.14
    for i in range(len(buf)):
        if i >= d1:
            buf[i] += buf[i - d1] * g1
        if i >= d2:
            buf[i] += buf[i - d2] * g2

    # نرم‌سازی و نرمال‌سازی
    peak = max(abs(x) for x in buf) or 1.0
    scale = 0.82 / peak
    # فید ورود/خروج برای حلقه بی‌درز
    fade = int(0.6 * SR)
    out = []
    for i, x in enumerate(buf):
        v = x * scale
        if i < fade:
            v *= i / fade
        if i > len(buf) - fade:
            v *= (len(buf) - i) / fade
        out.append(int(max(-1.0, min(1.0, v)) * 32767))

    os.makedirs("music", exist_ok=True)
    path = "music/our-song.wav"
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack("<%dh" % len(out), *out))
    print("wrote", path, round(len(out) / SR, 1), "s", round(os.path.getsize(path) / 1024), "KB")


if __name__ == "__main__":
    main()
