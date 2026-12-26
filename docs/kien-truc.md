# Kiến trúc và công nghệ

Thiết kế đề xuất cho MVP. Chưa có phần nào được triển khai ngoài bản thử trong [poc/](../poc/).

## 1. Tổng thể

```mermaid
flowchart TB
  W[Giao diện web] --> API[API]
  API --> DOC[Đọc tài liệu]
  API --> AST[Trợ lý hội thoại]
  API --> ENG[Engine mô phỏng]
  DOC --> EX[Trích điều kiện]
  EX --> RV[Người dùng duyệt]
  RV --> DB[(Cơ sở dữ liệu)]
  AST -->|gọi engine| ENG
  ENG <--> DB
  DOC -.-> OCR[VNPT OCR]
  EX -.-> LLM[LLM]
  AST -.-> LLM
```

Nét đứt là dịch vụ ngoài. Nguyên tắc chính: **LLM đọc và giải thích, engine tính.** Mọi con số người dùng thấy đều đến từ hồ sơ đã duyệt hoặc từ engine.

## 2. Công nghệ

| Lớp | Lựa chọn | Lý do |
|---|---|---|
| Giao diện | React, TypeScript, Vite | Bảng gói thầu cần cập nhật ngay khi bật tắt thay đổi |
| API | Python 3.12, FastAPI, Pydantic | Dùng chung một lược đồ cho trích xuất, API và engine |
| Đọc tài liệu | pdfplumber, VNPT OCR cho bản scan | Giữ được số trang và bảng |
| Engine | Python thuần, NumPy | Dễ kiểm thử, chạy lại cho cùng kết quả |
| Cơ sở dữ liệu | SQLite cho MVP, PostgreSQL khi triển khai | Demo không cần máy chủ riêng |
| Kiểm thử | pytest, bộ ca tính tay | Engine phải khớp đáp án |

**Dự phòng khi dịch vụ ngoài lỗi hoặc chưa được cấp quyền:**

| Phần | Chọn | Dự phòng |
|---|---|---|
| OCR | VNPT SmartReader | Ưu tiên hồ sơ PDF có lớp chữ; nhập tay phần scan |
| Hỏi đáp hồ sơ | VNPT SmartBot nâng cao | Tìm theo trang trong ứng dụng |
| LLM trích xuất và gọi hàm | Mô hình BTC cho phép | Mẫu nhận dạng cho bảng năng lực, cộng biểu mẫu xác nhận |
| Tìm phương án | Thử hết tổ hợp | HiGHS qua SciPy khi trên 15 thay đổi |

Chưa xác nhận: hạn mức API VNPT, tên và quyền dùng từng dịch vụ, danh sách mô hình bên thứ ba ở Vòng 2.

