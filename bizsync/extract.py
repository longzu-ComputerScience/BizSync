"""Đọc bảng tiêu chuẩn năng lực trong E-HSMT bằng mẫu câu của biểu mẫu Bộ Tài chính.

Mỗi giá trị đọc được đều giữ dòng và câu trích. Không thấy thì để trống, không đoán.
"""
from __future__ import annotations

import io
import re
import unicodedata

from .models import Position, Requirement, Source, Tender
from .verify import verify

NUM = r"(\d{1,3}(?:[.,]\d{3})+|\d{4,})"


def money(s: str) -> int:
    return int(re.sub(r"\D", "", s))


def plain(s: str) -> str:
    """Bỏ dấu, viết thường, để so khớp."""
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


# Dòng bắt đầu bằng các nhãn này là ô mới, không phải phần nối của câu trước
LABEL = re.compile(r"(?:[-•*] |Yêu cầu(?: về .*)?$|(?:Số TBMT|Số hiệu|Chủ đầu tư$|Tên gói|Lĩnh vực|Chi tiết nguồn|Hình thức|Loại hợp đồng|Phương thức|Quy trình|Thời điểm đóng|"
                   r"Thời gian thực hiện|Địa điểm|Giá gói|Tiêu chuẩn|Năng lực|Vị trí công việc|Số lượng|Trình độ|Kinh nghiệm (?:thực hiện|trong|cv)|Doanh thu bình quân hằng năm|Loại thiết bị|Đặc điểm))")


def unwrap(lines: list[str], pages: list[int] | None = None) -> tuple[list[str], list[int]]:
    """Nối lại câu bị ngắt theo bề rộng trang hoặc ô bảng. Dòng đã nối giữ số trang của dòng đầu."""
    out, at = [], []
    for i, ln in enumerate(lines):
        prev = out[-1] if out else ""
        # Câu dài chưa có dấu kết. Dấu hai chấm và ký hiệu như (13), (V) không phải dấu kết
        open_end = len(prev.split()) >= 8 and (prev[-1] not in '.;")' or re.search(r"\((?:\d{1,2}|[VX])\)$", prev))
        if prev and not LABEL.match(ln) and (ln[0].islower() or ln[0] in "(≥>" or open_end):
            out[-1] = f"{prev} {ln}"
        else:
            out.append(ln)
            at.append(pages[i] if pages else 0)
    return out, at


def read_pdf(data: bytes) -> tuple[str, list[int]]:
    """Trả văn bản đã nối dòng và trang của từng dòng. Chỉ đọc được PDF có lớp chữ."""
    from pypdf import PdfReader

    sheets = [[ln.strip() for ln in (p.extract_text() or "").splitlines() if ln.strip()] for p in PdfReader(io.BytesIO(data)).pages]
    # Chỉ bỏ số trang khi trang nào cũng có và tăng đều. Một số lẻ ở cuối trang có thể là dữ liệu trong bảng
    for end in (0, -1):
        nums = [re.fullmatch(r"(?:Trang )?(\d{1,3})(?: ?/ ?\d{1,3})?", s[end]) if s else None for s in sheets]
        if len(sheets) > 1 and all(nums) and all(int(b[1]) - int(a[1]) == 1 for a, b in zip(nums, nums[1:])):
            for s in sheets:
                s.pop(end)
    lines = [ln for s in sheets for ln in s]
    pages = [i for i, s in enumerate(sheets, 1) for _ in s]
    lines, pages = unwrap(lines, pages)
    return "\n".join(lines), pages


class _Doc:
    """Tra từ vị trí ký tự ra dòng và trang."""

    def __init__(self, text: str, pages: list[int] | None):
        self.text = re.sub(r"[ \t\u00a0]+", " ", text.replace("\r", ""))
        self.pages = pages
        self.starts = [0] + [m.end() for m in re.finditer("\n", self.text)]

    def source(self, start: int, end: int) -> Source:
        import bisect

        n = bisect.bisect_right(self.starts, start)
        q = re.sub(r"\s+", " ", self.text[start:end]).strip()
        page = self.pages[n - 1] if self.pages and n <= len(self.pages) else None
        return Source(line=n, page=page, quote=q)

    def find(self, pattern: str, start=0, end=None):
        return re.compile(pattern, re.S | re.I).search(self.text, start, len(self.text) if end is None else end)


