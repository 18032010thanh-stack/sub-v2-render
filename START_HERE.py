"""Mở SUB_V2.blend trong Blender. Chọn nút Run Script (▶) ở khung này.
Đã đặt FINAL 1080 × 1920. Nhấn Alt+P một lần để bắt đầu xuất phim.
  CHECK      kiểm tra 25 cảnh và tài nguyên
  PREPARE    tạo ảnh kênh/ảnh bìa trên máy bạn và lưu build/READY.blend
  FINAL      chạy tất cả bước cần thiết và xuất MP4
  ASSEMBLE   chỉ ghép các khung hình đã có, nhạc và hiệu ứng
Đọc README_VI.txt trước. Tác vụ mở tiến trình nền, xem build/status.log.
"""

MODE = "FINAL"
WIDTH = 1080  # 540, 720 hoặc 1080, video dọc 9:16
SAMPLES = 32  # số mẫu Cycles cho mỗi điểm ảnh
DEVICE = "AUTO"  # AUTO để thử GPU trước


def start():
    import bpy, subprocess, os
    from pathlib import Path

    path = Path(bpy.data.filepath).resolve()
    home = path.parent
    if not (home / "run_blender.py").exists():
        home = home.parent
    if not (home / "run_blender.py").is_file():
        raise RuntimeError("Giải nén trọn thư mục trước khi chạy.")
    build = home / "build"
    build.mkdir(exist_ok=True)
    if bpy.data.is_dirty:
        print(
            "Background Blender reads the last saved copy. Only MODE, WIDTH, SAMPLES and DEVICE can be changed without saving."
        )
    cli = [
        bpy.app.binary_path,
        "--background",
        "--factory-startup",
        "--python-exit-code",
        "1",
        "--python",
        str(home / "run_blender.py"),
        "--",
        MODE.lower(),
        "--width",
        str(WIDTH),
        "--samples",
        str(SAMPLES),
        "--device",
        DEVICE,
        "--project",
        str(path),
    ]
    with (build / "status.log").open("wb") as log:
        task = subprocess.Popen(cli, cwd=str(home), stdout=log, stderr=subprocess.STDOUT)

    def message(self, context):
        self.layout.label(text="PID " + str(task.pid) + "  |  " + str(build / "status.log"))

    bpy.context.window_manager.popup_menu(message, title="V2 " + MODE + " | Background", icon="INFO")


if __name__ == "__main__":
    start()
