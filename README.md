# Tigi: phim hoạt hình 3D bằng Blender

Nhân vật, phòng ngủ và phim đều được dựng bằng script Python chạy với Blender 5.3 ở chế độ nền.

- `STYLE.md`: quy tắc phong cách, đọc trước khi làm video.
- `scripts/`: script dựng nhân vật, cảnh, chuyển động, khẩu hình, tiếng và ghép MP4.
- `thu_vien/`: nhân vật Tigi và phòng ngủ dùng lại cho mọi video.
- `phim/`: giọng đọc và mốc thời gian của từng cảnh.

Tạo lại nhân vật và phòng:

    blender -b --factory-startup -P scripts/anh_phong_cach.py -- 36
