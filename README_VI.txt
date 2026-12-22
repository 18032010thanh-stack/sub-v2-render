TỪ 0 ĐẾN MỘT TRIỆU SUB   /   BLENDER   /   V2 ĐÃ DUYỆT
1080 × 1920 · 30 fps · 1.004 khung · 33,467 giây · video H.264 và âm thanh AAC 48 kHz

XUẤT VIDEO

1. Giải nén cả thư mục Sub-V2 vào ổ đĩa có quyền ghi, nên để trống 10 GB. Giữ các tệp .py và thư mục con cạnh SUB_V2.blend. Dự án đã có sẵn nhân vật, ảnh bìa, màn hình Studio và nhạc bằng mã. Không cần tải lại ZIP trên Drive.
2. Dùng Blender 4.3.2. Mở SUB_V2.blend. Trong Text Editor, chọn START_HERE.py nếu Blender chưa hiện sẵn. Đặt chuột vào khung mã và bấm Alt+P hoặc nút ▶ một lần. Các lựa chọn đã đặt sẵn là FINAL, 1080, 32 mẫu Cycles và AUTO để ưu tiên GPU.
3. Kiểm tra tiến độ trong build/status.log. Blender chạy tác vụ nền riêng. Dòng DONE final cho biết tác vụ đã xong. Video nằm ở output/SUB_V2_1080x1920.mp4. Nếu chạy lại khi đang dở, chương trình dùng lại các khung PNG đã ghi xong. Tránh chạy hai bản cùng lúc.
4. Dùng FINAL để xuất đủ cả phim. Ctrl+F12 chỉ xuất một scene đang mở. Lớp chữ POV, Zzz, chia đôi, màn REC động, bình luận, nút đăng ký, hiệu ứng triệu sub và phần âm thanh được ghép ở bước cuối của FINAL.

Khi khởi chạy lần đầu, mã có thể cần Internet để cài Pillow và imageio-ffmpeg bằng pip vào vendor/ trong thư mục dự án. Máy có sẵn FFmpeg trong PATH thì dùng trực tiếp. Nếu thiếu pip, mã thử chạy ensurepip --user. Để chuẩn bị trước khi dùng ngoại tuyến, chạy lệnh sau trong thư mục Sub-V2, thay python bằng đường dẫn đến Python đi kèm Blender.

python -m pip install --target vendor "Pillow>=10,<13" "imageio-ffmpeg>=0.5,<1"

AUTO ưu tiên OptiX, CUDA, Metal, HIP hoặc oneAPI. Nếu máy báo lỗi GPU trong status.log, đổi DEVICE thành "CPU" trong START_HERE.py và chạy lại. Trình xuất bật khử nhiễu nếu bản Blender có OpenImageDenoise. Nếu chỉnh hình hoặc thiết lập chất lượng, lưu bản chỉnh rồi đổi tên thư mục build/frames1080 trước khi chạy lại để tránh ghép lẫn khung cũ. Không xóa build/snap nếu muốn dùng lại avatar và ảnh bìa đã chuẩn bị.

CẤU TRÚC DỰ ÁN

• Có 18 phân cảnh theo thứ tự V2, gồm 11 góc toàn khung và 7 cặp trên/dưới. Blender liệt kê 25 scene. FULL có kích thước 1080 × 1920. TOP và BOTTOM có kích thước 1080 × 960 mỗi nửa, được ghép cùng khung từ F194 đến F704. Tổng cộng cần kết xuất 1.515 ảnh để tạo 1.004 khung đầu ra.
• SUB_V2.blend chứa các nhân vật đã tạo dáng theo keyframe, bối cảnh, camera, đèn và các ảnh đã đóng gói. Tí dùng Jax, Mây dùng Zoe, Bắp dùng Theo. Chọn scene trên thanh trên cùng, chuyển vùng làm việc sang 3D Viewport và nhấn phím 0 trên bàn phím số để xem qua camera.
• Có thể đổi MODE trong START_HERE.py. CHECK kiểm tra dữ liệu. PREPARE dựng lại giao diện từ ảnh ở build/snap, ghi bản khác vào build/READY.blend. ASSEMBLE ghép lại âm thanh và hình đã có. Để làm mới cả ảnh bìa và avatar từ cảnh đã sửa, dùng prepare --fresh như dưới đây. Mở build/READY.blend sau khi tạo lại để dùng bản mới.
• Lưu thay đổi trước khi xuất vì tiến trình nền đọc tệp đã lưu. Các biến MODE, WIDTH, SAMPLES và DEVICE trong START_HERE.py được truyền trực tiếp. Nếu muốn kiểm tra nhanh trên máy khác, đổi WIDTH thành 540 cho bản 540 × 960. Không cần thay dữ liệu scene thủ công.

