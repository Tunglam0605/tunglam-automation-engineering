# Quy tắc theo nền tảng

Chỉ đọc mục liên quan; kiểm tra version toolchain/SDK thực tế và tài liệu chính thức nếu phụ thuộc API/standard thay đổi. Không migrate nền tảng chỉ để "native" hơn khi không có yêu cầu.

## STM32 / CubeMX / Keil / HAL / SPL

- Kiểm tra target MCU, `.ioc`, clock tree, pin mapping, GPIO mode/pull/active level, timer prescaler/ARR/encoder/PWM, DMA stream/request, IRQ priority, startup/linker/scatter file, Flash/RAM. Không chỉ nhìn config generator: đối chiếu implementation khởi tạo thực.
- Bảo toàn vùng USER CODE, không sửa generated code ngoài điểm mở rộng có chủ đích. Tách App khỏi board-specific code. HAL/SPL/register được chọn theo baseline/constraint, không trộn tùy tiện; nếu register cần thiết giải thích lý do và phụ thuộc silicon.
- Nhiều board: dùng chung application/algorithms, BSP/board mapping riêng, chọn target tại build. Không giả định STM32F4 và H7 giống về clock, cache/DMA, memory region, alignment, IRQ, toolchain. Kiểm tra DMA coherency/cache trên MCU có D-cache nếu dùng.
- Khi dùng Keil/CubeMX giữ project target hợp lệ, include path/source group/linker và encoding. So sánh map/size, ABI ARMCC/GCC nếu có serialized data hoặc interface binary. Không tự thay compiler làm mất khả năng build hiện tại.
- Serial/CAN/RS485/USB CDC/micro-ROS: gateway chuẩn hóa frame/command, timeout và telemetry; không bypass Logic Center. Đánh giá RAM/Flash và timing trước khi thêm micro-ROS, chọn target phù hợp thay vì ép mọi board.

## FreeRTOS

Rà task creation, priority, stack units, scheduler tick, ISR API, tick wrap, port config, memory allocation, watchdog. Dùng queue cho command/event, latest snapshot cho state/setpoint, mutex đúng ownership, notification/semaphore đúng ngữ nghĩa. Không giữ mutex qua blocking bus nếu gây deadline miss. Dùng `vTaskDelayUntil`/`xTaskDelayUntil` theo version khi phù hợp, đo thực tế. Không tăng tick rate tùy tiện; 1 kHz control không tự yêu cầu toàn hệ thống tick 1 kHz nếu dùng timer phù hợp.

## Zephyr RTOS

Migration theo 2 bước: behavior parity trước, native optimization sau. Tận dụng West/Manifest, CMake, Kconfig, Devicetree/Pinctrl, device driver model, kernel services, subsystems, logging, shell, Ztest. Không chỉ đổi tên API FreeRTOS thành Zephyr. Tách board overlay, app config, custom driver có trách nhiệm rõ; dùng driver native khi phù hợp, kiểm tra device readiness. Kiểm tra startup/clock/IRQ, thread priority và cooperative/preemptive semantics, workqueue blocking, IPC, tick timebase, flash layout/bootloader. Đối chiếu old/new protocol, binary storage/ABI, error codes và behavior vận hành bằng regression matrix. Không thay API công ty/định dạng persisted data nếu chưa có migration plan.

## ESP32 / ESP-IDF / Arduino

Ưu tiên ESP-IDF Component Architecture đúng dependency (`idf_component_register`, include public/private, CMake/Kconfig). `main` làm composition root/entry point; tách Logic/Control/BSP/Settings/Transport/Services khi cần, không tạo 10 component cho demo nhỏ. Arduino giữ framework/convention nếu baseline đang chạy; chuyển ESP-IDF phải có lý do và parity plan.

Kiểm tra pin strapping, input-only/pull-up, mức logic, LEDC/RMT/PCNT/ADC, interrupt, Wi-Fi/BLE scheduling, task affinity, NVS/partition/OTA. Phân biệt phiên điều khiển và xác thực; STOP phải theo contract safety, không tự gia hạn session stale. Wi-Fi recovery/provisioning/OTA không được chiếm control loop. Kiểm tra 4 MB/slot size thật, không hard-code theo board khác. Tách cấu hình mạng local khỏi Git; không đưa token/password vào log hoặc image phát hành.

WebUI: giữ API/JSON/session semantics; nếu người dùng yêu cầu giao diện, thiết kế theo người vận hành, không lộ thuật ngữ công nghệ không cần thiết. Chỉ hiển thị trạng thái/action có thật. Giữ responsive, validation, error/connection state; không cho UI bypass quyền vận hành. HTML/CSS/JS dùng convention native, không ép Allman.

## ROS 2 / SBC / Robotics

Thiết kế node graph theo ownership: perception, localization, planner, command arbitration, base control, MCU bridge, safety, telemetry. Topic/Service/Action chọn theo ngữ nghĩa; xác định QoS history/depth/reliability/durability, namespace, TF tree/frame convention, time sync, timestamp, sequence, freshness, lifecycle. Không cho nhiều node publish lệnh actuator không arbitration. Controller trên MCU vẫn giữ safety/local timeout khi SBC mất kết nối. Phân biệt pose estimate, setpoint, cmd_vel và applied feedback. Kiểm tra unit, kinematics, sign, saturation, odom/IMU consistency; mô phỏng trước hardware nếu phù hợp, không đánh đồng simulation PASS với robot thực.

## PC/HMI, Python, dịch vụ và tích hợp công nghiệp

Tách presentation, domain/application, transport và persistence. UI thread không chạy network/serial blocking; worker/thread có lifecycle và graceful shutdown. Không hiển thị công nghệ lõi (MQTT, BLE, nội bộ protocol) nếu người vận hành không cần, nhưng tài liệu kỹ thuật phải rõ. Tách app cấu hình/bảo trì với app chỉ quan sát khi quyền khác nhau. Log lỗi có timestamp/diagnostics, không secrets. Giao thức MQTT/HTTP/Modbus/CANopen/RS485/VDA nếu dùng phải có contract, timeout, retry/idempotency, version và test; không đổi schema hoặc byte order tùy tiện.

## V2 — profile bắt buộc lựa chọn
Đối chiếu [reference architectures](../platforms/REFERENCE_ARCHITECTURES.md) trước khi thiết kế/refactor đáng kể. Chọn SMALL/STANDARD/COMPLEX theo trách nhiệm thực tế, không theo số dòng. Với ESP-IDF STANDARD, phân core/tasks/domain/services/protocols/transport/config và board/bus/device drivers theo chức năng đang có trong component native. Không dùng cây Arduino legacy làm include root mặc định cho native app. Giữ CMake public/private đúng phạm vi, không tạo component/task dư thừa. Các nền tảng khác giữ quy ước native, generated code và compatibility.
