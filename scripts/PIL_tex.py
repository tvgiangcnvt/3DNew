"""Ve cac hinh phang (hoa tiet ao, giay dan tuong, tranh, canh ngoai cua so) bang Pillow, luu vao thu_vien/hinh."""
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'thu_vien', 'hinh')
def tex(n): return os.path.join(D, n + '.png')
