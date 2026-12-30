"""Tu giong.wav + moc.json -> loi.wav (da cat bot quang lang) va mieng.json (khau hinh tung khung).
python scripts/khau_hinh.py <thu muc> <giay cho dau> <giay cho cuoi> [quang lang toi da]"""
import sys, json, wave, unicodedata, numpy as np
D, dau, cuoi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); MAX = float(sys.argv[4]) if len(sys.argv) > 4 else .62; FPS = 24
w = wave.open(D + '/giong.wav'); SR = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768.
moc = json.load(open(D + '/moc.json', encoding='utf8'))
h = SR // 200; env = np.sqrt(np.convolve(x * x, np.ones(h * 4) / (h * 4), 'same')); to = env > env.max() * .035
# cac doan co tieng
d = np.flatnonzero(np.diff(np.r_[0, to.astype(int), 0])); doan = [[a / SR, b / SR] for a, b in zip(d[::2], d[1::2])]; gop = [doan[0]]
for a, b in doan[1:]:
    if a - gop[-1][1] < .12: gop[-1][1] = b
    else: gop.append([a, b])
gop = [g for g in gop if g[1] - g[0] > .08]
# ghep lai: moi quang lang toi da MAX giay
out = [np.zeros(int(dau * SR))]; bang = []; t = dau
for i, (a, b) in enumerate(gop):
    a0, b0 = max(0, a - .06), b + .10; a0, b0 = int(a0 * SR), min(len(x), int(b0 * SR)); y = x[a0:b0].copy(); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
    bang.append((a, b, t - a0 / SR)); out.append(y); t += len(y) / SR
    if i + 1 < len(gop): l = max(0, min(MAX, gop[i + 1][0] - b) - .16); out.append(np.zeros(int(l * SR))); t += int(l * SR) / SR
out.append(np.zeros(int(cuoi * SR))); y = np.concatenate(out); N = int(len(y) / SR * FPS); y = y[:int(N / FPS * SR)]
with wave.open(D + '/loi.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
# tach tieng Viet thanh khau hinh
AM = {'a': ('m_a', 1), 'ă': ('m_a', .85), 'â': ('m_a', .6), 'ơ': ('m_a', .6), 'e': ('m_e', 1), 'ê': ('m_e', .85), 'i': ('m_e', .6), 'y': ('m_e', .6), 'ư': ('m_e', .5), 'o': ('m_o', 1), 'ô': ('m_o', .85), 'u': ('m_u', 1)}
def tach(tu):
    s = unicodedata.normalize('NFC', ''.join(c for c in unicodedata.normalize('NFD', tu.lower()) if c not in '\u0300\u0301\u0303\u0309\u0323'))
    i = 0
    while i < len(s) and s[i] not in AM: i += 1
    if s[:i] in ('q', 'g') and i + 1 < len(s) and s[i] in 'ui' and s[i + 1] in AM: i += 1
    j = i
    while j < len(s) and s[j] in AM: j += 1
    return s[:i], s[i:j], s[j:]
K = [(0, None, 0)]; ngam = []; bao = []
for tu, a, l in moc:
    b = a + l; g = min(gop, key=lambda g: max(g[0] - (a + b) / 2, (a + b) / 2 - g[1], 0)); a, b = max(a, g[0]) + g_[2] if (g_ := next(q for q in bang if q[0] == g[0])) else 0, min(b, g[1]) + g_[2]
    pd, na, pc = tach(tu); L = b - a; bao.append((tu, round(a, 2), round(b, 2), pd, na, pc))
    if pd in ('b', 'm', 'p', 'v'): K.append((a, 'm_e', 0)); ngam.append(a)
    else: K.append((a, 'm_e', .25))
    e0, e1 = a + .28 * L, b - (.30 if pc else .12) * L
    for i, c in enumerate(na): v, q = AM[c]; K.append((e0 + (e1 - e0) * (i / (len(na) - 1) if len(na) > 1 else .5), v, q))
    if pc in ('m', 'p'): K.append((b, 'm_e', 0)); ngam.append(b - .01)
    else: K.append((b, 'm_e', .22))
for a, b, o in bang: K += [(a + o - .05, None, 0), (b + o + .06, None, 0)]
K.sort(key=lambda k: k[0]); K.append((99, None, 0))
E_ = np.sqrt(np.convolve(y * y, np.ones(SR // 24) / (SR // 24), 'same')); E_ = np.clip(E_ / np.percentile(E_[E_ > E_.max() * .05], 80), 0, 1)
M = []
for f in range(N):
    t = f / FPS + .02; i = next(i for i in range(len(K) - 1) if K[i][0] <= t < K[i + 1][0]); (a, v, p), (b, u, q) = K[i], K[i + 1]; k = (t - a) / max(b - a, 1e-6); k = k * k * (3 - 2 * k)
    m = {}
    if v: m[v] = m.get(v, 0) + p * (1 - k)
    if u: m[u] = m.get(u, 0) + q * k
    g = .70 + .30 * E_[min(len(E_) - 1, int(f / FPS * SR))]; M.append({n: round(z * g, 3) for n, z in m.items() if z * g > .06})
for t in ngam: M[min(N - 1, round((t - .02) * FPS))] = {}          # b, m, p, v: moi phai ngam han o dung khung
json.dump(dict(N=N, mieng=M, tu=bao), open(D + '/mieng.json', 'w', encoding='utf8'), ensure_ascii=False)
mo = np.array([sum(m.values()) for m in M]); to = np.array([E_[int((f + .5) / FPS * SR)] for f in range(N)])
sys.stdout.buffer.write(('\n'.join(map(str, bao)) + f'\nN={N}; tuong quan mieng/tieng {np.corrcoef(mo, to)[0, 1]:.2f}; lech tot nhat {max(range(-4, 5), key=lambda s: np.corrcoef(np.roll(mo, s), to)[0, 1])} khung\n' + ' '.join('.' if v < .06 else str(min(9, int(v * 10))) for v in mo) + '\n').encode())
