"""Đổi câu "nếu... thì sao" thành lệnh cho engine, rồi trả lời bằng kết quả engine."""
from __future__ import annotations

import re
import unicodedata

from . import llm
from .engine import Engine, ty
from .extract import plain
from .models import Scenario

OFF = r"\b(bỏ|không|hủy|huỷ|tắt|thôi)\b"
OFF_PLAIN = r"^\s*(bo(?! sung)|khong|huy|tat(?! toan))\b"  # khi gõ không dấu
NAMES = {"revenue": "doanh thu", "finance": "nguồn lực tài chính", "similar": "hợp đồng tương tự", "staff": "nhân sự", "legal": "tư cách"}


def _codes(e: Engine, p: str) -> list[str]:
    hits = [(p.find(plain(t.short)), c) for c, t in e.tenders.items() if re.search(rf"\b{re.escape(plain(t.short))}\b", p)]
    hits += [(p.find(c.lower()), c) for c in e.tenders if c.lower()[:12] in p]
    return [c for _, c in sorted(set(hits))]


def by_rules(e: Engine, text: str) -> list[dict]:
    out = []
    text = unicodedata.normalize("NFC", text.lower())
    flat = plain(text)  # cùng độ dài với text, nên cắt theo cùng vị trí
    cuts = [0] + [x for m in re.finditer(r"[,;.?]| va | roi | dong thoi ", flat) for x in m.span()] + [len(flat)]
    for a, b in zip(cuts[::2], cuts[1::2]):
        part, said = flat[a:b], text[a:b]
        codes = _codes(e, part)
        for c in codes:  # tên gói có thể trùng từ khoá, ví dụ Yên Trung
            part = part.replace(plain(e.tenders[c].short), " ")
        on = not re.search(OFF, said) and not (flat == text and re.search(OFF_PLAIN, part))
        if re.search(r"dat lai|lam lai|ve ban dau|xoa het", part):
            out.append(dict(do="reset"))
        elif re.search(r"\btrung\b", part) and codes:
            out += [dict(do="win", id=c, on=on) for c in codes]
        elif re.search(r"tin dung|bao lanh ngan hang", part) and codes:
            out += [dict(do="credit", id=c, on=on) for c in codes]
        elif re.search(r"vi sao|tai sao|can gi|thieu gi|lam sao", part) and codes:
            out += [dict(do="explain", id=c) for c in codes]
        elif re.search(r"nhieu goi nhat|tim phuong an|phuong an nao|it thay doi", part):
            out.append(dict(do="search"))
        else:
            for lv in e.levers.values():
                hit = (lv.type == "partner" and re.search(rf"lien danh.*\b{lv.partner.lower()}\b", part)
                       or lv.type == "document" and (re.search(rf"\b{lv.contract.lower()}\b", part) or re.search(r"nghiem thu|chung tu", part))
                       or lv.type == "hire" and re.search(r"thue|tuyen", part) and ("an toan" if lv.person.role == "safety" else "chi huy") in part
                       or lv.type == "settle" and re.search(r"quyet toan|tat toan", part))
                if hit:
                    out.append(dict(do="lever", id=lv.id, on=on))
                    n = re.search(r"(\d{2}) ?(?:%|phan tram)", part)
                    if n and lv.type == "partner":
                        out.append(dict(do="share", id=lv.id, value=int(n[1])))
    return out


def _toggle(xs: list[str], x: str, on: bool) -> list[str]:
    return [y for y in xs if y != x] + ([x] if on else [])


def ask(e: Engine, text: str, sc: Scenario) -> dict:
    source, acts = "rules", None
    if llm.configured():
        try:
            acts = llm.actions(text, dict(goi={c: t.short for c, t in e.tenders.items()}, thay_doi={i: l.title for i, l in e.levers.items()}))
            source = "llm"
        except Exception:  # dịch vụ ngoài lỗi thì quay về mẫu câu, giao diện vẫn báo nguồn
            acts = None
    if acts is None:
        acts = by_rules(e, text)

    new, said, search = sc.model_copy(deep=True), [], False
    before = e.board(sc)
    for a in acts:
        do, i, on = a.get("do"), a.get("id"), a.get("on", True)
        if do == "reset":
            new = Scenario()
        elif do == "lever" and i in e.levers:
            new.levers = _toggle(new.levers, i, on)
        elif do == "share" and i in e.levers and isinstance(a.get("value"), int):
            new.shares[i] = max(20, min(80, a["value"]))
        elif do == "credit" and i in e.tenders:
            new.credits = _toggle(new.credits, i, on)
        elif do == "win" and i in e.tenders:
            new.wins = _toggle(new.wins, i, on)
        elif do == "search":
            search = True
        elif do == "explain" and i in e.tenders:
            said.append(explain(e, new, i))
        else:
            continue
    if not acts:
        return dict(understood=False, scenario=sc, search=False, source=source,
                    reply="Chưa hiểu câu này. Thử: \"nếu trúng Ba Tri thì sao\" hoặc \"liên danh X 55%\".")
    after = e.board(new)
    if new != sc:
        was = {r["code"]: r["status"] for r in before["rows"]}
        up = [e.tenders[r["code"]].short for r in after["rows"] if r["status"] == "pass" and was[r["code"]] != "pass"]
        down = [e.tenders[r["code"]].short for r in after["rows"] if r["status"] != "pass" and was[r["code"]] == "pass"]
        s = f"{before['open']} gói thành {after['open']} gói đủ điều kiện."
        if up:
            s += " Mở thêm: " + ", ".join(up) + "."
        if down:
            s += " Mất: " + ", ".join(down) + "."
        if not up and not down:
            s = f"Không gói nào đổi trạng thái, vẫn {after['open']} gói đủ điều kiện."
        if after["refused"]:
            s += " Không thể nhận " + ", ".join(e.tenders[c].short for c in after["refused"]) + " vì gói này không đủ điều kiện trong kịch bản."
        said.insert(0, s)
    elif not said and not search:
        said.append("Kịch bản đã như vậy, không có gì đổi.")
    if search:
        said.append("Đã mở phần tìm phương án.")
    return dict(understood=True, scenario=new, search=search, source=source, reply=" ".join(said))


def _low(s: str) -> str:
    return s[0].lower() + s[1:]


def explain(e: Engine, sc: Scenario, code: str) -> str:
    row = next(r for r in e.board(sc)["rows"] if r["code"] == code)
    name = e.tenders[code].short
    bad = [(k, v) for k, v in row["cells"].items() if v["status"] != "pass"]
    if not bad:
        return f"{name} đang đủ điều kiện ở mọi tiêu chí được tính."
    out = []
    for k, v in bad:
        if v["status"] == "unknown":
            out.append(f"{NAMES[k]} chưa rõ")
        elif v["unit"] == "vnd" and k == "similar" and not v["have"]:
            out.append(f"chưa có hợp đồng tương tự hợp lệ, cần {ty(v['need'])}")
        elif v["unit"] == "vnd":
            out.append(f"{NAMES[k]} có {ty(v['have'])}, cần {ty(v['need'])}")
        else:
            out.append(f"{NAMES[k]} chưa đủ")
    un = e.unlocks(code)
    names = lambda f: " và ".join("cam kết tín dụng cho gói" if s.startswith("credit:") else _low(e.levers[s].title) for s in f["set"])
    tail = " Cách mở gọn nhất: " + "; hoặc ".join(names(f) for f in un[:2]) + "." if un and un[0]["set"] else " Danh sách thay đổi hiện có không mở được gói này." if not un else ""
    return f"{name}: " + "; ".join(out) + "." + tail
