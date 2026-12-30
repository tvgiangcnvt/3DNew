"""Tron giong noi, tieng dong, nhac nho; may quay tien nhe; ghep MP4: python scripts/ghep_phim_02.py"""
import os, sys, json, wave, subprocess, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = ROOT + '/phim/02_noi'; FPS, SR = 24, 48000; N = json.load(open(D + '/mieng.json', encoding='utf8'))['N']
w = wave.open(D + '/loi.wav'); loi = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.; assert w.getframerate() == SR; loi = loi / np.abs(loi).max() * .80
A = np.zeros(len(loi)); rng = np.random.default_rng(3); T = lambda d: np.arange(int(SR * d)) / SR
def them(khung, y, g): i = int((khung - 1) / FPS * SR); y = y[:len(A) - i]; A[i:i + len(y)] += y * g
def nn(f, d=.8): t = T(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6)) * np.exp(-t * 6) * np.minimum(1, t / .004)
def vut(d, f0, f1):
    t = T(d); x = rng.normal(size=len(t)); y = np.zeros(len(t)); a = b = 0.; k = 2 * np.sin(np.pi * (f0 + (f1 - f0) * t / d) / SR)
    for i in range(len(t)): a += k[i] * (x[i] - b - .5 * a); b += k[i] * a; y[i] = a
    return y / np.abs(y).max() * np.sin(np.pi * t / d) ** 2
G = [262, 392, 330, 392, 220, 330, 262, 330, 175, 262, 220, 262, 196, 294, 247, 294]
for i, k in enumerate(range(3, N - 24, 7)): them(k, nn(G[i % 16]), .10)
for k, a, b, d in ((7, 500, 1900, .34), (40, 1500, 600, .34), (70, 600, 2400, .32), (98, 1400, 700, .34), (126, 600, 2400, .34)): them(k, vut(d, a, b), .11)
for k, f in ((128, 523), (131, 659), (134, 784)): them(k, nn(f, 1.0), .14)
env = np.convolve(np.abs(loi), np.ones(SR // 10) / (SR // 10), 'same'); A *= 1 - .55 * np.clip(env / .08, 0, 1)          # nhac tu nho xuong khi Tigi noi
Y = np.tanh((loi + A) * 1.05); Y = Y / np.abs(Y).max() * .84; e = int(SR * .2); Y[-e:] *= np.linspace(1, 0, e)
with wave.open(D + '/tieng.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat((Y * 32767).astype('<i2'), 2).tobytes())
sp = env > .02; print('giong lon hon nhac %.1f dB' % (20 * np.log10(np.sqrt((loi[sp] ** 2).mean()) / np.sqrt((A[sp] ** 2).mean()))))
# python scripts/ghep_phim_02.py xem  -> ghep phan da render xong thanh tigi_noi_xem_truoc.mp4
co = 0
while os.path.exists(f'{D}/khung/{co + 1:04d}.png'): co += 1
XEM = 'xem' in sys.argv; M = max(1, co - 1) if XEM and co < N else N; RA = ROOT + ('/tigi_noi_xem_truoc.mp4' if XEM else '/tigi_noi.mp4')
if co < N and not XEM: raise SystemExit('chua du khung hinh')
print('ghep', M, 'khung,', round(M / FPS, 2), 'giay')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', str(FPS), '-i', '-', '-i', D + '/tieng.wav',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-ac', '2', '-c:a', 'aac', '-b:a', '192k', '-t', str(M / FPS), '-movflags', '+faststart', RA], stdin=subprocess.PIPE)
for f in range(1, M + 1):
    t = (f - 1) / (N - 1); t = t * t * (3 - 2 * t); w = 1600 - 200 * t; h = w * 9 / 16; x = 100 * t; y = 25 * t
    p.stdin.write(Image.open(f'{D}/khung/{f:04d}.png').convert('RGB').resize((1280, 720), Image.LANCZOS, box=(x, y, x + w, y + h)).tobytes())
p.stdin.close(); print('ffmpeg', p.wait(timeout=60))
