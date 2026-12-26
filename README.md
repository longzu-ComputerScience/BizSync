<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-dark.svg">
  <img src="docs/brand/logo.svg" alt="BizSync" width="240">
</picture>

### Thử trước, rồi hãy dự thầu.

BizSync là nơi nhà thầu vừa và nhỏ thử một quyết định trước khi cam kết: liên danh với ai, nhận bao nhiêu phần việc, bổ sung chứng từ nào, có cần thêm vốn hay người. Mỗi lần thử cho thấy ngay điều kiện nào của gói thầu thay đổi, tốn bao nhiêu và chịu được tình huống xấu nào.

Dự án tham gia VNPT AI Hackathon 2026, Track 1, đề 06 về đấu thầu.

![Phòng thử: năm thanh năng lực chạm hoặc vượt vạch yêu cầu của gói Văn Hán sau hai quyết định](docs/images/man-hinh-thu.png)

## Vấn đề

Công cụ đọc hồ sơ mời thầu trả lời được "công ty có đạt không". Giám đốc còn cần biết: **đổi gì thì được, giá bao nhiêu, và có chắc không?**

Tính bằng tay rất khó, vì một quyết định thường đổi cả hai phía. Vào liên danh thì năng lực cộng thêm, còn mức công ty phải tự chứng minh lại chia theo phần việc.

## Cách hoạt động

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/workflow-toi.png">
  <img src="docs/images/workflow.png" alt="Sáu bước: đọc và duyệt hồ sơ, đặt năng lực cạnh yêu cầu, thử quyết định, thử tình huống xấu, so các cách làm, lập kế hoạch. Chưa ổn thì quay lại thử cách khác">
</picture>

Vạch đứng là mức gói thầu yêu cầu. Thanh đặc là năng lực đang có, màu cam là phần quyết định thêm vào, phần sọc là chỗ còn thiếu hoặc bị mất.

**Ví dụ trong hình:** gói xây lắp Văn Hán giá 30,87 tỷ đồng. Dự một mình, công ty M chỉ đạt 2 trong 5 nhóm điều kiện. Liên danh nhận 60% phần việc và bổ sung một biên bản nghiệm thu thì đạt cả 5. BizSync thử 138 tổ hợp cho gói này và giữ lại 6 cách, mỗi cách có một điểm mạnh riêng: rẻ hơn, giữ nhiều việc hơn, hoặc bền hơn.

![Màn So cách làm: mỗi điểm là một cách, xếp theo chi phí và số tình huống xấu chịu được](docs/images/man-hinh-so-sanh.png)

## Khác biệt

- **Thử được, không chỉ kiểm.** Mỗi quyết định có tác động, chi phí, số ngày và phần việc công ty còn giữ.
- **Biết phương án hỏng khi nào.** Mỗi cách làm được đặt vào bảy tình huống xấu, như mất chỉ huy trưởng hay nguồn lực tài chính bị tính thấp hơn 15%.
- **Truy được tới câu gốc.** AI chỉ đọc hồ sơ và hiểu câu hỏi. Quy tắc cố định tính đạt hay thiếu. Thiếu dữ liệu thì báo "chưa rõ".
- **Nhìn được cả danh mục.** Cùng một quyết định được tính lại trên mọi gói đang theo.

BizSync không đoán xác suất thắng thầu và không thay kết luận pháp lý.

## Kết quả đo

| Phép đo | Kết quả | Dữ liệu |
|---|---|---|
| Đọc ngưỡng tiền ở gói chưa từng thấy | 18/20 đúng, 2 sót có cảnh báo, 0 sai | 8 gói thật |
| Bắt số lấy nhầm từ tiêu chí khác | 43/43, đổi lại 4/43 số đúng bị cảnh báo nhầm | Lỗi cố ý chèn |
| Trường hợp chưa đủ điều kiện mở được bằng tối đa 3 quyết định | 211/295, tức 72% | 50 công ty giả lập, 9 gói thật |
| Cách rẻ nhất kém bền hơn cách bền nhất | 55% số trường hợp mở được | Như trên |

Cách đo và giới hạn nằm trong [nghiên cứu và kết quả đo](docs/nghien-cuu.md#3-kết-quả-đo).

## Chạy thử

Cần Python 3.12. Không cần khoá API.

```
pip install -r requirements.txt
python -m bizsync
```

Mở http://127.0.0.1:8600 rồi thử theo thứ tự:

1. Ở trang đầu, bật từng quyết định và xem các thanh vượt vạch.
2. Bấm **Mở phòng thử**, kéo phần việc lên 80% để thấy gói hết đủ điều kiện.
3. Bấm vào một thanh để xem phép tính và câu gốc trong hồ sơ mời thầu.
4. Mở **So cách làm**, chọn điều cần ưu tiên, rồi xuất kế hoạch ra Word.

Muốn dùng số của mình, bấm **Dùng hồ sơ công ty tôi** ở trang đầu. Hồ sơ riêng lưu trên máy, tách khỏi dữ liệu mẫu.

Kiểm thử và đo lại:

```
python -m pytest                # engine, bộ đọc, API
node tests/e2e.mjs              # thao tác thật trên Edge hoặc Chrome, cần Node 22
python bench/do.py              # các phép đo, dưới một phút
python bench/do_pdf.py          # đọc PDF, khoảng 80 giây
```

## Trạng thái

| Phần | Tình trạng |
|---|---|
| Hành trình từ hồ sơ năng lực tới kế hoạch Word | Đang chạy |
| Đọc PDF có lớp chữ và chữ dán, kiểm chứng, người duyệt | Đang chạy bằng bộ đọc theo biểu mẫu |
| Hỏi "nếu... thì sao" | Đang chạy bằng mẫu câu |
| Mô hình ngôn ngữ cho câu viết tự do | Có cổng nối, chưa chạy với mô hình nào |
| VNPT OCR cho bản scan | Chưa tích hợp |
| Dùng thử với nhà thầu thật | Chưa làm |

Mười gói thầu trong demo là gói thật đã đóng, nguồn ghi trong [data/goi-thau](data/goi-thau). Công ty M, các đối tác, chi phí và số ngày là giả lập.

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| Proposal | Bản nộp Vòng 1: [PDF](proposal/BizSync_Proposal_VI.pdf) |
| [Kiến trúc và công nghệ](docs/kien-truc.md) | Thành phần, dữ liệu, engine, vai trò AI |
| [Phạm vi và kế hoạch](docs/ke-hoach.md) | Phạm vi, lộ trình, nghiệm thu, rủi ro |
| [Nghiên cứu và kết quả đo](docs/nghien-cuu.md) | Quy tắc đấu thầu, số đo, cạnh tranh, thị trường |
| [Nhận diện](docs/nhan-dien.md) | Logo, màu, chữ, cách vẽ hình |
| [Thể lệ Track 1](docs/the-le.md) | Mốc thời gian, yêu cầu nộp, tiêu chí chấm |
