"""Kế hoạch dự thầu: gói mục tiêu trước, danh mục sau. Xuất ra Word từ kết quả engine."""
from __future__ import annotations

import io

from docx import Document
from docx.shared import Pt, RGBColor

from .engine import Engine, ty
from .lab import Lab
from .models import Scenario

CELL = {"revenue": "Doanh thu", "finance": "Nguồn lực tài chính", "similar": "Hợp đồng tương tự", "staff": "Nhân sự", "legal": "Tư cách"}
PROOF = {
    "revenue": "Báo cáo tài chính các năm được yêu cầu, kèm xác nhận nộp hồ sơ thuế",
    "finance": "Bảng kê nguồn lực tài chính và các hợp đồng đang thực hiện",
    "similar": "Hợp đồng, phụ lục, biên bản nghiệm thu hoặc xác nhận hoàn thành của công trình tương tự",
    "staff": "Hợp đồng lao động, bằng cấp, chứng chỉ và bản khai kinh nghiệm của từng người",
    "legal": "Xác nhận nghĩa vụ thuế và bản kê khai lịch sử hợp đồng",
}


def _name(e: Engine, i: str) -> str:
    return f"Xin cam kết tín dụng cho gói {e.tenders[i[7:]].short}" if i.startswith("credit:") else e.levers[i].title


def focus(e: Engine, lab: Lab, sc: Scenario, code: str, left: int | None) -> dict:
    """Phần dành cho gói mục tiêu: việc, hồ sơ chứng minh, tình huống xấu và cách dự phòng."""
    v, t = lab.view(code, sc), e.tenders[code]
    todo = []
    for i in v["on"]:
        cost, blank = lab.cost(code, [i])
        d = lab.days(i)
        detail = f"Tối thiểu {ty(t.req('finance').value)}, ghi đúng tên gói và thời hạn trong hồ sơ" if i.startswith("credit:") else e.levers[i].detail
        if i in e.levers and e.levers[i].type == "partner":
            detail = f"Công ty nhận {sc.shares.get(i, e.levers[i].share)}% phần việc. " + detail
        todo.append(dict(id=i, title=_name(e, i), detail=detail, days=d, cost=None if blank else cost, must=i in v["depends"], late=left is not None and d > left))
    r = v["row"]
    proof = [dict(what=CELL[k], need=PROOF[k], ok=c["status"] == "pass", parts=c["parts"]) for k, c in r["cells"].items()]
    risks = [x | dict(fix=[_name(e, i) for i in x["fix"]], why=[CELL[k].lower() for k in x["why"]]) for x in lab.fallback(code, sc)] if r["status"] == "pass" else []
    return dict(code=code, short=t.short, name=t.name, price=t.price, url=t.url, closing=t.closing, status=r["status"], partner=e.partners[r["partner"]].name if r["partner"] else None, share=r["share"],
                kept=v["kept"], cost=v["cost"], unpriced=v["unpriced"], days=v["days"], left=left, todo=sorted(todo, key=lambda x: (not x["must"], x["days"])), proof=proof,
                held=sum(s["ok"] for s in v["shocks"]), of=len(v["shocks"]), risks=risks, manual=t.manual,
                gaps=[dict(what=CELL[k], status=c["status"], have=c["have"], need=c["need"], unit=c["unit"]) for k, c in r["cells"].items() if c["status"] != "pass"])


