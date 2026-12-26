# Hướng dẫn cho agent

BidTwin, VNPT AI Hackathon 2026, Track 1, đề 06. Đọc [README.md](README.md) trước, rồi mở tài liệu trong `docs/` theo việc đang làm.

## Đặt file ở đâu

| Nơi | Dùng cho |
|---|---|
| `README.md` | Giới thiệu dự án cho người đọc lần đầu. Ngắn, không ghi quy ước nội bộ hay hướng dẫn cho agent |
| `docs/` | Tài liệu đội đang dùng để làm dự án. Mỗi chủ đề một file, sửa file cũ thay vì tạo bản mới. Ảnh ở `docs/images/` |
| `poc/` | Bản thử phép tính và dữ liệu gói thầu thật |
| `archive/` | Thứ không còn dùng hằng ngày nhưng có thể phải tra lại: nguồn đã lưu, ý tưởng cũ. Không đưa lên git, không dẫn link từ README hay `docs/` |
| `AGENTS.md` | Quy ước cho agent. `CLAUDE.md` chỉ trỏ tới file này |

- Lưu mọi thứ liên quan đến dự án trong repo. Thư mục tạm bên ngoài chỉ để nháp, xong việc thì dọn.
- File không còn dùng và không cần tra lại thì xoá. Không để cache, file xuất thử hay bản trùng.
- Trình bày ý tưởng cho đội bằng Markdown và ảnh. Không tạo thêm PDF hay HTML nếu không được yêu cầu.
- Khi đổi ý tưởng hoặc workflow, sửa cùng lúc README, `docs/images/workflow.svg`, `workflow.png` và tài liệu liên quan.

## Nguyên tắc sản phẩm

- LLM trích xuất và giải thích. Engine tính đạt hay thiếu. LLM không tự đưa ra con số.
- Thiếu dữ liệu thì trả "chưa rõ" và hỏi lại, không sinh bằng chứng.
- Không hiển thị phần trăm thắng thầu, không tự kết luận tuân thủ pháp luật.
- Công ty, đối tác và sự kiện giả lập phải có nhãn.
- Tách rõ số thật, số suy ra và số giả lập. Không bịa số liệu, khảo sát hay điểm mới.

## Giới hạn

- Chỉ commit, push, deploy hoặc nộp bài khi được yêu cầu.
- Không đưa thông tin cá nhân hay nội dung dự án vào yêu cầu gửi ra dịch vụ ngoài.
- Không chép mã, tài liệu hay ý tưởng của đội khác hoặc PolicyTwin. Thư viện mã nguồn mở phải ghi giấy phép.
- Không thu thập hàng loạt từ website. `dauthau.anovatech.vn` cấm bot AI trong robots.txt.

## Cách viết

Tiếng Việt tự nhiên, ngắn, có nguồn cho số liệu. Không dùng gạch ngang dài.

## Chạy bản thử

Python 3.12 và `numpy`:

```
python poc/thu_mo_phong.py   # ba phép thử trong docs/nghien-cuu.md
python poc/vi_du.py          # ví dụ công ty M trong README
```
