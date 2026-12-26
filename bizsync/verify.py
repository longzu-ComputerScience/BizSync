"""Kiểm chứng độc lập với bộ đọc: con số có trong câu trích không, có hợp lý so với biểu mẫu không.

Bước này không dùng LLM và không sửa số. Nó chỉ gắn cờ để người duyệt nhìn đúng chỗ.
"""
from __future__ import annotations

import re

from .models import Tender

VATS = (0, 0.05, 0.08, 0.10)
KEYWORD = {
    "revenue": "doanh thu bình quân",
    "finance": "nguồn lực tài chính",
    "similar": "tương tự",
    "history": "không hoàn thành",
}


def _numbers(s: str) -> set[int]:
    return {int(re.sub(r"\D", "", x)) for x in re.findall(r"\d{1,3}(?:[.,]\d{3})+|\d+", s)}


def _flat(s: str) -> str:
    return re.sub(r"\s+", " ", s)


def revenue_range(price: int, months: float) -> tuple[float, float]:
    """Khoảng ngưỡng doanh thu theo mẫu: (giá trừ VAT) x k, từ 12 tháng thì chia theo số năm."""
    if months < 12:
        return price / 1.10 * 1.5, price * 1.5
    y = months / 12
    return price / 1.10 / y * 1.5, price / y * 2


def finance_expected(price: int, months: float) -> float:
    return price * 0.30 if months < 12 else 3 * price / months


def verify(t: Tender, text: str) -> Tender:
    flat = _flat(text)
    for r in t.requirements:
        c: list[dict] = []
        add = lambda ok, msg: c.append({"ok": ok, "text": msg})
        if r.value and r.type != "history":
            same = r.value in _numbers(r.source.quote) and _flat(r.source.quote) in flat
            add(same, "Số có nguyên văn trong câu trích" if same else "Không thấy số này trong câu trích")
        if r.type in KEYWORD and r.type != "history" and KEYWORD[r.type] not in r.source.quote.lower():
            if not (r.type == "similar" and "loại kết cấu" in r.source.quote):
                add(False, "Câu trích không nói về tiêu chí này")
        if t.price and t.months and r.value:
            if r.type == "revenue":
                lo, hi = revenue_range(t.price, t.months)
                ok = lo * 0.98 <= r.value <= hi * 1.02
                add(ok, "Nằm trong khoảng công thức mẫu" if ok else f"Lệch công thức mẫu ({lo/1e9:.2f} đến {hi/1e9:.2f} tỷ)")
            if r.type == "finance":
                e = finance_expected(t.price, t.months)
                ok = abs(r.value - e) <= e * 0.05
                add(ok, "Khớp công thức mẫu" if ok else f"Lệch công thức mẫu (khoảng {e/1e9:.2f} tỷ)")
            if r.type == "similar":
                ok = 0.3 * t.price <= r.value <= t.price
                add(ok, f"Bằng {r.value / t.price:.0%} giá gói" + ("" if ok else ", ngoài khoảng thường gặp"))
        if r.type == "finance" and r.credit_value is not None and r.credit_value != r.value:
            add(False, "Giá trị cam kết tín dụng khác giá trị yêu cầu")
        if r.type == "similar":
            if r.count > 1 and (not r.total or abs(r.total - r.count * r.value) > 1e6):
                add(False, "Tổng giá trị không bằng số công trình nhân V")
            if r.kind in (None, "other"):
                add(False, "Chưa xếp được loại công trình, cần người chọn")
        if r.type == "staff":
            for p in r.positions:
                if not re.search(r"Số lượng[ :]*\d", _flat(p.source.quote)):
                    add(False, f"Chưa đọc được số lượng người, đang tạm tính {p.count}: {p.title[:60]}")
                if p.min_years is None and p.min_contracts is None:
                    add(False, f"Chưa đọc được kinh nghiệm tối thiểu: {p.title[:60]}")
                near = re.search(r"Kinh nghiệm trong các công việc tương tự \(Tối thiểu 0?(\d+) năm", p.source.quote)
                if near and p.min_years and int(near[1]) != p.min_years:
                    add(False, f"Bảng ghi {p.min_years} năm, ghi chú ghi {near[1]} năm: {p.title[:60]}")
        r.checks = c
    seen, low = {r.type for r in t.requirements}, flat.lower()
    hints = {"revenue": "doanh thu bình quân", "finance": "nguồn lực tài chính cho gói thầu", "similar": "hợp đồng xây lắp tương tự|hợp đồng tương tự", "staff": "nhân sự chủ chốt"}
    t.unread = [k for k, h in hints.items() if k not in seen and re.search(h, low)]
    return t
