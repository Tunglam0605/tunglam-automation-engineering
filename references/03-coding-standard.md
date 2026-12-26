# Coding Standard — chi tiết phong cách Tùng Lâm Automation

Đây là quy chuẩn trình bày và readability, không phải lý do đổi semantics. Áp dụng cho C/C++ viết tay; theo convention framework hiện hữu khi cần. Giữ tên public API, ABI, field order, enum value, macros/conditional compilation và dữ liệu serialized. Các ví dụ là minh họa style, không phải firmware sẵn sàng chạy.

## 1. File và phân nhóm

### Khối Doxygen đầu file thư viện (STYLE-06)

Khi tạo hoặc chuẩn hóa thư viện C/C++ viết tay, đặt một khối duy nhất ở đầu **từng** file nguồn và header (`.c`, `.h`, `.cpp`, `.hpp` và đuôi tương đương). Đặt trước `#include`, `#pragma once` hoặc `#ifndef`. Giữ khung 80 cột và căn thẳng các giá trị như mẫu. Để một dòng trống sau khối.

```c
/**
  ******************************************************************************
  * @file    Laser_OTA_MUX.c
  * @author  TungLamAutomation
  * @version V1.0.0
  * @date    23-November-2026
  * @brief   Xử lý OTA cục bộ cho Boot8, giữ giao thức truyền của Factory v12.
  ******************************************************************************
  * @attention
  * Copyright (c) 2026 TungLamAutomation. All rights reserved.
  * This software is provided AS-IS unless covered by a project LICENSE.
  ******************************************************************************
  */

#include "Laser_OTA_MUX.h"
```

- `@file` ghi đúng tên file, cả phần mở rộng và chữ hoa/thường. Viết `@brief` ngắn gọn bằng tiếng Việt theo quy ước dự án. Mô tả giao diện công khai trong header và phần xử lý trong source. Xem ví dụ `.h` ở mục 5.
- Với thư viện cá nhân mới, mặc định dùng `TungLamAutomation` và `V1.0.0` nếu dự án chưa quy định. Dùng phiên bản thực của thư viện khi có. Ghi ngày tạo thực theo `DD-Month-YYYY` với tên tháng tiếng Anh và năm bản quyền tương ứng. Không sao chép ngày, năm hay tên file mẫu.
- Ưu tiên tác giả, chủ sở hữu và giấy phép do dự án quy định. Chỉ dùng nội dung `@attention` mẫu cho mã cá nhân phù hợp. Giữ nguyên thông báo bản quyền, SPDX và vị trí bắt buộc của chúng. Không tự gán tác giả hoặc bản quyền cho mã có sẵn của người khác.
- Nếu đã có khối đầu file, bổ sung tại chỗ trong phạm vi được giao. Giữ ngày tạo và phiên bản có căn cứ, không tự tăng phiên bản khi sửa comment. Không bịa dữ liệu còn thiếu. Bỏ qua mã vendor, mã sinh tự động và file ngoài phạm vi.

### Bố cục file

Với file C/C++ quan trọng khác, ghi `@file` và `@brief` tiếng Việt nêu trách nhiệm. Header có include guard hoặc `#pragma once` theo project. Include rõ ràng, ưu tiên header của module trước; không tự sắp lại include phụ thuộc thứ tự vendor. Không expose implementation private.

Trong `.h`: includes → macros/constants → enum/struct/type → public API (chia nhóm chức năng). Trong `.c`: includes → constants/private types → module state/context → private helpers → public APIs hoặc thứ tự module đang dùng nếu rõ ràng. Tách nhóm bằng dòng trống và tiêu đề ngắn. Không gom tất cả enum/struct vào global header; đặt tại module owner/shared interface thích hợp.

## 2. Định dạng cơ bản

