# Hướng dẫn cho agent

BizSync (tên cũ: BidTwin), VNPT AI Hackathon 2026, Track 1, đề 06. Đọc [README.md](README.md) trước, rồi mở tài liệu trong `docs/` theo việc đang làm.

## Đặt file ở đâu

| Nơi | Dùng cho |
|---|---|
| `README.md` | Giới thiệu dự án cho người đọc lần đầu. Ngắn, không ghi quy ước nội bộ hay hướng dẫn cho agent |
| `docs/` | Tài liệu đội đang dùng để làm dự án. Mỗi chủ đề một file, sửa file cũ thay vì tạo bản mới. Ảnh ở `docs/images/`, logo ở `docs/brand/` |
| `bizsync/` | Ứng dụng PoC. Lược đồ chung ở `models.py`, giao diện ở `web/` |
| `data/` | Gói thầu trích từ nguồn công khai (ghi URL và ngày đọc), công ty giả lập, đáp án chép tay |
| `tests/`, `bench/` | Kiểm thử và phép đo. Không sửa đáp án hay kỳ vọng để cho đạt |
| `proposal/` | Bản nộp tiếng Việt và tiếng Anh. Chỉ đưa PDF tiếng Việt lên git, bản tiếng Anh và DOCX giữ ở máy. Số liệu hai bản phải trùng nhau và trùng `bench/ket-qua.json` |
| `archive/` | Thứ không còn dùng hằng ngày nhưng có thể phải tra lại: nguồn đã lưu, ý tưởng cũ, bản proposal trước, script tạo hình và proposal (`archive/proposal-nguon/`). Không đưa lên git, không dẫn link từ README hay `docs/` |
| `AGENTS.md` | Quy ước cho agent. `CLAUDE.md` chỉ trỏ tới file này |

- Lưu mọi thứ liên quan đến dự án trong repo. Thư mục tạm bên ngoài chỉ để nháp, xong việc thì dọn.
- File không còn dùng và không cần tra lại thì xoá. Không để cache, file xuất thử hay bản trùng.
- Trình bày ý tưởng cho đội bằng Markdown và ảnh. Không tạo thêm PDF hay HTML nếu không được yêu cầu.
- Khi đổi ý tưởng hoặc workflow, sửa cùng lúc README, hình workflow và tài liệu liên quan. Không sửa tay SVG, PNG hay DOCX: sửa `hinh.py`, `noi_dung.py` rồi chạy lại, xem lại từng trang PDF.
- Hình trên README và docs có hai bản: nền sáng và nền tối (`-toi`), đều trong suốt. Quy ước màu, chữ, logo ở [docs/nhan-dien.md](docs/nhan-dien.md).

## Nguyên tắc sản phẩm

- Trục chính là thử quyết định cho một gói: điều kiện, chi phí, thời gian, phần việc, sức chịu. Danh mục và giả định trúng thầu chỉ là phần bổ trợ, không đưa lên làm câu mở đầu.
- LLM trích xuất và giải thích. Engine tính đạt hay thiếu. LLM không tự đưa ra con số.
- Thiếu dữ liệu thì trả "chưa rõ" và hỏi lại, không sinh bằng chứng.
- Không hiển thị phần trăm thắng thầu, không tự kết luận tuân thủ pháp luật.
- Công ty, đối tác, chi phí, số ngày và sự kiện giả lập phải có nhãn.
- Tách rõ số thật, số suy ra và số giả lập. Không bịa số liệu, khảo sát hay điểm mới.

## Giới hạn

- Chỉ commit, push, deploy hoặc nộp bài khi được yêu cầu. Commit không ghi Claude hay agent khác là đồng tác giả.
- Không đưa thông tin cá nhân hay nội dung dự án vào yêu cầu gửi ra dịch vụ ngoài.
- Không chép mã, tài liệu hay ý tưởng của đội khác hoặc PolicyTwin. Thư viện mã nguồn mở phải ghi giấy phép.
- Không thu thập hàng loạt từ website. `dauthau.anovatech.vn` cấm bot AI trong robots.txt.

## Cách viết

Tiếng Việt tự nhiên, ngắn, có nguồn cho số liệu. Không dùng gạch ngang dài.

## Chạy và kiểm

Python 3.12, Node 22 trở lên cho kiểm thử trình duyệt:

```
pip install -r requirements.txt
python -m bizsync        # http://127.0.0.1:8600
python -m pytest -q
node tests/e2e.mjs       # tự mở máy chủ riêng, cần Edge hoặc Chrome
python bench/do.py       # ghi lại bench/ket-qua.json
python bench/do_pdf.py   # in bản trích ra PDF rồi đọc lại, ghi bench/ket-qua-pdf.json
python archive/proposal-nguon/hinh.py          # vẽ lại hình, thêm tên để vẽ riêng một hình
python archive/proposal-nguon/tao.py <thư mục>  # dựng DOCX và PDF, cần Word
```

Đổi engine hoặc bộ đọc thì chạy cả bốn lệnh kiểm (hai lệnh `bench/` cách nhau, vì `do.py` đo tốc độ). Số trong README, docs và proposal phải lấy từ kết quả mới.
