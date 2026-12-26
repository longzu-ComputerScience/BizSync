# Kiến trúc và công nghệ

Mô tả bản PoC đang chạy. Phần chưa chạy được ghi rõ.

## 1. Tổng thể

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/kien-truc-toi.png">
  <img src="images/kien-truc.png" alt="Kiến trúc: đầu vào, đọc, kiểm chứng, người duyệt, mô hình năng lực, engine và giao diện. Khung nét đứt là phần tích hợp sau">
</picture>

Nguyên tắc chính: **AI đọc và hiểu câu hỏi, engine tính.** Mọi con số người dùng thấy đều đến từ hồ sơ đã duyệt hoặc từ engine.

| Phần | File | Việc |
|---|---|---|
| Bộ đọc | [extract.py](../bizsync/extract.py) | Lấy ngưỡng từ câu biểu mẫu của Bộ Tài chính, kèm câu gốc, dòng và trang |
| Kiểm chứng | [verify.py](../bizsync/verify.py) | Số có trong câu trích, câu đúng tiêu chí, số khớp công thức mẫu, báo tiêu chí chưa đọc được |
| Engine | [engine.py](../bizsync/engine.py) | Tính ba trạng thái, trừ nguồn lực khi trúng, truy nguyên nhân |
| Phòng thử | [lab.py](../bizsync/lab.py) | Tác động từng quyết định, tình huống xấu, so các cách làm cho một gói |
| Trợ lý | [assistant.py](../bizsync/assistant.py) | Đổi câu hỏi thành lệnh, trả lời bằng kết quả engine |
| Chỗ cắm LLM | [llm.py](../bizsync/llm.py) | Gọi dịch vụ theo giao diện chat completions. Mặc định tắt, chưa chạy với mô hình nào |
| Kế hoạch | [plan.py](../bizsync/plan.py) | Việc bắt buộc, việc dự phòng, hạn, chứng từ và cách ứng phó cho gói đang xét, xuất Word |
| API và giao diện | [main.py](../bizsync/main.py), [web/](../bizsync/web) | FastAPI và một trang web bảy màn: giới thiệu, năng lực, gói thầu, thử quyết định, so cách làm, kế hoạch, danh mục |
| Lưu trữ | [store.py](../bizsync/store.py) | Hai bộ dữ liệu tách nhau: mẫu và hồ sơ riêng. Tự tạo quyết định để thử từ chứng từ thiếu và đối tác đã khai, giữ quyết định người dùng tự đặt |

## 2. Công nghệ

| Lớp | Đang dùng | Khi triển khai |
|---|---|---|
| Giao diện | HTML, CSS, JavaScript thuần, không cần bước build | Giữ nguyên cho tới khi cần nhiều người cùng sửa |
| API | Python 3.12, FastAPI, Pydantic | Thêm đăng nhập, phân quyền theo công ty |
| Đọc tài liệu | pypdf cho PDF có lớp chữ, kể cả bảng đơn giản | VNPT đọc tài liệu cho bản scan và bảng phức tạp |
| Engine | Python thuần, thử hết tổ hợp | HiGHS qua SciPy khi danh sách trên 15 quyết định |
| Lưu trữ | File JSON trong `data/` (demo) và `var/` (người dùng sửa) | PostgreSQL, có lịch sử phiên bản |
| Kiểm thử | pytest, thao tác thật trên trình duyệt qua DevTools | Thêm chạy tự động khi đẩy mã |

Chọn JavaScript thuần vì PoC chỉ có bảy màn và cần chạy bằng một lệnh. Mỗi màn có địa chỉ riêng nên dùng được nút lùi, tiến của trình duyệt.

**Giao diện:** kiểu dáng gom trong một file [app.css](../bizsync/web/app.css), hình "thanh và vạch" trong [vach.js](../bizsync/web/vach.js). Quy ước màu, chữ ở [nhan-dien.md](nhan-dien.md). Chuyển động tắt khi máy đặt giảm chuyển động.

| Đường dẫn chính | Trả về |
|---|---|
| `POST /api/lab/{code}` | Trạng thái một gói với các quyết định đang bật |
| `POST /api/paths/{code}` | Các cách làm đáng cân nhắc và số tổ hợp đã thử |
| `POST`, `PUT`, `DELETE /api/levers` | Tự đặt quyết định, sửa chi phí và số ngày, xoá |
| `POST /api/board`, `/api/search` | Cả danh mục |
| `POST /api/plan`, `/api/plan.docx` | Kế hoạch trên màn hình và file Word |
| `POST /api/extract`, `/api/tenders` | Đọc văn bản, lưu gói đã duyệt |
| `POST /api/ask` | Câu "nếu... thì sao" |

