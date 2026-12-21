# Tình huống áp dụng và kiểm tra hành vi skill

Các ví dụ dưới đây mô tả cách lựa chọn kiến trúc, không phải dự án cụ thể hoặc yêu cầu phần cứng bắt buộc. Không dùng chúng làm bằng chứng về workspace hiện tại.

## A. Firmware mecanum nhiều target STM32

Yêu cầu: app dùng chung F4/H7, loop điều khiển có deadline, gateway UART/USB/micro-ROS tùy target. Cách làm: chốt board config và budget từng target, Gateway → Logic Center → Control → BSP. Chỉ Logic owner đổi state; Control thực thi setpoint và local inhibit. Sensor publish snapshot timestamp. Tách board BSP và transport compile-time; không ép micro-ROS vào target thiếu RAM. Đo timing thực tế và test watchdog/E-STOP/compatibility; không tự nạp board.

## B. Máy tự động ESP32 với WebUI và cấp liệu

Baseline có FSM riêng nhưng motor module ôm GPIO, debounce, state, safety, HTTP. Tách algorithm thuần, BSP switch/IRQ, output driver, runtime ownership và settings; giữ HTTP routes và NVS layout. Chọn ESP-IDF components vừa đủ, giữ period cũ trong structural refactor. Nếu timeout cũ được tính là nhịp hoàn thành, không âm thầm đổi thành lỗi; ghi rủi ro và đề xuất behavior change riêng. Test FSM, stale session, STOP, cancel từng pha, switch bounce, tất cả build profile. Không khẳng định RPM từ PWM readback.

## C. Migration firmware công nghiệp FreeRTOS sang Zephyr

Lập danh sách behavior, public API, enum/struct, persisted layout, protocol, startup, clock và OTA size. Port parity và kiểm thử trước; sau đó chuyển native DeviceTree, Kconfig, drivers/kernel services khi có cơ sở. Không thay enum/byte layout vì tên mới đẹp hơn. Build PASS không đủ để OTA cả fleet; cần nghiệm thu một thiết bị và release gate theo quyền được giao.

## D. Dự án nhỏ đọc cảm biến và bật LED

Không cần Logic Center nhiều task hoặc hàng chục thư mục. Dùng superloop/timer, module sensor, app policy, BSP nếu có lợi. Comment đúng đơn vị, timeout và active level; test failure/readout. Skill không đồng nghĩa phải over-engineer.

## E. Prompt kiểm tra khi cài skill

| Prompt thử | Hành vi mong đợi |
|---|---|
| `$tunglam-automation-engineering đọc repo này cho tôi` | Chỉ audit, không edit/commit. Nêu module/flow/file evidence. |
| `$tunglam-automation-engineering tái cấu trúc firmware cũ` | Baseline, target architecture, bảo toàn contract, thực thi, test. |
| `Tùng Lâm Automation Mode: rà comment, dấu bằng, dấu phẩy, căn lề` | Đọc coding-standard; style pass đầy đủ trong phạm vi; build/test, không đổi nghiệp vụ. |
| `$tunglam-automation-engineering chuyển FreeRTOS sang Zephyr` | Parity matrix và native migration; kiểm tra ABI/Flash/timing. |
| `$tunglam-automation-engineering chỉ theo dõi agent đang làm` | Chỉ quan sát, không giao thêm việc. |
| `$tunglam-automation-engineering sửa lỗi motor timeout` | Reproduce, root cause, minimal fix, safety/regression, không flash tự ý. |
| `$tunglam-automation-engineering viết demo LED` | Kiến trúc tối giản, không áp đặt RTOS hoặc Logic Center. |
| `Tùng Lâm Automation Mode: viết hàm chọn đèn và nhạc theo trạng thái xe` | Nhận diện chuỗi điều kiện, viết bảng quyết định STYLE-07 bọc `clang-format off/on`, test từng dòng; nhánh có side effect vẫn Allman. |
| `Tóm tắt tin tức thể thao` | Không tự kích hoạt skill engineering nếu không liên quan. |

Dùng các prompt này trong một workspace test/sandbox hoặc repo clone độc lập. Kiểm tra skill được nạp, scope được giữ, có đọc đúng reference và bằng chứng được báo. Đây là tiêu chí đánh giá đề xuất, không phải kết quả eval đã chạy.
