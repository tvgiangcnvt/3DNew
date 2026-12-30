"""Tao tieng bong nay (tu tong hop, khong dung file ngoai). Chay: python tieng_nay.py <file.wav>"""
import wave, math, random, struct, sys
SR, FPS, DUR = 48000, 24, 5.0
HITS = [(26, 1.0), (52, .62), (70, .40), (83, .22)]   # khung cham san (khop bong_nay.py), do lon
random.seed(1); a = [0.0] * int(SR * DUR)
for f, g in HITS:
    s0 = int((f - 1) / FPS * SR); ph = 0; lp = 0
    for i in range(int(.35 * SR)):
        t = i / SR
        ph += 2 * math.pi * (95 + 120 * math.exp(-t / .018)) / SR          # tieng "bup" cao su
        lp += .12 * (random.uniform(-1, 1) - lp)
        y = math.sin(ph) * math.exp(-t / .06) + .9 * lp * math.exp(-t / .012)
        y += .18 * math.sin(2 * math.pi * 410 * t) * math.exp(-t / .03)     # san go vang
        a[s0 + i] += g * y * min(1, t / .001)
m = max(map(abs, a))
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b''.join(struct.pack('<h', int(x / m * .7 * 32767)) for x in a))
