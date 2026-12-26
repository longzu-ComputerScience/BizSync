# Nghiên cứu nền

Căn cứ cho hướng đi của BidTwin, cập nhật 26/12/2026.

Nhãn dùng trong bài: **[thật]** lấy từ nguồn công khai, **[suy ra]** tính từ công thức mẫu, **[giả lập]** tự đặt để thử.

## 1. Kết luận

BidTwin tập trung vào *điều kiện dự thầu trên nhiều gói*, thay vì mô phỏng cuộc đua giá với đối thủ. Lý do:

- Bám sát đề 06: tiếp cận nhiều cơ hội hơn mà không tăng nguồn lực tương ứng ([thể lệ](the-le.md)).
- Quy tắc chuyển trạng thái có sẵn trong mẫu hồ sơ của Bộ Tài chính, nên không phải bịa hành vi đối thủ.
- Các đội cùng đề đã làm phần kiểm hồ sơ, chấm go/no-go và mô phỏng giá. Chưa thấy đội nào công bố phần đòn bẩy chung cho nhiều gói và phần trạng thái sau khi trúng.

Bằng chứng đủ để viết proposal và làm bản thử engine. Chưa có người làm thầu nào xác nhận nhu cầu.

## 2. Quy tắc làm nền cho mô phỏng

### Quy tắc lấy từ mẫu chính thức