**Giấy phép thư viện:** FastAPI, Pydantic, python-docx, pytest (MIT); uvicorn, pypdf, HTTPX (BSD-3-Clause); python-multipart (Apache-2.0). Phông Be Vietnam Pro (SIL OFL 1.1). Phép thử ban đầu trong `bench/` dùng thêm NumPy (BSD-3-Clause). Không dùng PyMuPDF trong sản phẩm vì giấy phép AGPL.

**Biến môi trường:** `PORT`, `BIZSYNC_VAR` (nơi lưu dữ liệu người dùng), `BIZSYNC_LLM_URL`, `BIZSYNC_LLM_MODEL`, `BIZSYNC_LLM_KEY`. Không ghi khoá vào repo.

## 3. Mô hình dữ liệu

```mermaid
erDiagram
  direction LR
  TENDER ||--o{ REQUIREMENT : "đặt ra"
  REQUIREMENT ||--|| SOURCE : "có câu gốc"
  WORKSPACE ||--o{ TENDER : "đang theo"
  WORKSPACE ||--|| PARTY : "công ty"
  WORKSPACE ||--o{ PARTY : "đối tác"
  PARTY ||--o{ CONTRACT : "đã làm"
  PARTY ||--o{ ONGOING : "đang làm"
  PARTY ||--o{ PERSON : "nhân sự"
  WORKSPACE ||--o{ LEVER : "có thể thử"
  SCENARIO }o--o{ LEVER : "bật"
  SCENARIO }o--o{ TENDER : "giả định trúng"
```

- Lược đồ nằm trong [models.py](../bizsync/models.py), dùng chung cho bộ đọc, API và engine.
- Kết quả luôn được tính lại từ `Scenario`, không lưu làm dữ liệu gốc.
- Mỗi tiêu chí trả `pass`, `fail` hoặc `unknown`, kèm giá trị đang có, giá trị cần và phép tính.
- Gói đạt nhờ quyết định chưa làm có cờ `planned`. Giao diện ghi "Đủ điều kiện nếu làm xong các việc đã chọn".
- Quyết định người dùng tự đặt nằm ở `custom`, chi phí và số ngày đã sửa nằm ở `tweaks`. Cả hai không ghi đè hồ sơ gốc.
- Công ty giả lập có cờ `synthetic`. Tên bộ dữ liệu đang dùng luôn hiện ở góc trên.
- Hồ sơ riêng bắt đầu trống, không mượn số của công ty mẫu. Ô chưa khai cho kết quả `unknown`. Khôi phục mẫu không đụng tới hồ sơ riêng.

## 4. Engine

[engine.py](../bizsync/engine.py) trả lời "với các quyết định này, gói nào đạt". [lab.py](../bizsync/lab.py) chỉ đổi đầu vào rồi hỏi lại engine, nên hai phần không thể cho hai đáp án khác nhau.

| Hàm trong `engine.py` | Việc |
|---|---|
| `tender` | So năm nhóm điều kiện của một gói: doanh thu, tài chính, hợp đồng tương tự, nhân sự, tư cách. Thử cả dự độc lập và liên danh |
| `board` | Tính mọi gói cho một kịch bản, so với hiện tại |
| `because`, `broken_by` | Bỏ thử từng thay đổi hoặc từng gói trúng để tìm nguyên nhân thật |
| `search` | Bộ quyết định mở nhiều gói nhất trong danh mục |
| `rescue`, `unlocks` | Việc làm thêm để giữ lại hoặc mở một gói |

| Hàm trong `lab.py` | Việc |
|---|---|
| `relevant` | Quyết định nào có thể đổi kết quả của gói này |
| `view` | Kết quả hiện tại, tác động của từng quyết định, chi phí, số ngày, phần việc giữ lại |
| `shocks` | Bảy tình huống xấu, mỗi tình huống lấy ca bất lợi nhất |
| `paths` | Thử hết tổ hợp, bỏ cách nào thua cách khác trên cả bốn mặt: chi phí, thời gian, phần việc, số tình huống chịu được |
| `fallback` | Với tình huống chưa chịu được, tìm một quyết định bù được |

**Bảy tình huống xấu:** mất một chỉ huy trưởng, mất một kỹ thuật thi công, mất một cán bộ an toàn, một hợp đồng tương tự không được công nhận, nguồn lực tài chính bị tính thấp hơn 15%, doanh thu giảm 10%, trúng một gói khác trước. Mức 15% và 10% là giả định của đội. Kết quả là "chịu được" hoặc "không", không phải xác suất.

