# BidTwin

**Thử một quyết định, thấy ngay công ty đủ điều kiện dự thêm gói thầu nào.**

BidTwin là môi trường mô phỏng dành cho nhà thầu vừa và nhỏ đang theo nhiều gói cùng lúc. Người dùng thử bổ sung chứng từ, liên danh hoặc xin cam kết tín dụng, rồi xem mọi gói được tính lại trước khi bỏ công lập hồ sơ.

Dự án tham gia VNPT AI Hackathon 2026, Track 1, đề 06 về đấu thầu.

## Vấn đề

Khi theo nhiều gói, nhà thầu cần trả lời hai câu mà việc xét từng gói riêng lẻ không trả lời được:

- Nên bổ sung gì trước để đủ điều kiện ở nhiều gói nhất?
- Nếu trúng gói này, gói nào khác không còn đủ điều kiện?

## Workflow

![Workflow BidTwin gồm năm bước: đầu vào, đọc và duyệt, mô phỏng, so sánh, kế hoạch dự thầu](docs/images/workflow.png)

1. **Đầu vào:** tải hồ sơ mời thầu và hồ sơ năng lực công ty.
2. **Đọc và duyệt:** AI trích từng điều kiện kèm trang nguồn, người dùng duyệt lại.
3. **Mô phỏng:** bật tắt một thay đổi hoặc giả định trúng một gói, hệ thống tính lại tất cả.
4. **So sánh:** đặt các phương án cạnh nhau, tìm phương án ít thay đổi mà mở nhiều gói.
5. **Kế hoạch:** xuất danh sách gói nên theo, việc cần làm và chứng từ còn thiếu.

**Ví dụ trong ảnh:** công ty M đủ điều kiện 1 trong 6 gói. Bổ sung chứng từ hợp đồng cũ và liên danh với đối tác X đưa con số này lên 4. Nếu trúng gói A, tài chính còn lại không đủ cho gói B và C. Một cam kết tín dụng giữ lại được gói B.

<sub>Giá gói và mức hợp đồng tương tự lấy từ gói thật. Công ty và đối tác là giả lập. Ngưỡng doanh thu và tài chính tính theo công thức mẫu của Bộ Tài chính.</sub>

## Điểm khác biệt

- **Nhiều gói cùng lúc:** một thay đổi được tính trên mọi gói đang theo.
- **Ít thay đổi nhất:** tìm nhóm thay đổi nhỏ mở được nhiều gói nhất.
- **Hệ quả sau khi trúng:** trừ tài chính và nhân sự theo quy tắc của hồ sơ mời thầu.
- **Kết quả kiểm chứng được:** AI đọc và giải thích, còn đạt hay thiếu do quy tắc cố định tính, luôn kèm nguồn.

## Phạm vi MVP

**Có:** khoảng 8 gói thật thuộc xây lắp, hàng hoá và dịch vụ; một công ty giả lập; đủ năm bước ở trên.

**Không có:** dự đoán phần trăm thắng thầu, giả lập đối thủ, tự viết hồ sơ dự thầu, tự kết luận tuân thủ pháp luật.

## Trạng thái

Đã có ý tưởng, thiết kế và bản thử phép tính trong [poc/](poc/). MVP chưa được xây.

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [Kiến trúc và công nghệ](docs/kien-truc.md) | Thành phần hệ thống, công nghệ, cơ sở dữ liệu, engine, vai trò AI |
| [Kế hoạch MVP](docs/ke-hoach.md) | Phạm vi chi tiết, điều kiện đi tiếp, lịch, nghiệm thu, rủi ro |
| [Nghiên cứu nền](docs/nghien-cuu.md) | Quy tắc đấu thầu, kết quả thử, cạnh tranh, bằng chứng nhu cầu |
| [Thể lệ Track 1](docs/the-le.md) | Mốc thời gian, yêu cầu nộp, tiêu chí chấm |