- 4 spaces, không tab; UTF-8 có dấu, LF nếu toolchain hỗ trợ, newline cuối file. Với Keil/ARMCC cũ kiểm tra encoding trước khi chuyển. Không đổi encoding vendor/generated hàng loạt.
- Allman cho khối nhiều lệnh: brace mở/đóng trên dòng riêng. Không biến đổi macro hoặc conditional compilation thiếu kiểm chứng.
- Hàm, `if`, `for`, `while`, `case` chỉ có một lệnh và vừa 120 cột: viết một dòng, không thêm `{}`. Dài hơn thì lệnh xuống dòng, thụt 4 cột. Giữ `{}` khi có comment bên trong hoặc nhánh khác của chuỗi `if/else` cần `{}`.
- Các `if` một dòng liền nhau: căn thẳng cột điều kiện, hành động, comment. Điều kiện dài: đặt tên bằng `const bool` hoặc tách mỗi dòng một ý, để nhìn từ trên xuống thấy ngay hành động.
- Mỗi khai báo một dòng, không gom `float kp,ki,kd;`. Nhóm biến theo trách nhiệm và tách nhóm bằng dòng trống. Một dòng trống giữa các hàm và nhóm xử lý lớn. Logic chọn kết quả theo điều kiện: xem [08-decision-table-style.md](08-decision-table-style.md).
- Khoảng trắng sau dấu phẩy; không có khoảng trắng trước dấu phẩy; có khoảng trắng quanh `=`, `+`, `-`, `*` (toán tử nhân), `/`, so sánh, logic. Không chèn khoảng trắng vô nghĩa trong `foo(...)`, `arr[i]`, `obj.field`. Với pointer thống nhất `const char *name` nếu project không quy định khác.
- Căn thẳng cột `=` trong nhóm khai báo khởi tạo, designated initializer, nhóm gán liên tiếp có ý nghĩa. Căn thẳng trailing comment `//` theo nhóm, và nếu hợp lý cột tên biến trong struct/enum. Không căn cả file xuyên nhóm hay kéo dòng quá dài. Dấu phẩy đặt cuối dòng initializer/enum; mỗi field một dòng cho bảng cấu hình dài. Ưu tiên 100–120 cột tùy convention, nếu cần chuyển comment dài lên trước dòng.
- Không sử dụng việc căn lề như thước đo correctness. Formatter phải được kiểm tra version; xem mẫu trong assets, điều chỉnh nếu project có config. Chạy format check sau khi sửa, đọc diff thực tế; không auto-align làm thay semantics macro/string/protocol.

## 3. Naming và dữ liệu

Tên có module + hành động (`BSP_Wheels_SetSpeed`, `Logic_ProcessEvent`, `Control_Update`) hoặc snake_case nhất quán theo framework; giữ convention/API dự án. Không tên mơ hồ như `data1`, `flag2`, `run3` nếu chưa có nghĩa. Dùng `static` cho private, `const` khi không sửa, enum cho state/mode/event/error, struct cho config/context/measurement/setpoint/snapshot. Tách immutable config khỏi runtime state khi có lợi. Tránh global tùy tiện và magic number; compile-time/runtime/board/persistent config phân biệt rõ. Literal hiển nhiên không cần macro vô nghĩa.

## 4. Comment tiếng Việt

Bắt buộc comment meaningful, không dịch từng toán tử:
- Từng trường struct/enum nghiệp vụ, macro cấu hình, biến module/global/static; ghi ý nghĩa, đơn vị, range, sentinel và ownership/context khi cần. Comment bên phải, căn theo nhóm.
- Biến local quan trọng: setpoint, timestamp, timeout, index phần cứng, buffer, handle, error, state transition, ISR/IPC, phép biến đổi đơn vị. Comment biến vòng lặp `i/j` chỉ khi index có semantics riêng.
- Public API: contract, input/output, đơn vị, return/error, side effect, thread/ISR safety, caller ownership nếu relevant. Mỗi hàm private phức tạp có mô tả mục đích. Không thêm Doxygen dài cho getter đơn giản nếu comment một dòng đủ.
- `switch-case`: nêu vai trò pha/trạng thái, điều kiện chuyển pha quan trọng. `if/else`: giải thích lý do kiểm tra nghiệp vụ, timeout, recovery, interlock, validation, lỗi, không comment cơ học các nhánh hiển nhiên.
- ISR/critical section: nói rõ điều gì bảo vệ, lock order, hành vi không được blocking. Giữ cảnh báo phần cứng cũ và dịch chính xác nếu cần.
- Không viết comment khẳng định RPM, latency, safety certification nếu chỉ là giá trị lệnh hoặc chưa đo. Comment phải đúng implementation; cập nhật khi logic thay đổi. Không đổi chuỗi HTTP/log/JSON/format frame vì muốn Việt hóa comment.

## 5. Mẫu chuẩn

