# Nghiên cứu và kết quả đo

Căn cứ cho hướng đi của BizSync, cập nhật 26/12/2026.

Nhãn dùng trong bài: **[thật]** lấy từ nguồn công khai, **[suy ra]** tính từ công thức mẫu, **[giả lập]** tự đặt để thử.

## 1. Kết luận

BizSync là nơi **thử quyết định trước khi dự thầu**: đổi liên danh, phần việc, chứng từ, vốn, nhân sự rồi xem điều kiện, chi phí, thời gian và sức chịu của phương án đổi theo. Không mô phỏng cuộc đua giá với đối thủ. Lý do:

- Bám sát đề 06: tiếp cận nhiều cơ hội hơn mà không tăng nguồn lực tương ứng ([thể lệ](the-le.md)).
- Quy tắc tính có sẵn trong mẫu hồ sơ của Bộ Tài chính, nên không phải bịa hành vi đối thủ.
- Các công cụ đã đọc dừng ở kiểm hồ sơ, chấm go/no-go, gợi ý bù thiếu hoặc mô phỏng giá. Phần so các cách làm theo chi phí, thời gian, phần việc và sức chịu mới thấy một đội làm một phần.
- Bản trước đặt trọng tâm vào "trúng một gói thì mất gói nào". Đội chuyển phần này xuống bổ trợ, vì chỉ có ích với công ty theo nhiều gói cùng lúc, còn câu "làm sao để đủ điều kiện, giá bao nhiêu" có ở mọi gói.

PoC đã chạy được trên 10 gói thật. Chưa có người làm thầu nào xác nhận nhu cầu.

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

Hai hệ quả làm nền cho phần thử quyết định:

- **Liên danh đổi cả hai phía.** Năng lực hai bên cộng lại ở doanh thu và tài chính. Riêng hợp đồng tương tự, mỗi bên phải chứng minh theo phần việc mình nhận. Nhận nhiều việc hơn thì mức phải chứng minh cũng cao hơn.
- **Năng lực không đứng yên.** Hợp đồng đang làm chiếm NLTC và nhân sự, nên trúng gói A có thể làm gói B từ đạt thành không đạt.

### Giới hạn của quy tắc

Quét toàn văn Thông tư 168 cho thấy công thức NLTC có trong nhóm mẫu 01 (xây lắp), 06 (EC), 07 (PC), 08 (EPC). Công thức **không có** trong nhóm 02 (hàng hoá), 03 (phi tư vấn), 04 (tư vấn), 05 (EP), 09 (thiết bị y tế, hoá chất). Vì vậy:

- Hiệu ứng tài chính sau khi trúng chỉ dùng cho xây lắp và các gói có phần xây lắp.
- Với hàng hoá và dịch vụ, liên kết giữa các gói chủ yếu đến từ chứng từ, đối tác dùng chung và nhân sự nếu hồ sơ có yêu cầu.
- Công ty M trong demo vừa thi công vừa cung cấp thiết bị. Engine dùng chung cho mọi loại gói.

**Kiểm với gói thật:** ngưỡng doanh thu và nguồn lực tài chính của cả 7 gói xây lắp trong demo đều khớp hoặc nằm trong khoảng của công thức mẫu. Ví dụ gói Vụ Bản thi công 15 tháng: 3 x 21,645 / 15 = 4,329 tỷ, đúng bằng số trong hồ sơ.