DÒNG LỆNH TÙY CHỌN
Chạy trong thư mục Sub-V2. Thay blender bằng đường dẫn đến chương trình nếu cần.

blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- check
blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- final --width 1080 --device AUTO
blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- frames --from-frame 194 --to-frame 268 --width 1080 --device AUTO
blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- assemble --width 1080
blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- prepare --fresh --width 1080
blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- final --project build/READY.blend --width 1080 --device AUTO

Để tạo lại keyframe sau khi sửa story.py, ghi ra tệp riêng bằng lệnh dưới. Tệp mới cần bước prepare để có đầy đủ màn hình. Lệnh final tự thực hiện bước này nếu thiếu.
blender -b --factory-startup --python-exit-code 1 -P run_blender.py -- build --project Ban_sua.blend

MÃ NGUỒN

START_HERE.py        Khởi chạy bằng nút ▶ từ Blender
run_blender.py       Lệnh check, build, prepare, frames, final, assemble
story.py             Mốc cắt, hành động, góc máy và hai nửa đồng bộ
sets.py              Đạo cụ, giường, bếp, hành lang, công viên và bàn thi
core.py              Điều khiển R6, tư thế, phép chiếu, phản hồi lò xo
engine/              anim.py và ease.py từ Town Story Engine
blender_scene.py     Dịch dữ liệu từng khung sang đối tượng và keyframe Blender
graphics.py          Giao diện Studio, avatar, tiến trình và thời gian
finish.py            Ghép hình, hiệu ứng, MP4 H.264 / AAC, kiểm tra bằng FFmpeg
score.py             Nhạc không lời và tiếng động theo mốc
inspect_plan.py      Kiểm tra thứ tự, số khung, tư thế và trạng thái hiển thị
reference/            Bản quy tắc V2 và 13 ảnh chụp do bạn cung cấp qua video gốc
timeline.csv         Mốc từng scene, bao gồm cả khung đầu và khung cuối

PHẠM VI KIỂM TRA
Bản MP4 xem trước 540 × 960 dùng OpenGL để kiểm tra chuyển động. Ảnh đại diện, ảnh bìa và các khung đối chiếu cho 25 góc máy dùng Blender Cycles. Hai cách kết xuất dùng cùng dữ liệu chuyển động và góc máy. Ánh sáng, bóng, rìa vật thể và chất liệu trong bản Cycles có thể khác bản xem trước. Dự án đặt sẵn 1080 × 1920. Chưa kết xuất trọn phim 1080 trên máy này.

NGUỒN
Mô hình nhân vật, trang phục, biểu cảm, mã chuyển động, âm thanh, phông Montserrat và chất liệu từ town-story-engine-main.zip trên Google Drive do bạn cung cấp. Các cảnh được viết cho V2 bằng Python/bpy. Phần điều khiển Blender là mã riêng để đáp ứng chia đôi màn hình và 30 fps. Không cần cài Roblox, mua phần mềm hoặc gọi dịch vụ giọng đọc.
Mã gốc Town Story Engine theo engine/LICENSE. Vật phẩm Roblox giữ điều khoản của Roblox và người tạo. Không phân phối lại âm thanh thô để bán. Xem assets/sfx/LICENSES.md, assets/textures/LICENSES.md và các tệp giấy phép phông trong assets/fonts. Phông DejaVu Sans Bold bổ sung chữ ắ cho Bắp. Sử dụng ảnh giao diện từ video tham chiếu làm đạo cụ trong truyện, không phải bằng chứng số liệu kênh có thật.