def plan(e: Engine, sc: Scenario, lab: Lab | None = None, code: str | None = None, left: int | None = None) -> dict:
    """Kế hoạch trước khi dự thầu, nên bỏ các giả định trúng. Hệ quả khi trúng nằm ở phần rủi ro."""
    sc = sc.model_copy(update={"wins": []})
    b = e.board(sc)
    go, wait = [], []
    for r in b["rows"]:
        t = e.tenders[r["code"]]
        item = dict(code=t.code, short=t.short, name=t.name, closing=t.closing, url=t.url, price=t.price, partner=r["partner"], share=r["share"],
                    because=r["because"], planned=r["planned"], manual=t.manual,
                    gaps=[dict(what=CELL[k], status=v["status"], have=v["have"], need=v["need"], unit=v["unit"], parts=v["parts"]) for k, v in r["cells"].items() if v["status"] != "pass"])
        (go if r["status"] == "pass" else wait).append(item)
    todo = [dict(title=e.levers[l].title, detail=e.levers[l].detail, days=e.levers[l].days, serves=[g["short"] for g in go if l in g["because"]]) for l in sc.levers if l in e.levers]
    todo += [dict(title=f"Xin cam kết tín dụng cho gói {e.tenders[c].short}", detail=f"Tối thiểu {ty(e.tenders[c].req('finance').value)}, ghi đúng tên gói và thời hạn trong hồ sơ",
                  days=e.ws.credit_days, serves=[e.tenders[c].short]) for c in sc.credits if c in e.tenders and e.tenders[c].req("finance")]
    x = e.cross(sc)
    risks = [dict(win=e.tenders[w].short, lose=[e.tenders[c].short for c, v in row.items() if v["status"] != "pass"]) for w, row in x["grid"].items()]
    return dict(open=b["open"], base=b["base_open"], total=b["total"], go=go, wait=wait, todo=sorted(todo, key=lambda t: t["days"]), risks=[r for r in risks if r["lose"]],
                focus=focus(e, lab, sc, code, left) if lab and code else None)


