# Phong cách bảng quyết định (STYLE-07)

Mục tiêu: khi một đoạn logic chỉ **chọn kết quả theo điều kiện**, viết thành bảng để đọc một lượt và đối chiếu từng dòng với yêu cầu nghiệp vụ. Thêm hoặc bớt một điều kiện chỉ là thêm hoặc bớt một dòng, diff ngắn, thứ tự ưu tiên nhìn thấy ngay. Đây là cách trình bày; không được đổi hành vi, thứ tự ưu tiên hay timing.

## 1. Khi nào dùng

Dùng khi đủ cả bốn điều kiện:

1. Có từ 3 nhánh trở lên cùng hình dạng, mỗi nhánh chỉ chọn một kết quả: `return` một giá trị hoặc struct, gán cùng một biến, hoặc gọi cùng một hàm với tham số khác.
2. Thứ tự ưu tiên chính là thứ tự dòng: dòng đúng đầu tiên thắng.
3. Điều kiện chỉ đọc dữ liệu (snapshot, biến cờ), không side effect, không blocking, và an toàn không phụ thuộc short-circuit (ví dụ kiểm NULL rồi mới đọc con trỏ).
4. Sau khi căn, mỗi dòng không quá 160 cột.

Không dùng, viết Allman bình thường theo STYLE-01 khi:

- Nhánh có nhiều câu lệnh hoặc có side effect.
- Đường ISR, critical section, interlock/safety, timeout/recovery cần giải thích từng bước.
- Điều kiện gọi hàm chậm hoặc phụ thuộc thứ tự gọi.
- Chỉ có 1–2 nhánh.

## 2. Bước 1: đặt tên điều kiện

Gom các điều kiện dùng lại thành khối `const bool` ngay đầu hàm.

- Tên theo nghiệp vụ (`turningLeft`, `goingStraight`), không dùng `flag1`.
- Căn thẳng dấu `=` cả khối, căn thẳng comment `//` cả khối; mỗi cờ có một comment ngắn.
- Điều kiện nhiều dòng: `||` hoặc `&&` đặt đầu dòng tiếp theo, thẳng cột với toán hạng đầu tiên; comment đặt ở dòng cuối.
- Cờ được tính hết một lần, kể cả khi dòng đầu bảng đã đủ để thoát. Vì vậy chỉ đưa vào cờ những điều kiện đọc thuần. Điều kiện gọi hàm có side effect hoặc tốn thời gian (ví dụ `ServiceRequested()`) giữ nguyên trong dòng bảng để bảo toàn short-circuit và thứ tự gọi.
- Đọc từ một snapshot nhất quán, không đọc lại biến dùng chung giữa các dòng bảng.

## 3. Bước 2: viết bảng

1. Bọc bảng bằng `// clang-format off` và `// clang-format on`. Mẫu `assets/clang-format.example` có `InsertBraces` và cấm `if` ngắn một dòng, nên không bọc thì formatter sẽ viết lại bảng và `audit_project.py` báo FAIL.
2. Một comment `/* ... */` nêu luật: dòng đúng đầu tiên thắng, thứ tự dòng là thứ tự ưu tiên.
3. Một dòng tiêu đề cột bằng `//`: Điều kiện, các cột kết quả, Giải thích. Căn đúng cột với các dòng bên dưới.
4. Mỗi dòng là `if (điều_kiện)` đệm cho đều, rồi `return (Kiểu_t){ a, b };`, rồi `// giải thích`. Một câu lệnh, không brace. Đây là ngoại lệ duy nhất của STYLE-01 và chỉ áp cho dòng bảng.
5. Căn thẳng bốn cột: chữ `return`, từng giá trị trong `{}` (đệm sau dấu phẩy), dấu `};` và dấu `//`.
6. Điều kiện cụ thể đặt trước điều kiện chung (ví dụ `estop && qrJustRead` trước `estop`). Dòng trên che dòng dưới là có chủ ý và comment phải cho thấy điều đó.
7. Dòng mặc định nằm cuối, không có `if`. Đặt `return` ngang lề với `if` và đệm khoảng trắng để các cột phía sau vẫn thẳng với bảng. Không thụt `return` sâu xuống cột của bảng, vì GCC với `-Wall` báo `-Wmisleading-indentation`.
8. Comment giải thích bằng tiếng Việt, nêu nghiệp vụ hoặc lý do; không dịch toán tử.
9. Không tab, không khoảng trắng thừa cuối dòng.
10. Dòng vượt 160 cột: rút gọn tên hoặc đưa thành cờ. Vẫn quá dài thì quay lại Allman.

Ví dụ (đã build với `gcc -std=c99 -Wall -Wextra -Wpedantic -Werror` và chạy test từng dòng):

