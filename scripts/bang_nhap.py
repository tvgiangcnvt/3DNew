"""Ghep anh nhap thanh mot bang de xem: python scripts/bang_nhap.py <thu muc nhap> [so cot]"""
import sys, glob; from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + '/0*.png')); n = int(sys.argv[2]) if len(sys.argv) > 2 else 6; w, h = Image.open(F[0]).size; o = Image.new('RGB', (w * n, h * -(-len(F) // n)))
for i, f in enumerate(F): im = Image.open(f).convert('RGB'); ImageDraw.Draw(im).text((4, 4), f[-8:-4], fill='red'); o.paste(im, (i % n * w, i // n * h))
o.save(sys.argv[1] + '/bang.png'); print(o.size)
