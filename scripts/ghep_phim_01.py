"""Tao tieng, cho may quay tien nhe, ghep MP4: python scripts/ghep_phim_01.py"""
import os, wave, subprocess, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = ROOT + '/phim/01_vay_tay'; N, FPS, SR = 156, 24, 48000
A = np.zeros(int(SR * N / FPS)); rng = np.random.default_rng(2)
def them(khung, y, g):
    i = int((khung - 1) / FPS * SR); y = y[:len(A) - i]; A[i:i + len(y)] += y * g
def T(d): return np.arange(int(SR * d)) / SR
def not_nhac(f, d=.9): t = T(d); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + .15 * np.sin(6 * np.pi * f * t) * np.exp(-t * 10)) * np.exp(-t * 5) * np.minimum(1, t / .004)
def vut(d, f0, f1):                               # tieng gio khi vung tay
    t = T(d); x = rng.normal(size=len(t)); y = np.zeros(len(t)); a = b = 0.
    f = f0 + (f1 - f0) * t / d
    for i in range(len(t)):
        k = 2 * np.sin(np.pi * f[i] / SR); a += k * (x[i] - b - .5 * a) ; b += k * a; y[i] = a
    return y / np.abs(y).max() * np.sin(np.pi * t / d) ** 2
def truot(f0, f1, d): t = T(d); return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t * t / 2 / d)) * np.sin(np.pi * np.minimum(1, t / d * 1.02 + .02)) ** .6
def bup(f, d=.18): t = T(d); return np.sin(2 * np.pi * (f * t + 1.2 * (1 - np.exp(-t * 60)))) * np.exp(-t * 24) * np.minimum(1, t / .002)
nhac = [262, 330, 392, 330, 294, 349, 440, 349]                                   # nen gay nhe
for i, k in enumerate(range(19, 73, 6)): them(k, not_nhac(nhac[i % 8]), .16); them(k, not_nhac(nhac[i % 8] / 2, 1.1), .10)
them(18, vut(.32, 500, 2200), .22); them(21, not_nhac(1047, .7), .13); them(23, not_nhac(1319, .8), .13)
for k in range(30, 68, 11): them(k, vut(.22, 700, 1500), .06)
them(75, truot(380, 1250, .22), .20); them(77, vut(.25, 900, 2600), .16); them(87, bup(85, .22), .60)      # giat minh, nhay, cham san
them(105, vut(.35, 1500, 500), .18); them(114, bup(150), .30)
for k, f, d in ((115, 392, .5), (119, 523, .5), (123, 659, 1.3), (123, 523, 1.3), (123, 784, 1.3)): them(k, not_nhac(f, d), .19)
A = np.tanh(A * 1.2); A = A / np.abs(A).max() * .72; e = int(SR * .15); A[-e:] *= np.linspace(1, 0, e)
with wave.open(D + '/tieng.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((A * 32767).astype('<i2'), 2).tobytes())
if len([f for f in os.listdir(D + '/khung') if f[0] == '0']) < N: raise SystemExit('chua du khung hinh')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', str(FPS), '-i', '-', '-i', D + '/tieng.wav',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', ROOT + '/tigi_vay_tay.mp4'], stdin=subprocess.PIPE)
for f in range(1, N + 1):                         # khung goc 1600x900 lon hon nen phong vao van net
    t = (f - 1) / (N - 1); t = t * t * (3 - 2 * t); w = 1600 - 270 * t; h = w * 9 / 16; x = 250 * t; y = 95 * t
    p.stdin.write(Image.open(f'{D}/khung/{f:04d}.png').convert('RGB').resize((1280, 720), Image.LANCZOS, box=(x, y, x + w, y + h)).tobytes())
p.stdin.close(); print('ffmpeg', p.wait(timeout=60))
