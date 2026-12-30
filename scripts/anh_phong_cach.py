"""Xuat 2 anh gioi thieu va luu thu vien dung lai.
blender -b --factory-startup -P scripts/anh_phong_cach.py -- [samples]"""
import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE)
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from tigi import *; import phong_ngu
spp = int(sys.argv[-1]); LIB = os.path.join(ROOT, 'thu_vien'); os.makedirs(os.path.join(LIB, 'tigi_png'), exist_ok=True)
S = bpy.context.scene
def shot(p): t = time.time(); S.render.filepath = p; bpy.ops.render.render(write_still=True); print('TG', os.path.basename(p), round(time.time() - t, 1), flush=True)
arm = build(); set_pose(arm, 'dung'); set_face(arm, 'binh_thuong'); setup(960, 540, spp)
bpy.data.libraries.write(os.path.join(LIB, 'tigi.blend'), {bpy.data.collections['Tigi']}, fake_user=True)
S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'
for p, f in (('vay_tay', 'vui_ve'), ('ngac_nhien', 'ngac_nhien'), ('so_hai', 'so_hai'), ('tu_hao', 'tu_hao')):
    set_pose(arm, p); set_face(arm, f); camera((0, -5, 1.55), (0, 0, 1.41), 66); shot(os.path.join(LIB, 'tigi_png', f + '.png'))
S.render.film_transparent = False; S.render.image_settings.color_mode = 'RGB'; S.render.resolution_x, S.render.resolution_y = 1920, 1080
phong_ngu.build()
bpy.data.libraries.write(os.path.join(LIB, 'phong_ngu.blend'), {bpy.data.collections['PhongNgu']}, fake_user=True)
arm.location = (.85, -.55, 0); arm.rotation_euler = (0, 0, .10); set_pose(arm, 'vay_tay'); set_face(arm, 'vui_ve'); camera((1.55, -6.1, 1.75), (-.02, .8, 1.22), 35)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(LIB, 'tigi_trong_phong.blend'))
shot(os.path.join(ROOT, 'tigi_phong_ngu.png'))
