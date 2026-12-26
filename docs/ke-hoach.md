# Kế hoạch MVP

## 1. Phạm vi

| | MVP (nộp 02/01/2027) | Về sau |
|---|---|---|
| Loại gói | Xây lắp, hàng hoá, dịch vụ phi tư vấn; khoảng 8 gói thật | Thêm EC, EPC, PC, thiết bị y tế, tư vấn |
| Điều kiện | Hợp đồng tương tự, doanh thu, nguồn lực tài chính, nhân sự chủ chốt, bảo đảm dự thầu, thời gian giao và bảo hành | Thiết bị thi công, tiêu chí kỹ thuật chấm điểm có người xét |
| Thay đổi được thử | Bổ sung chứng từ, liên danh, cam kết tín dụng, nhân sự, phương án cung ứng (giá vốn, giá chào, giao hàng, bảo hành) | Lịch dự thầu theo quý, kế hoạch tích luỹ năng lực theo năm |
| Mô phỏng | Tính lại mọi gói; so 2 đến 3 phương án; đánh dấu "trúng gói A" | Nhiều gói gối nhau theo thời gian, dòng tiền theo tháng |
| Đầu ra | Phương án chọn, việc phải làm, chứng từ còn thiếu kèm trang nguồn | Theo dõi văn bản sửa đổi, nhập từ hệ thống nội bộ |

**Không làm:** phần trăm thắng thầu, giả lập đối thủ, tự viết E-HSDT, tự kết luận tuân thủ pháp luật, thu thập hàng loạt từ website.

**Nếu thiếu thời gian, cắt theo thứ tự:** phương án cung ứng, nhân sự, dịch vụ phi tư vấn. Không cắt phần tính lại nhiều gói và phần giả định trúng.

Giá chào vẫn có trong BidTwin, nhưng chỉ để tính lãi còn lại và mức giảm tối đa trước khi chạm ngưỡng lãi do doanh nghiệp đặt.

## 2. Điều kiện đi tiếp

**Go** khi cuối ngày 27/12 đạt cả bốn điều:

1. Ba hồ sơ thật biểu diễn được bằng cùng một lược đồ, không viết mã riêng cho từng gói.
2. Hai hồ sơ xây lắp có đủ ngưỡng doanh thu, NLTC, hợp đồng tương tự, và engine tính khớp đáp án tay.
3. Có ít nhất một tình huống thật về ngưỡng cho thấy một thay đổi mở từ hai gói trở lên.
4. Một người ngoài đội xem demo và tự nói lại được vì sao gói B hỏng khi trúng A.

**Đổi phạm vi** nếu điều 2 hỏng: bỏ phần giả định trúng, giữ phần tìm thay đổi mở nhiều gói. Khi đó khác biệt còn yếu hơn, nên cân nhắc lại đề tài.

**Dừng** nếu điều 1 hoặc 3 hỏng.

## 3. Lịch

| Ngày | Việc | Mốc dừng |
|---|---|---|
| 26/12 | Đội chốt concept, nộp proposal Việt và Anh. Hỏi BTC giờ khoá cổng | Chưa đăng ký hoặc không kịp bản Anh thì dừng Track 1 |
| 27/12 | Tải 3 hồ sơ thật (2 xây lắp, 1 hàng hoá), khoá lược đồ, viết engine và ca T2 | Kiểm điều kiện go/no-go ở mục 2 |
| 28/12 | Trích xuất, màn xác nhận, bảng nhiều gói | Luồng ba gói chạy từ file đến kết quả |
| 29/12 | Công bố Top 20. Nếu qua: thử thay đổi, trúng gói, so phương án | Khoá tính năng tối 29/12 |
| 30/12 đến 01/01 | Trùng Track 2. Một người giữ Track 1: thêm gói, chạy T1 đến T6, sửa lỗi | Không thêm tính năng |
| 02/01 | Chạy lại từ máy sạch, quay demo, nộp | Có dữ liệu dự phòng khi API lỗi |

Lịch này chỉ khả thi nếu engine và màn chính xong trước Track 2.

## 4. Nghiệm thu

Các ngưỡng là mục tiêu đề xuất, chưa phải kết quả.

| Mã | Phép thử | Mốc so | Đạt khi |
|---|---|---|---|
| T1 | Trích ngưỡng, đơn vị, trang từ 8 hồ sơ | Mẫu nhận dạng thường | Độ phủ từ 90%; sau khi người duyệt không còn số sai. Báo cả độ chính xác trước duyệt |
| T2 | 40 ca tính tay cho engine, gồm liên danh, tín dụng, mốc 12 tháng, thiếu dữ liệu | Đáp án tính tay | 40/40 |
| T3 | Tìm phương án trên 300 ca giả lập | Vá từng gói; chọn từng bước | Trùng kết quả thử hết tổ hợp; công bố cả ca không hơn |
| T4 | 5 đến 8 người ngoài đội trả lời ba câu về 6 gói | Bảng tính cùng dữ liệu | Ít lỗi hơn và nhanh hơn; công bố số người và ca thất bại |
| T5 | 30 câu "nếu... thì sao" | LLM tự trả lời, không gọi engine | Engine đúng nhiều hơn; mọi số truy được nguồn |
| T6 | 10 ca thiếu hoặc mâu thuẫn chứng từ | Không áp dụng | 10/10 ra "chưa rõ", không tự sinh bằng chứng |

## 5. Rủi ro

| Rủi ro | Mức | Cách xử lý |
|---|---|---|
| Đề 06 đông, giám khảo thấy giống nhau | Cao | Mở demo bằng cảnh "2 thay đổi, 1 gói thành 4 gói, trúng A thì B hỏng" |
| Điểm khác biệt bị đếm gộp thành 29% | Cao | Nêu bảng so sánh minh bạch; không gọi thuật toán là mới |
| Không có bằng chứng từ người dùng | Cao | Dùng nguồn công khai ở Vòng 1; T4 ở Vòng 2; không nhận T4 là khảo sát nhà thầu |
| Trích số sai dẫn đến kết luận sai | Cao | Người duyệt từng số, hiện trang gốc, "chưa rõ" là mặc định |
| Hiệu ứng sau trúng yếu ở nhà thầu dư lực | Vừa | Nhắm nhà thầu đang chạy sát; vẫn có giá trị từ câu hỏi thứ nhất |
| Liên danh bị đơn giản hoá | Vừa | Khai phần việc từng bên, tính theo phần đảm nhận |
| Đối thủ lớn thêm tính năng nhanh | Vừa | Không có hàng rào mạnh ở giai đoạn này; nói thẳng |
| Luật mới từ 01/3/2027 | Vừa | Quy tắc có phiên bản và ngày hiệu lực |