Công thức và giới hạn áp dụng nằm ở [nghien-cuu.md, mục 2](nghien-cuu.md#2-quy-tắc-làm-nền-cho-mô-phỏng). Nhân sự được xếp bằng ghép cặp, mỗi người chỉ giữ một vị trí. Thiết bị, bằng cấp, đề xuất kỹ thuật và giá để người xét, app liệt kê riêng.

**Đơn giản hoá đã biết:** liên danh tính hai bên; giá trúng lấy bằng giá gói; các gói được coi là trùng thời gian; giá trị gói trúng chia đều theo tháng.

## 5. Vai trò AI

| Việc | Ai làm | Trạng thái |
|---|---|---|
| Đọc câu theo biểu mẫu chuẩn, nối câu bị ngắt dòng trong PDF | Mẫu nhận dạng | Đang chạy |
| Đọc câu viết tự do, gói nhiều loại công trình, phân loại hàng hoá | LLM, rồi kiểm chứng, rồi người duyệt | Có chỗ cắm, chưa chạy |
| Đọc bản scan, bảng phức tạp | VNPT đọc tài liệu | Chưa tích hợp |
| Hiểu câu "nếu... thì sao" | Mẫu câu; LLM khi có khoá | Mẫu câu đang chạy |
| Đạt hay thiếu, sau khi trúng, tìm phương án | Mã thường | Đang chạy |

![Bấm vào một thanh: phép tính và câu gốc được tô sáng trong hồ sơ mời thầu](images/man-hinh-can-cu.png)

**Vì sao cần LLM ở khâu đọc:** trên 8 gói chưa từng thấy, bộ đọc theo mẫu bỏ sót 2 trong 20 ngưỡng, đều ở gói gộp nhiều loại công trình trong một câu. Nó cũng không phân loại được hàng hoá ở 3 trong 4 gói hàng hoá.

**Rào chắn khi bật LLM:** loại câu trích không có trong văn bản, số không nằm trong câu trích, và câu trích nói về tiêu chí khác. Phần còn lại vẫn qua kiểm công thức và người duyệt.

**Điều kiện để LLM thay bộ đọc theo mẫu:** đúng nhiều hơn 18/20 trên cùng tập ngoài mẫu và không có số sai lọt qua kiểm chứng.

### Một trợ lý hay nhiều agent

Đã cân nhắc ba agent: đọc tài liệu, đề xuất phương án, kiểm chứng. PoC **không** dùng, vì:

| Agent | Đánh giá |
|---|---|
| Đề xuất phương án | Không lợi. Danh sách quyết định hữu hạn, engine thử hết các cách cho một gói trong 0,09 giây ở trung vị và luôn cho cùng đáp án. LLM chỉ có thể bằng hoặc kém |
| Kiểm chứng | Có giá trị, nhưng làm bằng quy tắc trước. Kiểm trên lỗi cố ý chèn, quy tắc bắt được toàn bộ các loại lỗi đã thử. Một LLM kiểm LLM không phải đáp án chuẩn |
| Đọc tài liệu | Cần, nhưng là một lượt gọi có lược đồ, chưa cần agent riêng |

Chỉ thêm agent đọc thứ hai khi có số đo cho thấy nó bắt được lỗi mà quy tắc bỏ lọt, tính cả thời gian và chi phí gọi.

## 6. Dữ liệu và an toàn

- **Gói thầu:** 18 trích đoạn từ trang công khai, mỗi file ghi nguồn và ngày đọc. Chỉ giữ phần thông tin gói và tiêu chuẩn năng lực.
- **Doanh nghiệp:** một công ty và hai đối tác giả lập. Không dùng tên, chứng chỉ hay hợp đồng của người thật.
- **Hồ sơ thật của doanh nghiệp:** không nhận trong cuộc thi.
- **Văn bản tải lên là dữ liệu, không phải chỉ dẫn.** Giao diện thoát ký tự và có chính sách CSP. PoC chỉ mở trên máy cục bộ, chưa có đăng nhập.
- **Chặn dùng sai:** đối tác, nhân sự, chứng từ chỉ là "dự kiến" cho tới khi có tài liệu. Không gợi ý liên danh chỉ để mượn hồ sơ. Không gợi ý trao đổi giá với đối thủ.

## 7. Cấu trúc mã

```
bizsync/    ứng dụng: bộ đọc, kiểm chứng, engine, API, giao diện
data/       gói thầu trích từ nguồn công khai, công ty giả lập, đáp án chép tay
tests/      kiểm thử engine, bộ đọc, API và thao tác trên trình duyệt
bench/      các phép đo và kết quả
docs/       tài liệu dự án
proposal/   bản nộp Vòng 1, PDF tiếng Việt
```
