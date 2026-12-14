# Reference architecture theo nền tảng

## Chọn quy mô trước code

- SMALL: một luồng nghiệp vụ đơn giản, ít interface; App/BSP/Lib có thể đủ. Ghi lý do.
- STANDARD: có nhiều nhóm trách nhiệm độc lập (ví dụ RTC + SD + audio + network + nghiệp vụ), nhiều transport, persisted state hoặc RTOS nhiều task. Phải có nhóm thư mục rõ cho từng trách nhiệm đang tồn tại.
- COMPLEX: nhiều target/board, nhiều subsystem hoặc robot công nghiệp, safety, nhiều nguồn lệnh. Tách rõ domain/control/platform/middleware/boards/tests, contracts và integration.
- Không phân loại chỉ theo LOC. Nâng profile khi trách nhiệm/dependency/timing thực tế yêu cầu. Không tạo thư mục cho chức năng không có. Chỉ chọn một folder hoặc component nếu có lợi ích về ownership, reuse hoặc build visibility.

## ESP-IDF STANDARD (ví dụ thiết bị điểm danh / IoT)

```text
firmware/espidf/
  main/                         # app_main, entry/composition
  components/
    attendance/                 # tên domain tùy dự án
      core/                     # composition, logic center
      tasks/                    # RTOS entry, scheduling
      domain/                   # pure state, rule, types
      services/                 # enrollment, storage, time, audio, feedback
      protocols/                # PC command, MQTT message contract
      transport/                # USB/UART adapter, TCP, Wi-Fi, MQTT client
      config/                   # app/task configuration
      include/                  # chỉ public headers nếu có consumer ngoài
      CMakeLists.txt
    attendance_bsp/
      board/                    # mapping, board init
      bus/                      # shared I2C/SPI/UART ownership
      drivers/                  # fingerprint, DS3231, OLED, SD, I2S output
      include/bsp/              # hardware facade, không expose handle
      CMakeLists.txt
  CMakeLists.txt
  sdkconfig.defaults
  partitions.csv
shared/                         # pure protocol/algorithm dùng chung với legacy/PC
tests/
tools/
docs/
```

Tên thư mục snake_case là mặc định ESP-IDF; nếu repo đã chốt PascalCase thì giữ nhất quán. Không buộc đổi tên component hoặc public API. Service có thể là một cặp h/cpp trong services/; chỉ tạo subfolder khi cần. CMake dùng INCLUDE_DIRS cho public, PRIV_INCLUDE_DIRS/PRIV_REQUIRES khi phù hợp. Driver giao thức thiết bị nằm BSP/drivers hoặc component reusable; workflow đăng ký học sinh nằm service/domain. Shared bus có một owner, driver RTC/OLED độc lập. Domain không include SDK. MQTT client và Wi-Fi là network services/transport native, không ép vào BSP. State chỉ cập nhật qua Logic owner/transaction service cùng context. Callback chuyển event qua bounded queue/notification; không ghi state nghiệp vụ. Task config tập trung; không đổi stack/priority/core khi chưa có căn cứ.

## STM32 CubeMX / Keil

```text
App/
  Logic/
  Control/
  Sensors/
  Gateway/
  Services/
  Tasks/
Platform/
  BSP/
  Drivers/
  Boards/                      # F4/H7 mappings nếu nhiều board
Middleware/
Config/
Tests/
Docs/
Core/                          # generated CubeMX nếu có
Drivers/                       # vendor HAL/CMSIS nếu có
```

Giữ generated tree, USER CODE, .ioc, Keil groups/targets; một App chung nhiều board khi có yêu cầu. Control owns actuator API, Logic owns mode/state/setpoint, independent inhibit không cấp quyền chạy. Pin mapping ở BSP/Boards, không hard-code trong App. ISR tối thiểu, clock/IRQ/DMA/cache đúng target.

## Zephyr

```text
app/
  src/
    logic/
    control/
    services/
    protocols/
    tasks/
  include/
  CMakeLists.txt
  Kconfig
  prj.conf
boards/                         # board, overlay, pinctrl
drivers/                        # custom device model nếu thực sự cần
dts/bindings/
tests/                          # ztest
west.yml                        # nếu workspace quản lý manifest
```

Dùng native Devicetree, Kconfig, drivers/subsystems, kernel, west, ztest. Không tự tạo BSP duplicate Zephyr device model. Tách hardware policy khỏi domain. Migration parity trước native optimization; giữ wire/storage contract.

## ROS 2

```text
ros_ws/src/
  robot_description/
  robot_bringup/
  robot_interfaces/             # msg/srv/action nếu cần
  robot_control/
  robot_localization/
  robot_perception/
  robot_gateway/
  robot_safety/
```

Package theo ownership thực tế; không bắt buộc toàn bộ package nếu robot không có chức năng. Launch/config/tests theo package. QoS, TF, unit, timestamp, authority và arbitration rõ; MCU giữ local fail-safe.

## PC/HMI

```text
app/
  presentation/
  application/
  domain/
  transport/
  persistence/
  config/
tests/
assets/
docs/
```

UI không thực thi network/serial blocking trên UI thread; worker có lifecycle. Tách app quản trị/observer theo quyền. Không lộ công nghệ nội bộ không cần thiết cho người vận hành. Native Python/JS/Qt convention.

## Ngoại lệ

Với dự án legacy đang chạy, không move hàng loạt chỉ để giống mẫu. Lập mapping old → target, giữ public contracts, build/IDE, test paths; triển khai theo checkpoint. Nếu chưa được phép refactor thì báo deviation, không sửa. Với STANDARD/COMPLEX, cấu trúc phẳng chỉ chấp nhận khi có lý do kỹ thuật cụ thể và được ghi nhận theo ARCH-02; không dùng cụm 'framework native' thay bằng chứng.