def _kind(s: str):
    p = plain(s)
    if "giao thong" in p or "duong bo" in p:
        return "road"
    if "ha tang" in p:
        return "infra"
    if "dan dung" in p:
        return "civil"
    if "cong nghe thong tin" in p:
        return "it"
    return "other"


ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4}


def _role(title: str) -> str:
    p = plain(title)
    if "chi huy truong" in p:
        return "manager"
    if "an toan" in p:
        return "safety"
    if "ky thuat" in p:
        return "tech"
    return "other"


def _short(owner: str, place: str, name: str) -> str:
    """Tên gọi ngắn: xã, phường trong tên chủ đầu tư, rồi tới địa điểm."""
    m = re.search(r"(?:xã|phường) ([^,\d]+)$", owner, re.I)
    if m and "hội xã" not in m[0].lower():
        return m[1].strip().title()
    if place.count(",") == 1:
        return re.sub(r"^(Xã|Phường) ", "", place.split(",")[0])
    return (owner.title() if owner.isupper() else owner)[:32].strip() or name[:32]


def extract(text: str, pages: list[int] | None = None, url: str = "") -> Tender:
    d = _Doc(text, pages)

    def field(label: str) -> str:
        m = d.find(rf"(?:^|\n){label}[ :]*\n?([^\n]+)")
        return m[1].strip() if m else ""

    code = d.find(r"IB\d{10}(?:-\d{2})?")
    price = d.find(rf"Giá gói thầu[ :]*\n?{NUM}")
    dur = d.find(r"Thời gian thực hiện (?:hợp đồng|gói thầu)[^\n]*?[:\n] *(\d+) *(ngày|tháng)")
    closing = d.find(r"Thời điểm đóng[^\n]*[:\n] *(\d{2})/(\d{2})/(\d{4})")
    area = plain(field("Lĩnh vực"))
    name = field("Tên gói thầu") or "Gói chưa có tên"
    place = field("Địa điểm thực hiện gói thầu")
    src = d.find(r"Nguồn: (\S+)")
    read_on = d.find(r"Ngày đọc: ([\d/]+)")
    t = Tender(
        code=code[0] if code else "",
        name=name,
        short=field("Tên gọi") or _short(field("Chủ đầu tư"), place, name),
        owner=field("Chủ đầu tư"),
        place=place,
        field="works" if "xay lap" in area else "goods" if "hang hoa" in area else "service" if "tu van" in area else "other",
        price=money(price[1]) if price else None,
        months=None if not dur else float(dur[1]) if dur[2].lower() == "tháng" else round(int(dur[1]) / 30, 4),
        closing="-".join((closing[3], closing[2], closing[1])) if closing else None,
        url=url or (src[1] if src else ""),
        read_on=read_on[1] if read_on else "",
    )

    out: list[Requirement] = []

    m = d.find(r"không có từ 0?(\d+) hợp đồng trở lên[^\n]*không hoàn thành[^\n]*")
    if m:
        out.append(Requirement(type="history", value=int(m[1]), source=d.source(m.start(), m.end())))
    m = d.find(r"Đã thực hiện nghĩa vụ kê khai thuế[^\n]*")
    if m:
        out.append(Requirement(type="tax", source=d.source(m.start(), m.end())))
    m = d.find(r"Giá trị tài sản ròng của nhà thầu[^\n]*phải dương")
    if m:
        out.append(Requirement(type="net_worth", value=0, source=d.source(m.start(), m.end())))

    m = d.find(rf"Doanh thu bình quân hằng năm[^\n]*? của (\d) ?(?:\(\d+\))? ?năm tài chính[^\n]*?tối thiểu là {NUM}[^\n]*")
    if m:
        out.append(Requirement(type="revenue", years=int(m[1]), value=money(m[2]), source=d.source(m.start(), m.end())))

    m = d.find(rf"Nhà thầu phải chứng minh[^\n]*?nguồn lực tài chính[^\n]*?với giá trị là {NUM}[^\n]*(?:\n[^\n]*(?:cam kết cung cấp tín dụng|Giá trị tối thiểu: \d)[^\n]*){{0,3}}")
    if m:
        c = re.search(rf"Giá trị tối thiểu: {NUM}", m[0])
        out.append(Requirement(type="finance", value=money(m[1]), credit_allowed="cam kết cung cấp tín dụng" in m[0],
                               credit_value=money(c[1]) if c else None, source=d.source(m.start(), m.end())))

    # Hợp đồng tương tự, xây lắp
    m = d.find(r"Từ ngày (\d+) tháng (\d+) năm (\d{4})[^\n]*?tối thiểu (\d+) công trình có: loại kết cấu ?: ?([^\n]*?)[, ]+cấp: ?([^\n]*?)\(12\)[^\n]*")
    if m:
        v = re.search(rf"\(V\):? ?{NUM}", m[0])
        x = re.search(rf"các công trình ?(?:>=|≥) ?{NUM}", m[0])
        g = re.search(r"\b(IV|III|II|I)\b", m[6])
        if v:
            out.append(Requirement(type="similar", value=money(v[1]), count=int(m[4]), total=money(x[1]) if x else None,
                                   kind=_kind(m[5]), grade=ROMAN[g[1]] if g else None,
                                   since=f"{m[3]}-{int(m[2]):02}-{int(m[1]):02}", source=d.source(m.start(), m.end())))
    else:  # hàng hoá, dịch vụ
        m = d.find(rf"tối thiểu (\d+) hợp đồng tương tự.*?từ ngày (\d+) tháng (\d+) năm (\d{{4}}).*?tính chất tương tự: ?(.*?)\(10\).*?quy mô \(giá trị\) tối thiểu: ?{NUM}[^\n]*")
        if m:
            out.append(Requirement(type="similar", value=money(m[6]), count=int(m[1]), kind=_kind(m[5]),
                                   since=f"{m[4]}-{int(m[3]):02}-{int(m[2]):02}", source=d.source(m.start(), m.end())))

    m = d.find(r"Nhà thầu phải chứng minh khả năng thực hiện nghĩa vụ bảo hành[^\n]*")
    if m:
        out.append(Requirement(type="warranty", source=d.source(m.start(), m.end())))

    # Nhân sự: từng khối "Vị trí công việc"
    blocks = [b.start() for b in re.finditer(r"Vị trí công việc", d.text)]
    if blocks:
        stop = d.find(r"\nYêu cầu về thiết bị", blocks[-1])
        ends = blocks[1:] + [stop.start() if stop else min(len(d.text), blocks[-1] + 4000)]
        pos = []
        for a, b in zip(blocks, ends):
            seg = d.text[a:b]
            title = seg.split("\n")[1].lstrip("- ").split("* Nhà thầu")[0].strip() if "\n" in seg else ""
            n = re.search(r"Số lượng[ :]*\n?(\d+)", seg)
            tail = seg[seg.rfind("Kinh nghiệm cv tương tự"):] if "Kinh nghiệm cv tương tự" in seg else ""
            y, k = re.search(r"(\d+) năm", tail), re.search(r"(\d+) hợp đồng", tail)
            pos.append(Position(title=title, role=_role(title), count=int(n[1]) if n else 1,
                                min_years=int(y[1]) if y else None, min_contracts=int(k[1]) if k else None,
                                source=d.source(a, b)))
        out.append(Requirement(type="staff", positions=pos, source=pos[0].source))

    eq = re.findall(r"Số lượng tối thiểu", d.text)
    if eq:
        t.manual.append(f"{len(eq)} loại thiết bị thi công")
    if blocks:
        t.manual.append("Bằng cấp và chứng chỉ từng nhân sự")
    t.manual.append("Đề xuất kỹ thuật và giá chào")
    t.requirements = out
    return verify(t, d.text)