```c
// Chọn đèn và nhạc từ trạng thái xe; chỉ đọc snapshot, không có side effect.
Notification_t Notification_Select(const VehicleInfo_t *info)
{
    const bool turningLeft   = info->rotate == ROTATE_LEFT;                // Quay trái
    const bool turningRight  = info->rotate == ROTATE_RIGHT
                            || info->rotate == ROTATE_REVERSE;             // Quay phải hoặc quay ngược
    const bool goingStraight = info->rotate == ROTATE_STRAIGHT;            // Đi thẳng
    const bool qrJustRead    = info->newQrWhenEstop;                       // Vừa đọc QR mới khi đang dừng khẩn cấp

    const MusicCondition_t workingMusic = MUSIC_RUNNING;                   // Nhạc khi đang chạy thường

    // clang-format off
    /* Dòng đúng đầu tiên thắng: thứ tự dòng chính là thứ tự ưu tiên. */
    //  Điều kiện                                             Đèn              Nhạc                 Giải thích
    if (info->pi == PI_NOT_WORK)     return (Notification_t){ LED_PI_OFFLINE,  MUSIC_NONE    };  // Pi không hoạt động
    if (info->pi == PI_NO_INTERNET)  return (Notification_t){ LED_NO_INTERNET, MUSIC_NONE    };  // Pi mất kết nối Internet
    if (info->estop && qrJustRead)   return (Notification_t){ LED_ESTOP_QR,    MUSIC_ESTOP   };  // Dừng khẩn cấp, báo xanh khi vừa đọc QR mới
    if (info->estop)                 return (Notification_t){ LED_ESTOP,       MUSIC_ESTOP   };  // Dừng khẩn cấp, sáng đỏ
    if (info->warning)               return (Notification_t){ LED_WARNING,     MUSIC_WARNING };  // Laser báo vùng dừng
    if (turningLeft)                 return (Notification_t){ LED_LEFT,        workingMusic  };  // Quay trái
    if (turningRight)                return (Notification_t){ LED_RIGHT,       workingMusic  };  // Quay phải hoặc quay ngược
    if (goingStraight)               return (Notification_t){ LED_STRAIGHT,    workingMusic  };  // Đi thẳng
    return                                  (Notification_t){ LED_OFF,         MUSIC_NONE    };  // Các trạng thái còn lại, tắt đèn và nhạc
    // clang-format on
}
```

## 4. Trước và sau

Trước, kiểu Allman, ba nhánh chiếm 15 dòng và phải đọc từng khối để biết ưu tiên:

```c
if (info->estop)
{
    return (Notification_t){ LED_ESTOP, MUSIC_ESTOP };
}

if (info->warning)
{
    return (Notification_t){ LED_WARNING, MUSIC_WARNING };
}

if (turningLeft)
{
    return (Notification_t){ LED_LEFT, workingMusic };
}
```

Sau, ba dòng trong bảng ở mục 3: cùng hành vi, cùng thứ tự, nhìn dọc là đối chiếu được.

## 5. Biến thể cùng tinh thần

**Bảng tra `static const`** thay cho `switch-case` chỉ trả hằng số. Dùng designated initializer, một dòng một mục, có tiêu đề cột:

```c
// clang-format off
//  Mã lỗi               Đèn          Nhạc                 Giải thích
static const Notification_t FAULT_TABLE[FAULT_COUNT] =
{
    [FAULT_NONE]     = { LED_OFF,     MUSIC_NONE    },  // Không có lỗi
    [FAULT_OVERLOAD] = { LED_WARNING, MUSIC_WARNING },  // Quá tải, cảnh báo
    [FAULT_ESTOP]    = { LED_ESTOP,   MUSIC_ESTOP   }   // Dừng khẩn cấp
};
// clang-format on
```

Kiểm tra `index < FAULT_COUNT` trước khi tra; mã ngoài range trả giá trị an toàn, không đọc ngoài mảng.

**Bảng chuyển trạng thái FSM** (state, event, next, action) chỉ dùng khi action là hàm hoặc giá trị đã có; không tạo wrapper hay callback mới chỉ để lấp bảng (ARCH-13).

**Khối khai báo hoặc cấu hình dài**: căn cột theo mục 2 của `03-coding-standard.md`.

## 6. Chuyển code cũ sang bảng

1. Lập bảng nháp: thứ tự nhánh cũ, điều kiện, kết quả. Nhánh `else if` lồng nhau phải khai triển thành điều kiện ghép (`a && b`) đúng thứ tự.
2. Kiểm tra từng điều kiện: side effect, short-circuit, ISR, thứ tự gọi. Điều kiện nào không an toàn để tính trước thì giữ trực tiếp trong dòng bảng, hoặc giữ nguyên code cũ cho nhánh đó.
3. Giữ nguyên thứ tự ưu tiên. Không gộp, tách hay đổi điều kiện vì "gọn hơn".
4. Mỗi dòng bảng có ít nhất một ca test (host test hoặc bảng ca), cộng ca rơi vào dòng mặc định. Build lại theo đúng target.
5. Báo cáo: số dòng trước và sau, thứ tự ưu tiên không đổi, các điều kiện được giữ ở dạng trực tiếp và lý do, test đã chạy.
6. Không chứng minh được tương đương thì giữ code cũ và ghi deviation. Không đổi behavior dưới danh nghĩa dễ nhìn.

## 7. Checklist G4 · STYLE-07

- Đủ bốn điều kiện ở mục 1; nếu không thì đã dùng Allman.
- Bảng nằm trong `clang-format off/on`; có comment luật ưu tiên và dòng tiêu đề cột.
- Bốn cột (`return`, giá trị, `};`, `//`) thẳng hàng; dòng mặc định ở cuối, `return` ngang lề `if`.
- Cờ `const bool` chỉ chứa điều kiện đọc thuần; mỗi cờ và mỗi dòng đều có comment tiếng Việt.
- Thứ tự dòng khớp ưu tiên nghiệp vụ; test phủ từng dòng; build không có `-Wmisleading-indentation`.
- Không dòng nào quá 160 cột, không tab, không khoảng trắng thừa.
