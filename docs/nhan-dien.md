# Nhận diện

Một ý dùng cho cả logo, giao diện, hình vẽ và proposal: **vạch là mức gói thầu yêu cầu, thanh là năng lực của công ty.**

## Logo

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="brand/logo-dark.svg">
  <img src="brand/logo.svg" alt="Logo BizSync" width="300">
</picture>

Biểu tượng là chữ B ghép từ một vạch đứng và hai thanh. Phần cam là phần một quyết định thêm vào để vượt vạch.

| File | Dùng khi |
|---|---|
| [logo.svg](brand/logo.svg), [logo-dark.svg](brand/logo-dark.svg) | Có đủ chỗ cho tên, nền sáng và nền tối |
| [symbol.svg](brand/symbol.svg), [symbol-dark.svg](brand/symbol-dark.svg) | Chỗ hẹp, ảnh đại diện |
| [favicon.svg](../bizsync/web/favicon.svg) | Tab trình duyệt |

Tất cả nền trong suốt, chữ đã chuyển thành đường nét. Không đổi màu từng phần, không thêm bóng hay viền.

## Màu

| Màu | Mã | Nghĩa |
|---|---|---|
| Mực | `#1B1D3A` | Đang có, chữ chính |
| Cam | `#FF6B2C` | Quyết định thêm vào, nút chính |
| Cam đậm | `#C2410C` | Chữ cam trên nền sáng |
| Sọc chéo | `#8B8FB0` | Còn thiếu. Sọc đỏ là bị mất |
| Nền nhạt | `#ECEEF7` | Vùng dưới vạch, khối phụ |
| Xanh | `#0B6B57` | Đạt |
| Đỏ | `#A8281C` | Không đạt |

Màu không bao giờ đứng một mình: "Đạt" và "Thiếu" luôn có chữ hoặc dấu, phần thiếu có vân sọc.

## Chữ

Giao diện và hình dùng [Be Vietnam Pro](https://github.com/bettergui/BeVietnamPro), giấy phép [SIL Open Font License](../bizsync/web/font/OFL.txt), kèm sẵn trong app nên chạy được khi không có mạng. Proposal dùng Calibri để mở ở máy nào cũng đúng dàn trang.

## Hình

| Hình | Trả lời câu hỏi |
|---|---|
| [workflow](images/workflow.svg), [bản nền tối](images/workflow-toi.svg) | Người dùng đi qua những bước nào |
| [kiến trúc](images/kien-truc.svg), [bản nền tối](images/kien-truc-toi.svg) | Phần nào đọc, phần nào kiểm, phần nào tính |
| Ảnh `man-hinh-*` | App đang chạy trông thế nào |

- Mỗi sơ đồ có SVG để sửa và PNG nền trong suốt để nhúng. Trên GitHub dùng thẻ `picture` để đổi theo nền.
- Số trong hình phải lấy từ engine hoặc `bench/ket-qua.json`.
- Hình minh hoạ khái niệm phải ghi rõ là minh hoạ, không để lẫn với kết quả đo.