```c
/**
  ******************************************************************************
  * @file    wheel_control.h
  * @author  TungLamAutomation
  * @version V1.0.0
  * @date    23-November-2026
  * @brief   Kiểu dữ liệu và giao diện điều khiển bánh xe.
  ******************************************************************************
  * @attention
  * Copyright (c) 2026 TungLamAutomation. All rights reserved.
  * This software is provided AS-IS unless covered by a project LICENSE.
  ******************************************************************************
  */

#pragma once

#include <stdint.h>

#define CONTROL_PERIOD_US    1000U   // Chu kỳ điều khiển danh định (us).
#define COMMAND_TIMEOUT_MS    300U   // Thời hạn hiệu lực lệnh (ms).

typedef enum
{
    VEHICLE_STATE_STOPPED = 0,       // Chưa cấp quyền chuyển động.
    VEHICLE_STATE_RUNNING,           // Đã cấp quyền vận hành.
    VEHICLE_STATE_FAULT,             // Lỗi đang được chốt.
    VEHICLE_STATE_ESTOP              // Dừng khẩn cấp, cần reset hợp lệ.
} VehicleState_t;

typedef struct
{
    float vx;                       // Vận tốc dọc (m/s).
    float vy;                       // Vận tốc ngang (m/s).
    float wz;                       // Vận tốc góc (rad/s).
    uint32_t timestamp_ms;          // Mốc nhận lệnh (ms), cùng timebase.
} VelocityCommand_t;

typedef struct
{
    float kp;                       // Hệ số tỉ lệ.
    float ki;                       // Hệ số tích phân.
    float kd;                       // Hệ số vi phân.

    float integral;                 // Trạng thái tích phân.
    float last_error;               // Sai lệch chu kỳ trước.
    float output;                   // Đầu ra điều khiển đã giới hạn.
} PID_Controller_t;

// Cập nhật thuật toán trong một tick; caller sở hữu context và đồng bộ.
void Control_Update(PID_Controller_t *pid, float dt_s);
```

Ví dụ khởi tạo nhiều trường (căn theo nhóm):

```c
static PID_Controller_t wheel_pid =
{
    .kp         = 1.20f,
    .ki         = 0.05f,
    .kd         = 0.01f,

    .integral   = 0.0f,
    .last_error = 0.0f,
    .output     = 0.0f
};
```

Ví dụ xử lý quyền vận hành, chỉ minh họa pattern (cơ chế safety/driver phải được triển khai thực tế):

```c
// Lệnh hết hạn phải khóa đầu ra, không chờ Logic Center xử lý event.
if (command_expired)
{
    Control_InhibitOutput();
    Logic_ReportTimeout();
    return;
}

switch (state)
{
    case VEHICLE_STATE_STOPPED:
        // Chỉ cấp quyền khi interlock hợp lệ và có yêu cầu START mới.
        break;

    case VEHICLE_STATE_RUNNING:
        // Thực thi setpoint còn hiệu lực; safety path có thể chặn đầu ra.
        break;

    case VEHICLE_STATE_ESTOP:
        // Nhả E-STOP không tự khởi động lại.
        break;

    default:
        // Trạng thái lỗi/không hợp lệ: ưu tiên trạng thái an toàn.
        break;
}
```

## 6. Style pass có kiểm chứng

Rà tất cả file thuộc phạm vi người dùng yêu cầu, cả header và source. Tách declaration nhiều biến khi không ảnh hưởng type/qualifier/scope/initialization. Kiểm tra comment thật sự thẳng hàng và rõ nghĩa bằng cách đọc code sau formatter; tránh báo 100% nếu chưa rà. Với JS/Python/HMI dùng formatter native (không ép Allman), vẫn giữ naming/ownership/comment rõ. Không đổi vendor/generated/dependencies hay file ngoài scope. Chạy build/test sau thay đổi style vì chèn brace, macro, scope, `__LINE__` hoặc code generator vẫn có thể gây khác biệt. Không coi binary hash khác vì timestamp/debug metadata là bằng chứng thay đổi hành vi hoặc ngược lại.

## 7. Quy định V2
STYLE-01..06 và TEST-02 là gate bắt buộc; STYLE-07 là SHOULD, áp dụng khi đủ điều kiện ở `08-decision-table-style.md`. Khi yêu cầu chuẩn hóa toàn dự án, lập inventory tất cả handwritten source/header, kiểm toàn bộ comment theo mục 4, căn lề theo nhóm, API contract và branch quan trọng. Ghi file:line cho deviation; chạy formatter tương thích và đọc diff. Không dùng formatter hoặc audit script làm bằng chứng duy nhất cho semantic style.
