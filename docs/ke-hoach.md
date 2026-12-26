# Phạm vi và kế hoạch

Cập nhật 26/12/2026.

Trục chính là **một gói mục tiêu**: thiếu gì, đổi gì thì đủ, giá bao nhiêu, chịu được đến đâu. Danh mục nhiều gói và giả định trúng thầu là phần bổ trợ, dùng để kiểm một phương án có làm hỏng gói khác không.

## 1. Phạm vi đã chốt

| | Đang chạy trong PoC | Vòng 2, nộp 02/01/2027 | Về sau |
|---|---|---|---|
| Hồ sơ công ty | Tạo và sửa hồ sơ riêng, nhiều đối tác, tự lưu | Nhập từ bản scan qua VNPT | Nối hệ thống nội bộ |
| Nguồn vào | PDF có lớp chữ, chữ dán, sửa và nhập tay | Đọc bản scan qua VNPT, LLM cho câu viết tự do | Theo dõi văn bản sửa đổi |
| Loại gói | 7 xây lắp, 2 hàng hoá; 1 dịch vụ thiếu dữ liệu nên "chưa rõ" | Thêm gói dịch vụ có đủ tiêu chí | EC, EPC, PC, thiết bị y tế, tư vấn |
| Điều kiện | Doanh thu, tài chính, hợp đồng tương tự, nhân sự, tư cách | Thời hạn và câu chữ của cam kết tín dụng | Thiết bị thi công, bằng cấp |
| Quyết định để thử | Chứng từ, liên danh theo tỷ lệ, thuê người, quyết toán sớm, cam kết tín dụng, thêm vốn. Người dùng tự đặt thêm, sửa chi phí và số ngày | Lưu mẫu quyết định theo công ty | Kế hoạch tích luỹ năng lực theo năm |
| Mô phỏng | Tác động từng quyết định, bảy tình huống xấu, so các cách theo bốn mục tiêu, tính lại cả danh mục | Ngày bắt đầu và kết thúc của từng gói, tình huống do người dùng đặt | Dòng tiền theo tháng |
| Đầu ra | Kế hoạch cho gói đang xét: việc, hạn, chứng từ, cách ứng phó, file Word | Giao việc và nhắc hạn | Phân việc cho nhiều người |

**Không làm:** phần trăm thắng thầu, giả lập đối thủ, tự viết hồ sơ dự thầu, tự kết luận tuân thủ pháp luật, thu thập hàng loạt từ website.

## 2. Điều kiện đi tiếp

| Điều kiện | Kết quả |
|---|---|
| Ba hồ sơ thật dùng chung một lược đồ | Đạt: 10 gói thật dùng chung, không có mã riêng cho gói nào |
| Engine khớp đáp án tính tay cho gói xây lắp | Đạt: có ca tính tay trong `tests/test_engine.py` |
| Có gói thật mà nhiều cách mở cho kết quả khác nhau | Đạt: gói Văn Hán có 6 cách đáng cân nhắc trong 138 tổ hợp, chi phí từ 25 đến 79 triệu, chịu được từ 4 đến 6 trong 7 tình huống |
| Người ngoài đội dùng demo và nói lại được vì sao chọn cách này thay cách kia | **Chưa làm** |

## 3. Việc còn lại

| Ngày | Việc |
|---|---|
| 26/12 | Đội đọc và nộp proposal Việt, Anh. Hỏi BTC giờ khoá cổng |
| 27 đến 28/12 | Một người ngoài đội dùng thử. Xin khoá VNPT và mô hình được phép. Chạy LLM trên cùng 18 gói |
| 29/12 | Công bố Top 20. Nếu qua, khoá tính năng tối cùng ngày |
| 30/12 đến 01/01 | Trùng Track 2. Một người giữ Track 1: tích hợp VNPT đọc tài liệu, sửa lỗi |
| 02/01 | Chạy lại từ máy sạch, quay demo, nộp Vòng 2 |

## 4. Nghiệm thu

| Mã | Phép thử | Đạt khi | Hiện tại |
|---|---|---|---|
| T1 | Trích ngưỡng tiền từ gói ngoài mẫu | Đúng từ 90%, không có số sai chưa cảnh báo | 18/20 đúng, 2 sót có cảnh báo, 0 sai. PDF tự in cho kết quả như nhau, chưa thử PDF gốc |
| T2 | Ca tính tay cho engine | Đúng hết | Đạt trong bộ kiểm thử |
| T3 | So các cách làm khi chưa đủ điều kiện | Mở được phần lớn trường hợp và chỉ ra đánh đổi có thật | 211/295 trường hợp mở được; 60% trong đó có từ hai cách trở lên với điểm mạnh khác nhau. Dữ liệu công ty là giả lập |
| T4 | 5 đến 8 người chọn cách dự một gói, so với bảng tính | Ít lỗi hơn và nhanh hơn | Chưa làm |
| T5 | LLM đọc cùng 18 gói, có và không có bước kiểm chứng | Hơn bộ đọc theo mẫu, không có số sai lọt qua | Chưa làm, thiếu khoá API |
| T6 | 30 câu "nếu... thì sao" chưa thấy trước | Từ 27 câu thành đúng lệnh; câu còn lại báo không hiểu | Mới có các ca trong bộ kiểm thử |

Chi tiết số đo ở [nghien-cuu.md, mục 3](nghien-cuu.md#3-kết-quả-đo).

## 5. Rủi ro

| Rủi ro | Mức | Cách xử lý |
|---|---|---|
| Chưa có nhà thầu nào xác nhận nhu cầu | Cao | Nói rõ trong proposal. Phỏng vấn 5 nhà thầu là việc đầu tiên sau Vòng 1 |
| LLM và VNPT AI chưa chạy, trong khi phần AI chiếm 25 điểm | Cao | Trình bày bộ đọc theo mẫu là mốc so; đã có chỗ cắm, rào chắn và điều kiện thay thế |
| Đề 06 đông, giám khảo thấy giống nhau | Cao | Trang đầu cho bật quyết định ngay trên một gói thật và thấy thanh năng lực vượt vạch, không mở bằng bảng đạt hay không đạt |
| Cách đếm 30% điểm mới không có quy định rõ | Cao | Nêu cả hai cách đếm: 38% so với từng sản phẩm, 25% nếu gộp cả năm. Không gọi thuật toán là mới |
| Số đọc sai dẫn đến kết luận sai | Cao | Kiểm chứng, người duyệt, "chưa rõ" là mặc định |
| Tình huống demo nhờ công ty giả lập | Vừa | Ghi nhãn, công bố cả kết quả trên 50 công ty ngẫu nhiên |
| Chi phí và số ngày trong bộ mẫu là giả định | Vừa | Ghi nhãn ngay trên màn hình, cho người dùng sửa và tính lại |
| Các gói demo khác tỉnh và khác ngày đóng | Vừa | Ghi rõ là gói đã đóng; Vòng 2 thêm lịch từng gói |
| Quyền dùng lại trích đoạn từ trang tổng hợp | Vừa | Chỉ giữ phần tiêu chuẩn năng lực, ghi nguồn; chuyển sang hồ sơ tải từ hệ thống quốc gia trước khi triển khai |
| Luật mới từ 01/3/2027 | Vừa | Tách công thức mẫu khỏi engine, ghi ngày hiệu lực |
