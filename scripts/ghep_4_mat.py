"""Ghep 4 khuon mat thanh mot anh: python scripts/ghep_4_mat.py"""
import os, math; from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); INK = '#27095F'
o = Image.new('RGB', (1920, 1080)); F = ImageFont.truetype('C:/Windows/Fonts/seguibl.ttf', 44)
for i, (n, t, a, b) in enumerate((('vui_ve', 'Vui vẻ', '#FFD27A', '#FFE3A8'), ('ngac_nhien', 'Ngạc nhiên', '#8FD8F2', '#B5E8F8'), ('so_hai', 'Sợ hãi', '#A99BE0', '#C1B6EC'), ('tu_hao', 'Tự hào', '#FF9F85', '#FFBBA6'))):
    p = Image.new('RGB', (1920, 1080), a); d = ImageDraw.Draw(p)
    for k in range(16):
        w = math.radians(k * 22.5 + 5); d.polygon([(960, 560)] + [(960 + 1400 * math.cos(w + e), 560 + 1400 * math.sin(w + e)) for e in (0, .196)], fill=b)
    p = p.resize((960, 540), Image.LANCZOS); c = Image.open(f'{ROOT}/thu_vien/tigi_png/{n}.png'); p.paste(c, (0, 0), c); d = ImageDraw.Draw(p)
    w = d.textlength(t, font=F); d.rounded_rectangle([26, 446, 26 + w + 48, 516], 35, fill='white', outline=INK, width=5); d.text((50, 480), t, font=F, fill=INK, anchor='lm')
    o.paste(p, (i % 2 * 960, i // 2 * 540))
d = ImageDraw.Draw(o); d.rectangle([956, 0, 963, 1080], fill=INK); d.rectangle([0, 536, 1920, 543], fill=INK); o.save(f'{ROOT}/tigi_4_khuon_mat.png')