Luật Đấu thầu số 60/2026/QH16 có hiệu lực từ 01/3/2027 ([LuatVietnam](https://luatvietnam.vn/linh-vuc-khac/diem-moi-dang-chu-y-cua-luat-dau-thau-2026-883-117386-article.html)). Mới đọc bài tóm tắt, chưa đọc toàn văn. Bộ quy tắc phải gắn ngày hiệu lực.

## 3. Kết quả đo

Chạy lại: `python bench/do.py` và `python bench/do_pdf.py`, kết quả ghi ở [ket-qua.json](../bench/ket-qua.json) và [ket-qua-pdf.json](../bench/ket-qua-pdf.json).

### Đọc ngưỡng tiền [thật]

| Tập | Gói | Ngưỡng | Đúng | Sót | Sai |
|---|---:|---:|---:|---:|---:|
| Dùng khi viết bộ đọc | 10 | 25 | 25 | 0 | 0 |
| Ngoài mẫu, lấy sau khi bộ đọc đã xong | 8 | 20 | 18 | 2 | 0 |

- Hai ngưỡng sót đều ở gói gộp nhiều loại công trình trong một câu. App báo "chưa đọc được" và để gói ở trạng thái "chưa rõ".
- Trong 4 gói hàng hoá ngoài mẫu, bộ đọc không phân loại được hàng hoá ở 3 gói.
- **Từ PDF:** in cả 18 bản trích ra PDF theo hai kiểu, cột chữ và bảng. Cả 36 file cho kết quả giống hệt khi dán văn bản: 25/25 và 18/20, 0 sai. Lần đo đầu chỉ đúng 4/45 vì câu bị ngắt dòng. Phần nối dòng được chỉnh trên chính các file này, nên đây chưa phải phép thử độc lập.
- Đáp án do một người chép tay. Cả 18 gói lấy từ một trang tổng hợp và PDF là bản tự in, nên chưa biết kết quả trên PDF gốc của bên mời thầu.

### Kiểm chứng số đã đọc [lỗi cố ý chèn]

| Loại lỗi | Ca | Chỉ kiểm câu trích | Thêm kiểm tiêu chí và công thức |
|---|---:|---:|---:|
| Thiếu ba số 0, thừa một số 0, đảo hai chữ số, số bịa | 43 mỗi loại | 43 | 43 |
| Lấy nhầm số và câu của tiêu chí khác | 43 | **0** | **43** |
| Nhầm số khác trong cùng câu | 1 | 0 | 1 |

Trên 43 số đọc đúng, 4 số bị cảnh báo nhầm. Các loại lỗi do đội tự chọn, chưa phải lỗi thật của LLM.

### Một gói: Văn Hán [gói thật, công ty và chi phí giả lập]

Gói xây lắp 30,87 tỷ đồng, 7 tháng. Công ty M dự một mình đạt 2 trong 5 nhóm điều kiện. BizSync thử 138 tổ hợp, 47 tổ hợp đủ điều kiện, còn 6 cách không bị cách nào khác vượt trên mọi mặt:

| Cách làm | Chi phí | Công ty giữ | Tình huống chịu được |
|---|---:|---:|---:|
| Liên danh X, nhận 55% | 25 triệu | 16,98 tỷ | 4/7 |
| Liên danh X, nhận 70%, bổ sung biên bản nghiệm thu H2 | 33 triệu | 21,61 tỷ | 4/7 |
| Liên danh X, nhận 55%, quyết toán sớm D2 | 40 triệu | 16,98 tỷ | 5/7 |
| Liên danh X, nhận 70%, H2 và D2 | 48 triệu | 21,61 tỷ | 5/7 |
| Liên danh X, nhận 55%, cam kết tín dụng | 71,3 triệu | 16,98 tỷ | 6/7 |
| Liên danh X, nhận 70%, H2 và cam kết tín dụng | 79,3 triệu | 21,61 tỷ | 6/7 |

Nhận 80% phần việc thì không còn đủ điều kiện. Cả sáu cách đều hỏng nếu hợp đồng tương tự không được công nhận, nên giấy tờ của hợp đồng đó phải chắc trước.

### So các cách làm trên nhiều công ty [50 công ty giả lập, 9 gói thật]

| Phép đo | Kết quả |
|---|---:|
| Trường hợp chưa đủ điều kiện | 295 |
| Mở được bằng tối đa 3 quyết định | 211 (72%) |
| Số cách đáng cân nhắc, trung bình | 2,7 trong 99 tổ hợp |
| Có đánh đổi thật giữa các cách | 60% |
| Cách rẻ nhất kém bền hơn cách bền nhất | 55% |
| Cách rẻ nhất giữ ít việc hơn cách khác | 17% |
| Tình huống xấu chịu được, cách rẻ nhất so với cách bền nhất | 60% và 76% |
| Thời gian tính một gói, trung vị | 0,09 giây |

Hai điều rút ra: phần lớn trường hợp "không đạt" vẫn có đường đi, và một gợi ý duy nhất thường che mất đánh đổi. Công ty được sinh quanh hồ sơ công ty M nên các tỷ lệ này không đại diện cho thị trường.

### Cả danh mục [10 gói thật, công ty giả lập]

| Quyết định | Gói đủ điều kiện |
|---|---:|
| Hiện tại | 3/10 |
| Chỉ bổ sung biên bản nghiệm thu H2 | 4 |
| Chỉ liên danh X, công ty nhận 60% | 5 |
| Cả hai việc trên | 7 |
| Chỉ liên danh X, công ty nhận 55% | 7 |
| Liên danh X 55% và Y 50% | 8 |

Trong 414 tổ hợp đã thử, quyết định thứ ba không mở thêm gói.

Nếu giả định trúng hai gói Ba Tri và Vụ Bản, trong 5 gói còn lại chỉ giữ được 1 vì hết nguồn lực tài chính và cán bộ an toàn. Thuê thêm một cán bộ an toàn thì giữ được 3.

### Tìm phương án cho danh mục [50 công ty giả lập, tối đa 3 quyết định]

| Cách chọn | Số gói đủ điều kiện, trung bình |
|---|---:|
| Chưa thay đổi gì | 3,10 |
| Vá từng gói, gói lớn trước | 7,22 |
| Chọn từng bước | 7,26 |
| Thử hết tổ hợp | 7,30 |

Thử hết tổ hợp hơn vá từng gói ở 8% trường hợp và hơn chọn từng bước ở 4%. **Thuật toán không phải điểm mới, không quảng bá như vậy.** Giá trị nằm ở việc thấy đánh đổi và hệ quả của từng quyết định.

### Hệ quả sau khi trúng [50 công ty giả lập]

Ở phương án mở nhiều gói nhất, 42/50 công ty (84%) có ít nhất một gói mà nếu trúng sẽ làm mất gói khác. Tỷ lệ này là 12/12 khi nguồn lực tài chính còn trống dưới 4 tỷ, 19/22 khi từ 4 đến dưới 8 tỷ và 11/16 khi từ 8 tỷ. Các công ty được sinh quanh hồ sơ công ty M nên không đại diện cho thị trường.

### Tốc độ

Tính lại 10 gói mất 0,8 ms ở lần đầu và 3,2 ms khi đổi kịch bản. Tìm phương án cho cả danh mục mất 0,51 giây ở trung vị, 0,9 giây ở ca lâu nhất. Khi máy xách tay giảm xung, cùng phép đo từng lên tới 1,39 và 2,48 giây.

### Phép thử trước khi xây PoC

`python bench/thu_mo_phong.py`, dùng 49 yêu cầu thật do Báo Đấu thầu trích. Báo thường chọn gói đáng chú ý nên mẫu không đại diện.

- Trong 46 gói có yêu cầu hợp đồng tương tự, 24 gói đặt cao hơn rõ rệt so với mức 50% giá gói. Vì vậy phải đọc số trong từng hồ sơ, công thức chỉ dùng để phát hiện số lạ.
- Trên 300 công ty giả lập, tối ưu đạt 10,19 gói so với 10,02 của cách chọn từng bước. Kết luận giống phép đo ở trên.

## 4. Cạnh tranh

### Các đội cùng đề 06 đã công khai

Đọc README ngày 26/12/2026, chỉ để so mức trùng, không dùng mã hay tài liệu của họ. Chỉ thấy các đội mở repo, nên số đội thật có thể nhiều hơn.

| Đội | Trọng tâm họ tự mô tả |
|---|---|
| [BidTrap Hunter](https://github.com/caubenq9999/VNPT_AI) | Chấm thử hồ sơ, tối ưu giá vốn thành 3 cấu hình, Monte Carlo ra tỷ lệ thắng và lợi nhuận kỳ vọng |
| [BidToSite](https://github.com/Little-Boy-z-BidToSite/bidtosite-proposal) | Sàng gói, chọn gói theo quỹ giờ, đối chiếu biện pháp thi công. Đã có app, video, proposal song ngữ |
| [BidProof](https://github.com/phucwebdev/bidproof) | Rà giấy tờ, thư bảo lãnh, phân vai, quy trình bảy bước |
| [VietBid](https://github.com/Edward2106/vietbid-sovereign-ai) | Điểm go/no-go, ma trận tuân thủ, kiểm trước khi nộp. Đã có demo web |

**Hệ quả:** nếu trình bày BizSync như công cụ đọc hồ sơ, chấm điểm hoặc mô phỏng giá thì sẽ trùng ngay. Màn đầu tiên phải cho người xem tự bật một quyết định và thấy điều kiện đổi theo.

### Ma trận chức năng lõi

C: có công bố. P: có một phần. Trống: không thấy trên trang đã đọc, không có nghĩa là không tồn tại.

| Chức năng | Anovatech | BidTrap Hunter | BidToSite | BidWorx | NAVLIN | BizSync |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| 1. Trích yêu cầu kèm nguồn | C | C | C | C | | C |
| 2. Đối chiếu năng lực từng điều kiện | C | C | C | C | | C |
| 3. Gợi ý cách bù thiếu cho một gói | C | P | | C | | C |
| 4. Thử thay đổi, tính lại một gói | P | C | P | | C | C |
| 5. So các cách theo chi phí, thời gian, phần việc, sức chịu | | P | | | | C |
| 6. Một thay đổi, tính lại nhiều gói | | | P | P | P | C |
| 7. Bộ quyết định ít nhất mở nhiều gói nhất | | | | | | C |
| 8. Sức còn lại sau khi trúng gói khác, theo quy tắc đấu thầu | | | | | | C |

Nguồn: [Anovatech](https://dauthau.anovatech.vn/ket-noi-ai), [BidWorx](https://bidworx.io/features/fit-assessment), [NAVLIN](https://www.navlin.com/products/tender), và các repo ở trên.

**Cách tính 30%:** so với từng sản phẩm trong bảng, BizSync có thêm ít nhất 3/8 chức năng (38%), kể cả khi tính ô P là đã có. Nếu gộp cả năm sản phẩm lại thì chỉ còn 2/8, tức 25%, **chưa qua ngưỡng 30%**. Thể lệ không nói cách đếm. Proposal nêu cả hai con số kèm bảng này. Nên hỏi BTC nếu kịp.

Phần đã có ở nơi khác và không được nhận là mới: what-if về giá, tỷ lệ thắng, gợi ý liên danh, quản lý danh mục có kịch bản trong phần mềm quản lý dự án, công cụ tính [bid capacity 2AN - B](https://github.com/tenderzenith/procurement-bid-eligibility-reference) ở Ấn Độ (cùng ý "trừ hợp đồng đang làm", tính cho từng gói).

**Câu khác biệt nên dùng:** "Công cụ hiện có cho biết gói này có hợp với công ty không. BizSync cho biết phải đổi gì để hợp, giá bao nhiêu, và cách đó chịu được đến đâu."

## 5. Bằng chứng nhu cầu

| Dữ kiện | Dùng để nói gì |
|---|---|
| Từ 22/7 đến 22/8/2026, đấu thầu rộng rãi có trung bình 1,32 nhà thầu mỗi gói; 41,93% gói chỉ có một nhà thầu ([Tạp chí Kinh tế Tài chính](https://tapchikinhtetaichinh.vn/dong-bo-cac-giai-phap-nang-cao-hieu-qua-cong-tac-dau-thau-dua-muc-tieu-tang-truong-ve-dich-som-nam-2026-166285.html)) | Một phần thị trường ít người dự. **Đừng dùng một mình:** nguồn khác ghi bình quân 2,76 nhà thầu mỗi gói trong nửa đầu 2026 ([VietNamNet](https://vietnamnet.vn/nhung-con-so-an-tuong-cua-dau-thau-qua-mang-trong-6-thang-dau-nam-2026-2557285.html)). Hai số khác kỳ và có thể khác phạm vi tính |
| Nửa đầu 2026: 36.991 gói qua mạng, 484.935 tỷ đồng ([VietNamNet](https://vietnamnet.vn/nhung-con-so-an-tuong-cua-dau-thau-qua-mang-trong-6-thang-dau-nam-2026-2557285.html)) | Quy mô hoạt động đấu thầu. Không dùng làm doanh thu thị trường |
| Hai ca cụ thể: gói 8,028 tỷ tại Đà Nẵng, thành viên liên danh có tài sản ròng 2025 âm 18,919 tỷ; gói trường tiểu học 10,215 tỷ, thành viên âm 6,66 tỷ. Ngoài ra có nhà thầu bị loại vì nhân sự không huy động được ([Báo Đấu thầu, 14/7/2026](https://baodauthau.vn/muon-kieu-tu-truot-cua-nha-thau-post202678.html)) | Điều kiện của đối tác và nhân sự quyết định việc bị loại, cần kiểm trước khi lập hồ sơ |
| Lãnh đạo hiệp hội nhà thầu: khoảng 90% vi phạm hợp đồng do thiếu năng lực, tài chính ([Báo Đấu thầu](https://baodauthau.vn/nha-thau-duoi-nang-luc-va-chuoi-he-luy-keo-dai-post201645.html)) | Nhận quá sức là rủi ro thật. Đây là ý kiến một người, không phải thống kê |
| Có gói huỷ vì cách ghi cam kết tín dụng ([Báo Đấu thầu](https://baodauthau.vn/huy-thau-vi-khong-co-nha-thau-dap-ung-goc-khuat-tu-khau-danh-gia-hsdt-post207469.html)) | Cam kết tín dụng cần được kiểm câu chữ, không chỉ số tiền |

**Lỗ hổng lớn nhất:** chưa có phỏng vấn hay khảo sát người làm thầu. Proposal chỉ được dẫn nguồn công khai và phải nói rõ điều này.

## 6. Thị trường

| Lớp | Số khách | Cách tính |
|---|---:|---|
| TAM | 220.360 | Nhà thầu đã đăng ký trên hệ thống quốc gia, năm 2025 ([Dân trí](https://dantri.com.vn/cong-nghe/dau-thau-qua-mang-2025-nam-tang-toc-cua-cai-cach-minh-bach-hieu-qua-dau-tu-cong-20251227230824772.htm)) |
| SAM | tối đa khoảng 24.600 | Trần của nhóm dự từ 12 gói mỗi năm: 106.113 gói qua mạng năm 2025 ([Thanh Niên](https://thanhnien.vn/nam-2025-gan-100-goi-thau-trien-khai-qua-he-thong-dau-thau-qua-mang-quoc-gia-18525122909584617.htm)) x 2,78 nhà thầu mỗi gói cùng năm (VietNamNet) / 12 |
| SOM | 300 | Mục tiêu năm thứ ba, bằng 1,2% của trần SAM. Đây là giả định của đội |

- Trần SAM là phép chia, không phải số đếm. Số thật nhỏ hơn vì nhiều nhà thầu dự thưa hoặc dự dày hơn 12 gói. Liên danh có thể được đếm là một nhà thầu, nên đây là con số gần đúng. Đếm từ dữ liệu kết quả đấu thầu công khai sẽ thay được nó.
- Giá dự kiến 12 triệu đồng mỗi năm là giả định, chưa hỏi người mua nào.
- Mốc tham khảo: các gói phần mềm tra cứu của DauThau.info được niêm yết khoảng 8 đến 21 triệu mỗi năm. Số này đọc từ kết quả tìm kiếm, trang gốc chặn truy cập tự động, cần mở tay để kiểm.

## 7. Chưa kiểm chứng

- Nhu cầu và mức sẵn lòng trả tiền
- Độ chính xác của LLM và VNPT AI trên hồ sơ mời thầu
- Độ chính xác trên PDF gốc của bên mời thầu và bản scan
- Toàn văn phụ lục mẫu Thông tư 79
- Cách BTC đếm 30%
- Số đội khác làm cùng hướng nhưng không công khai