Nguồn: [Thông tư 168/2026/TT-BTC](https://mcdn.thuvienphapluat.vn/uploads/tintuc/2026/11/18/Th%C3%B4ng-t%C6%B0-168-2026-TT-BTC.pdf), áp dụng cho các gói thuộc CPTPP, EVFTA, UKVFTA. Với gói trong nước, văn bản tương ứng là Thông tư 79/2025/TT-BTC. [Báo Đấu thầu](https://baodauthau.vn/ve-tieu-chi-hop-dong-tuong-tu-tai-chinh-cac-hsmt-phat-hanh-ngay-1612-co-noi-dung-can-luu-y-post216026.html) trích cùng công thức nguồn lực tài chính và hợp đồng tương tự.

| Điều kiện | Cách tính thông thường trong mẫu |
|---|---|
| Doanh thu bình quân năm | Dưới 12 tháng: (giá gói trừ VAT) x k, k thường là 1,5. Từ 12 tháng: chia thêm cho số năm, k từ 1,5 đến 2 |
| Nguồn lực tài chính | Dưới 12 tháng: 30% giá gói. Từ 12 tháng: t x giá gói / số tháng, t thường là 3 |
| Nguồn lực còn dùng được | NLTC = TNL - ĐTH. ĐTH cộng giá trị chưa thanh toán chia số tháng còn lại của từng hợp đồng đang thực hiện |
| Cam kết tín dụng | Cam kết hợp lệ cho đúng gói thì đáp ứng yêu cầu này, nếu hồ sơ mời thầu cho dùng |
| Nhân sự chủ chốt | Được đề xuất ở nhiều gói. Nếu xếp thứ nhất nhiều gói trùng thời gian và không đủ người thì phải chọn |

Hai dòng NLTC và nhân sự tạo ra câu hỏi thứ hai: trúng gói A làm tăng ĐTH và chiếm nhân sự, nên gói B có thể từ đạt thành không đạt.

### Giới hạn của quy tắc

Quét toàn văn Thông tư 168 cho thấy công thức NLTC có trong nhóm mẫu 01 (xây lắp), 06 (EC), 07 (PC), 08 (EPC). Công thức **không có** trong nhóm 02 (hàng hoá), 03 (phi tư vấn), 04 (tư vấn), 05 (EP), 09 (thiết bị y tế, hoá chất). Vì vậy:

- Hiệu ứng tài chính sau khi trúng chỉ dùng cho xây lắp và các gói có phần xây lắp.
- Với hàng hoá và dịch vụ, liên kết giữa các gói chủ yếu đến từ chứng từ, đối tác dùng chung và nhân sự nếu hồ sơ có yêu cầu.
- Bản demo nên dùng doanh nghiệp vừa thi công vừa cung cấp thiết bị. Engine vẫn dùng chung cho mọi loại.

Luật Đấu thầu số 60/2026/QH16 có hiệu lực từ 01/3/2027 ([LuatVietnam](https://luatvietnam.vn/linh-vuc-khac/diem-moi-dang-chu-y-cua-luat-dau-thau-2026-883-117386-article.html)). Mới đọc bài tóm tắt, chưa đọc toàn văn. Bộ quy tắc phải gắn ngày hiệu lực.

## 3. Kết quả thử

Chạy lại: `python poc/thu_mo_phong.py` (khoảng 1 giây). Dữ liệu gồm 49 yêu cầu của gói thật do Báo Đấu thầu trích. Báo thường chọn gói đáng chú ý, nên tỷ lệ dưới đây **không đại diện** cho toàn thị trường.

**Q1. Có thể suy yêu cầu từ mức "khoảng 50% giá gói" không? [thật]** Không. Trong 46 gói có yêu cầu hợp đồng tương tự, 24 gói đặt cao hơn rõ rệt so với 50%; 16 gói quanh 70%. Hệ quả: phải đọc số trong từng hồ sơ. Công thức chỉ dùng để phát hiện số lạ.

Với gói [IB2600545107-00](https://dauthau.anovatech.vn/goi-thau/IB2600545107-00), mức công bố khớp đúng 1,5 lần giá gói (20.361.063.750 đồng) và 50% giá gói (6.787.021.250 đồng). Phép tính này không trừ VAT. Chưa kiểm giá gói có gồm VAT hay không.

**Q2. Bộ tối ưu có đáng không? [giả lập]** 300 doanh nghiệp giả lập, mỗi lần 16 gói:

| Cách chọn | Số gói đủ điều kiện, trung bình |
|---|---:|
| Chưa thay đổi gì | 2,54 |
| Vá từng gói, gói lớn trước | 9,28 |
| Chọn từng bước theo số gói mở thêm trên chi phí | 10,02 |
| Tối ưu | 10,19 |

Tối ưu hơn vá từng gói ở 35% trường hợp và hơn chọn từng bước ở 12%. **Thuật toán tối ưu không phải điểm mới, không nên quảng bá như vậy.** Giá trị nằm ở việc nhìn mọi gói trên cùng một trạng thái. Với khoảng 15 thay đổi, thử hết tổ hợp là đủ.

**Q3. Trúng dồn có làm hỏng gói khác không? [giả lập, quy tắc thật]** Có, nhưng chỉ khi nguồn lực căng:

| Tổng nguồn lực so với giá gói lớn nhất | Gói thứ hai hỏng | Không nhận đủ 4 gói |
|---|---:|---:|
| 30% đến 39% | 17% | 47% |
| 40% đến 52% | 0% | 10% |
| Từ 60% | 0% | 0% |

Nghĩa là tính năng này có ích cho nhà thầu đang chạy sát năng lực. Nhà thầu dư nguồn lực gần như không cần.

**Ví dụ trong README** (`poc/vi_du.py`): giá gói và mức hợp đồng tương tự là thật; doanh nghiệp, đối tác và thời gian 8 tháng là giả lập; doanh thu và NLTC là suy ra.

- Ban đầu đủ điều kiện 1/6 gói.
- Nếu chỉ chọn một thay đổi, tốt nhất là 2/6. Cặp "bổ sung chứng từ hợp đồng cũ" và "liên danh đối tác X" mở 4/6.
- Trúng gói A thì gói B và C thiếu nguồn lực tài chính. Cam kết tín dụng cho B đưa B trở lại đạt.

## 4. Cạnh tranh

### Các đội cùng đề 06 đã công khai

Đọc README ngày 26/12/2026, chỉ để so mức trùng, không dùng mã hay tài liệu của họ. Chỉ thấy các đội mở repo, nên số đội thật có thể nhiều hơn.

| Đội | Trọng tâm họ tự mô tả |
|---|---|
| [BidTrap Hunter](https://github.com/caubenq9999/VNPT_AI) | Chấm thử hồ sơ, tối ưu giá vốn thành 3 cấu hình, Monte Carlo ra tỷ lệ thắng và lợi nhuận kỳ vọng |
| [BidToSite](https://github.com/Little-Boy-z-BidToSite/bidtosite-proposal) | Sàng gói, chọn gói theo quỹ giờ, đối chiếu biện pháp thi công. Đã có app, video, proposal song ngữ |
| [BidProof](https://github.com/phucwebdev/bidproof) | Rà giấy tờ, thư bảo lãnh, phân vai, quy trình bảy bước |
| [VietBid](https://github.com/Edward2106/vietbid-sovereign-ai) | Điểm go/no-go, ma trận tuân thủ, kiểm trước khi nộp. Đã có demo web |

**Hệ quả:** nếu trình bày BidTwin như công cụ đọc hồ sơ, chấm điểm hoặc mô phỏng giá thì sẽ trùng ngay. Màn đầu tiên phải là nhiều gói cùng đổi trạng thái khi người dùng thử một quyết định.

### Ma trận chức năng lõi

C: có công bố. P: có một phần. Trống: không thấy trên trang đã đọc, không có nghĩa là không tồn tại.

| Chức năng | Anovatech | BidTrap Hunter | BidToSite | BidWorx | NAVLIN | BidTwin |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| 1. Trích yêu cầu kèm nguồn | C | C | C | C | | C |
| 2. Đối chiếu năng lực từng điều kiện | C | C | C | C | | C |
| 3. Gợi ý cách bù thiếu cho một gói | C | P | | C | | C |
| 4. Thử thay đổi và tính lại một gói | P | C | P | | C | C |
| 5. Một thay đổi, tính lại nhiều gói | | | P | P | P | C |
| 6. Bộ thay đổi ít nhất mở nhiều gói | | | | | | C |
| 7. Trạng thái sau khi trúng, theo quy tắc đấu thầu | | | | | | C |

Nguồn: [Anovatech](https://dauthau.anovatech.vn/ket-noi-ai), [BidWorx](https://bidworx.io/features/fit-assessment), [NAVLIN](https://www.navlin.com/products/tender), và các repo ở trên.

**Cách tính 30%:** so với từng sản phẩm trong bảng, BidTwin khác ít nhất 3/7 chức năng (43%), kể cả khi tính ô P là đã có. Nếu gộp mọi sản phẩm lại thì chỉ còn 2/7, tức 29%, **chưa qua ngưỡng 30%**. Thể lệ không nói cách đếm. Proposal nên nêu bảng này kèm giới hạn, và hỏi BTC nếu kịp.

Phần đã có ở nơi khác và không được nhận là mới: what-if về giá, tỷ lệ thắng, gợi ý liên danh, quản lý danh mục có kịch bản trong phần mềm quản lý dự án, công cụ tính [bid capacity 2AN - B](https://github.com/tenderzenith/procurement-bid-eligibility-reference) ở Ấn Độ (cùng ý "trừ hợp đồng đang làm", tính cho từng gói).

**Câu khác biệt nên dùng:** "BidTwin tính một quyết định của doanh nghiệp trên tất cả gói đang theo, gồm cả hệ quả sau khi trúng, bằng quy tắc của chính hồ sơ mời thầu."

## 5. Bằng chứng nhu cầu

| Dữ kiện | Dùng để nói gì |
|---|---|
| Từ 22/7 đến 22/8/2026, đấu thầu rộng rãi có trung bình 1,32 nhà thầu mỗi gói; 41,93% gói chỉ có một nhà thầu ([Tạp chí Kinh tế Tài chính](https://tapchikinhtetaichinh.vn/dong-bo-cac-giai-phap-nang-cao-hieu-qua-cong-tac-dau-thau-dua-muc-tieu-tang-truong-ve-dich-som-nam-2026-166285.html)) | Đủ điều kiện để tham gia đáng chú ý hơn đấu giá với đông đối thủ. Đây là suy luận, chưa phải quan hệ nhân quả |
| Nửa đầu 2026: 36.991 gói qua mạng, 484.935 tỷ đồng ([VietNamNet](https://vietnamnet.vn/nhung-con-so-an-tuong-cua-dau-thau-qua-mang-trong-6-thang-dau-nam-2026-2557285.html)) | Quy mô cơ hội. Không dùng làm doanh thu thị trường |
| Lãnh đạo hiệp hội nhà thầu: khoảng 90% vi phạm hợp đồng do thiếu năng lực, tài chính ([Báo Đấu thầu](https://baodauthau.vn/nha-thau-duoi-nang-luc-va-chuoi-he-luy-keo-dai-post201645.html)) | Nhận quá sức là rủi ro thật. Đây là ý kiến một người, không phải thống kê |
| Có gói huỷ vì cách ghi cam kết tín dụng ([Báo Đấu thầu](https://baodauthau.vn/huy-thau-vi-khong-co-nha-thau-dap-ung-goc-khuat-tu-khau-danh-gia-hsdt-post207469.html)) | Cam kết tín dụng cần được kiểm câu chữ, không chỉ số tiền |

Kết quả tìm kiếm ghi 257.341 nhà thầu đăng ký luỹ kế, dẫn DauThau.info. Trang gốc chặn truy cập tự động nên con số này **chưa được kiểm**. Mở bằng trình duyệt để xác nhận trước khi đưa vào TAM.

**Lỗ hổng lớn nhất:** chưa có phỏng vấn hay khảo sát người làm thầu. Proposal chỉ được dẫn nguồn công khai và phải nói rõ điều này.

## 6. Chưa kiểm chứng

- Nhu cầu và mức sẵn lòng trả tiền
- Doanh thu và NLTC thật của sáu gói trong ví dụ
- Toàn văn phụ lục mẫu Thông tư 79
- Cách BTC đếm 30%
- Hạn mức API
- Số đội khác làm cùng hướng nhưng không công khai
