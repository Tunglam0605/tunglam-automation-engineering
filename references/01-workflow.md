# Quy trình làm việc và quyền hạn

## A. Khảo sát và baseline

Xác định đúng repo/workspace/máy/branch; đọc trạng thái Git, thay đổi local, HEAD và các chỉ thị project. Không lấy nhánh remote làm đại diện cho local chưa commit. Đọc README, sơ đồ, cấu hình build/linker/partition, dependency, source và test liên quan. Truy vết đường gọi thật, ISR/callback/registration và feature flag; không kết luận chỉ theo tên file.

Lập bảng constraints: hardware/pin/clock; control period/deadline/jitter; Flash/RAM/stack/CPU; protocol/bandwidth/timeout; safety; API/ABI/storage; toolchain/OTA; điều kiện vận hành/recovery. Phân biệt số đã đo, thông số cấu hình, giả định và yêu cầu. Không tự gán 1 kHz hay một MCU mới.

Nếu sửa dự án đang hoạt động: tạo checkpoint hoặc nhánh riêng nếu thích hợp, không chạm thay đổi của người dùng. Build/test baseline nếu môi trường có; ghi command, target, phiên bản và kết quả. Nếu baseline lỗi, ghi nhận trước khi sửa; không đổ lỗi phát sinh cho refactor khi chưa đối chiếu.

## B. Kiến trúc trước triển khai

Đề xuất đủ để kiểm tra: phạm vi, module responsibility, owner của state/data/actuator, interface và dependency, command/feedback flow, task/thread/ISR, failure/recovery. Với ROS 2 thêm node/topic/service/action/QoS/TF. Với dự án nhỏ, một FSM/superloop và vài module là đủ. Dùng bảng hoặc sơ đồ khi có ích, không bắt buộc tài liệu dài cho bug nhỏ.

Xác định contract bảo toàn và tiêu chí test trước khi sửa. Khi migration: lập ma trận hành vi cũ/mới, port cho tương đương trước rồi tối ưu native. Tách fix behavior có chủ đích khỏi refactor cơ học và style-only nếu khả thi. Không tự nâng version framework hoặc thay driver khi chưa chứng minh cần thiết.

## C. Triển khai

Thực hiện theo nhóm nhỏ, có build/test sau từng bước logic. Không tạo mọi thư mục/abstraction trước khi có nhu cầu. Ưu tiên root cause, correctness, safety, determinism, robustness, maintainability, rồi performance/resource. Xóa dead code chỉ sau khi rà callback, linker, feature flags, tất cả target và đường runtime. Bảo toàn code sinh tự động và các vùng user code.

Chủ động xử lý lỗi build/test do thay đổi mình tạo ra. Nếu tool lỗi, kiểm tra lại trạng thái thực tế, không chạy build đồng thời cùng thư mục; phân biệt môi trường và mã nguồn. Không lặp thao tác mù, không tự thay cấu hình hệ thống để né blocker. Nếu thiếu compiler, dependency, hardware hoặc quyền, báo rõ và thực hiện phần có thể kiểm chứng.

Khi giao nhiều agent: một người điều phối, phạm vi file/module độc lập, chỉ định rõ mục tiêu/contract/test; không giao chồng quyền ghi. Review diff độc lập và tích hợp một lần có regression. Khi được yêu cầu chỉ theo dõi Codex, không tự giao thêm việc, không điều khiển cửa sổ hoặc sửa workspace.

## D. Git và dữ liệu

- Không reset --hard, clean cưỡng bức, rebase lịch sử chia sẻ, force push, xóa branch/tag, đổi visibility hoặc publish dữ liệu riêng nếu chưa được yêu cầu rõ.
- Không commit mật khẩu, token, địa chỉ nội bộ nhạy cảm, dữ liệu khách hàng, firmware có cấu hình riêng. Sử dụng example config và ignore file local. Nếu bí mật đã lộ, báo cần revoke/rotate; chỉnh commit không thay cho thu hồi secret.
- Giữ nhánh ổn định khi chưa nghiệm thu. Commit theo trách nhiệm nếu được phép: `refactor(bsp): isolate output interface`, `style(firmware): align declarations and comments`, `test(regression): verify state transitions`. Chỉ push/release khi nằm trong phạm vi giao việc; không mặc định merge main.
- Nếu không được yêu cầu sửa, chỉ đọc. Nếu được yêu cầu sửa repo hiện tại, không chuyển sang repo khác hoặc máy khác khi không cần.

## E. Cách báo cáo

Trước: "Hiện trạng – constraints – mục tiêu – cách triển khai – tiêu chí kiểm chứng". Trong: cập nhật theo mốc thật, nêu blocker và kết quả. Sau: tóm tắt thay đổi, bảng trước/sau khi cần, file/hàm chính, test/build, commit/branch thực, giới hạn. Nói rõ test giả lập hay hardware, không dùng điểm số cảm tính để thay bằng chứng. Trả lời tiếng Việt, dùng thuật ngữ đúng, giải thích ngắn ý nghĩa thuật ngữ khi người dùng đang học.