def docx(e: Engine, sc: Scenario, lab: Lab | None = None, code: str | None = None, left: int | None = None) -> bytes:
    p, d = plan(e, sc, lab, code, left), Document()
    d.styles["Normal"].font.name, d.styles["Normal"].font.size = "Segoe UI", Pt(10.5)
    for n in (1, 2):
        d.styles[f"Heading {n}"].font.name = "Segoe UI"
        d.styles[f"Heading {n}"].font.color.rgb = RGBColor(0x1B, 0x1D, 0x3A)

    def table(head, rows):
        t = d.add_table(1, len(head), style="Light Grid Accent 1")
        for c, h in zip(t.rows[0].cells, head):
            c.text = h
        for r in rows:
            for c, v in zip(t.add_row().cells, r):
                c.text = str(v)

    who = f"{e.ws.company.name}{' (công ty giả lập)' if e.ws.company.synthetic else ''}"
    money = lambda x: "chưa khai" if x is None else f"{x / 1e6:,.0f} triệu".replace(",", ".")
    f = p["focus"]
    if f:
        d.add_heading(f"Kế hoạch dự thầu gói {f['short']}", 1)
        d.add_paragraph(f"{who}. {f['name']}. Giá gói {ty(f['price']) if f['price'] else 'chưa rõ'}.")
        state = "đủ các điều kiện năng lực đã đọc" if f["status"] == "pass" else "chưa đủ điều kiện năng lực"
        way = f"liên danh với {f['partner']}, công ty nhận {f['share']}% phần việc" if f["partner"] else "dự thầu độc lập"
        d.add_paragraph(f"Khi làm xong các việc dưới đây, công ty {state}, theo cách {way}. Chi phí chuẩn bị ước tính {money(f['cost'])}"
                        + (f", còn {f['unpriced']} việc chưa khai chi phí" if f["unpriced"] else "") + f". Việc lâu nhất mất {f['days']} ngày"
                        + (f", còn {left} ngày tới hạn đóng thầu" if left is not None else "") + ".")
        d.add_heading("Việc phải làm", 2)
        if f["todo"]:
            table(["Việc", "Số ngày", "Chi phí ước tính", "Vai trò"], [[t["title"] + ". " + t["detail"], f"{t['days']}" + (" (trễ hạn)" if t["late"] else ""), money(t["cost"]),
                  "Bắt buộc, thiếu là không đạt" if t["must"] else "Tăng sức chịu"] for t in f["todo"]])
        else:
            d.add_paragraph("Chưa chọn quyết định nào.")
        if f["gaps"]:
            d.add_heading("Còn thiếu", 2)
            for x in f["gaps"]:
                d.add_paragraph(f"{x['what']}: " + ("chưa rõ" if x["status"] == "unknown" else f"có {ty(x['have'])}, cần {ty(x['need'])}" if x["unit"] == "vnd" else f"{x['have']} trên {x['need']}"), style="List Bullet")
        d.add_heading("Hồ sơ chứng minh cần chuẩn bị", 2)
        table(["Điều kiện", "Tài liệu", "Căn cứ đang dùng"], [[x["what"], x["need"], "; ".join(x["parts"][:4])] for x in f["proof"]])
        if f["status"] == "pass":
            d.add_heading("Tình huống xấu và cách dự phòng", 2)
            d.add_paragraph(f"Phương án chịu được {f['held']} trong {f['of']} tình huống đã thử.")
            if f["risks"]:
                table(["Tình huống", "Hỏng ở", "Dự phòng"], [[x["title"] + (f" ({x['case']})" if x["case"] else ""), ", ".join(x["why"]), " hoặc ".join(x["fix"]) or "Không quyết định đơn lẻ nào bù được, cần tránh trước"] for x in f["risks"]])
        d.add_heading("Ảnh hưởng tới các gói khác", 2)
    else:
        d.add_heading("Kế hoạch dự thầu", 1)
    d.add_paragraph(f"{'' if f else who + '. '}Đủ điều kiện {p['base']} trong {p['total']} gói ở hiện tại, {p['open']} gói khi hoàn thành các việc đã chọn.")
    if not f:
        d.add_heading("Việc phải làm", 2)
        if p["todo"]:
            table(["Việc", "Số ngày dự kiến", "Cần cho gói"], [[t["title"] + ". " + t["detail"], t["days"], ", ".join(t["serves"]) or "Bỏ riêng việc này thì chưa mất gói nào"] for t in p["todo"]])
        else:
            d.add_paragraph("Chưa chọn thay đổi nào.")
        d.add_heading("Gói nên theo", 2)
    if p["go"]:
        table(["Gói", "Đóng thầu", "Cách dự", "Phụ thuộc vào"], [[f"{g['short']}, {g['code']}", g["closing"] or "chưa rõ", f"Liên danh với {e.partners[g['partner']].name}, công ty nhận {g['share']}%" if g["partner"] else "Độc lập",
              ", ".join("cam kết tín dụng" if b.startswith("credit:") else e.levers[b].title for b in g["because"]) or ("Một trong các việc ở trên" if g["planned"] else "Không")] for g in p["go"]])
    for r in p["risks"]:
        d.add_paragraph(f"Nếu trúng {r['win']}: không còn đủ điều kiện ở {', '.join(r['lose'])}.", style="List Bullet")
    if not f:
        d.add_heading("Chưa đủ điều kiện", 2)
        for g in p["wait"]:
            d.add_paragraph(f"{g['short']}: " + "; ".join(f"{x['what'].lower()} " + ("chưa rõ" if x["status"] == "unknown" else f"có {ty(x['have'])}, cần {ty(x['need'])}" if x["unit"] == "vnd" else "chưa đủ") for x in g["gaps"]) + ".", style="List Bullet")
    d.add_heading("Phần phải có người xét", 2)
    manual = f["manual"] if f else {m if "loại thiết bị" not in m else "Thiết bị thi công của từng gói" for g in p["go"] for m in g["manual"]}
    for m in sorted(manual):
        d.add_paragraph(m, style="List Bullet")
    d.add_paragraph("Quyết định trong kế hoạch là dự kiến, chưa phải năng lực đã xác minh. Chi phí và số ngày do người dùng ước tính. Kết quả là phép tính theo điều kiện đã đọc, không phải kết luận pháp lý và không dự đoán khả năng thắng thầu.")
    d.add_heading("Nguồn", 2)
    for g in [f] if f else p["go"] + p["wait"]:
        d.add_paragraph(f"{g['code']}: {g['url']}")
    buf = io.BytesIO()
    d.save(buf)
    return buf.getvalue()