**Giấy phép:** FastAPI, Pydantic, pdfplumber, SciPy, React là mã nguồn mở, cần khai đúng giấy phép của phiên bản dùng. Tránh PyMuPDF trong sản phẩm vì dùng AGPL hoặc giấy phép thương mại. [bidlint](https://github.com/yigitcan-ozturk/bidlint) (MIT) có cách chuẩn hoá đơn vị và báo bằng chứng đáng học, dùng thì phải ghi nguồn.

## 3. Mô hình dữ liệu

```mermaid
erDiagram
  direction LR
  TENDER ||--o{ DOCUMENT : "có hồ sơ"
  TENDER ||--o{ REQUIREMENT : "đặt ra"
  DOCUMENT ||--o{ REQUIREMENT : "là nguồn của"
  COMPANY ||--o{ CAPABILITY : "có"
  DOCUMENT |o--o{ CAPABILITY : "chứng minh"
  COMPANY ||--o{ LEVER : "có thể thử"
  COMPANY ||--o{ SCENARIO : "lập"
  SCENARIO }o--o{ LEVER : "bật"
  SCENARIO }o--o{ TENDER : "giả định trúng"
```

| Bảng | Trường chính |
|---|---|
| `tender` | mã gói, tên, loại gói, giá, thời gian thực hiện, hạn đóng thầu, phiên bản hồ sơ |
| `document` | tên file, mã băm, số trang, ngày tải, thuộc gói thầu hay công ty |
| `requirement` | loại, phép so, ngưỡng, đơn vị, cách tính khi liên danh, trang nguồn, câu trích, trạng thái duyệt, ngày hiệu lực |
| `company` | tên, cờ `is_synthetic` để giao diện luôn ghi nhãn giả lập |
| `capability` | loại (hợp đồng cũ, doanh thu, tài chính, hợp đồng đang làm, nhân sự), giá trị, thời gian, chứng từ |
| `lever` | loại thay đổi, tác động, chi phí, số ngày cần, trạng thái `planned` hoặc `verified` |
| `scenario` | tên, các thay đổi đang bật, các gói giả định trúng |

Kết quả từng điều kiện được tính lại từ `scenario`, không lưu làm dữ liệu gốc. Mỗi kết quả là `pass`, `fail` hoặc `unknown`, kèm giá trị đang có, giá trị cần và lý do.

Ví dụ một điều kiện (giá trị minh hoạ):

```json
{
  "type": "similar_contract",
  "operator": ">=",
  "threshold": 9480000000,
  "unit": "VND",
  "joint_venture": "per_member_share",
  "source": { "document_id": "tender-a", "page": 31, "quote": "..." },
  "review_status": "approved"
}
```

## 4. Engine

| Hàm | Việc |
|---|---|
| `evaluate(state, tender)` | So từng điều kiện với năng lực. Thiếu dữ liệu thì trả `unknown`, không tự chuyển thành đạt |
| `apply(state, levers)` | Tạo trạng thái mới sau khi bật các thay đổi |
| `award(state, tender)` | Trừ nguồn lực tài chính và nhân sự khi giả định trúng một gói |
| `search(state, tenders, limits)` | Thử các tổ hợp thay đổi, trả ba phương án: ít thay đổi nhất, mở nhiều gói nhất, chịu được khi trúng dồn |

Công thức và giới hạn áp dụng nằm ở [nghien-cuu.md, mục 2](nghien-cuu.md#2-quy-tắc-làm-nền-cho-mô-phỏng). Tiêu chí kỹ thuật cần nhận định luôn để người xét.

## 5. Vai trò AI

| Việc | Ai làm | Vì sao |
|---|---|---|
| Đọc bảng, câu điều kiện, ngoại lệ trong hồ sơ dài | OCR và LLM, người duyệt | Mỗi hồ sơ viết khác nhau, biểu mẫu cứng không bao hết |
| Ghép chứng từ với điều kiện | LLM đề xuất, người duyệt | Cần hiểu tính chất tương tự của hợp đồng |
| Hiểu câu "nếu thuê thêm một chỉ huy trưởng thì sao" | LLM gọi hàm mô phỏng | Người dùng không phải học biểu mẫu |
| Tính đạt hay thiếu, tính sau khi trúng, tìm phương án | Mã thường | Phải đúng, lặp lại được, giải thích được |
| Giải thích kết quả | LLM, chỉ dùng số từ engine | Đọc nhanh, vẫn truy được nguồn |

MVP dùng một trợ lý có công cụ, không dùng nhiều agent. Chỉ thêm agent phản biện nếu phép thử T5 trong [kế hoạch](ke-hoach.md#4-nghiệm-thu) cho thấy giảm lỗi.

Bước người duyệt là bắt buộc: một [luận văn Uppsala](https://uu.diva-portal.org/smash/get/diva2:2064793/FULLTEXT01.pdf) thử LLM trên 78 tài liệu thầu thật đạt độ phủ 87,3% nhưng độ chính xác chỉ 37,9%.

## 6. Dữ liệu và an toàn

- **Gói thầu:** đội tự tải khoảng 8 hồ sơ mời thầu công khai trên Hệ thống mạng đấu thầu quốc gia: 4 xây lắp, 2 hàng hoá, 2 dịch vụ. Ghi mã gói, ngày tải, bản sửa đổi. Kiểm điều khoản sử dụng trước khi đưa file vào repo công khai.
- **Doanh nghiệp:** một hồ sơ giả lập có nhãn trên mọi màn hình. Không dùng tên, chứng chỉ hay hợp đồng của người thật.
- **Đáp án chuẩn:** hai người gắn nhãn độc lập, chốt chỗ lệch trước khi chạy AI. Giữ 3 hồ sơ chỉ để kiểm cuối.
- **Hồ sơ thật của doanh nghiệp:** không nhận trong cuộc thi.
- **Chặn dùng sai:** đối tác, nhân sự, chứng từ chỉ được thử ở dạng "dự kiến" cho đến khi có tài liệu. Liên danh phải khai phần việc từng bên; không gợi ý liên danh chỉ để mượn hồ sơ. Không gợi ý trao đổi giá với đối thủ.

## 7. Cấu trúc mã dự kiến

```
backend/
  app/        API, đọc tài liệu, trích điều kiện, engine, mô hình dữ liệu
  tests/      ca tính tay và kiểm thử
frontend/     giao diện web
data/         hồ sơ công ty giả lập và đáp án chuẩn
docs/         tài liệu dự án
poc/          bản thử engine ban đầu
```
