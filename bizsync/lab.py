"""Phòng thử cho một gói: tác động của từng quyết định, thử sức chịu, và so các cách làm theo nhiều mục tiêu.

Mọi trạng thái đều do Engine tính. Phần này chỉ đổi đầu vào rồi hỏi lại Engine: bỏ một người, bỏ một hợp đồng,
giảm nguồn lực, nhận thêm một gói khác. Không có xác suất và không có số ngẫu nhiên.
"""
from __future__ import annotations

from itertools import combinations, product

from .engine import Engine
from .models import Scenario

ROLE = {"manager": "chỉ huy trưởng", "tech": "kỹ thuật thi công", "safety": "cán bộ an toàn"}
LIQUID, REVENUE = 0.85, 0.90  # mức giảm dùng khi thử sức chịu, ghi rõ trên giao diện


class Lab:
    def __init__(self, engine: Engine):
        self.e, self._var = engine, {}

    # ---------- quyết định nào liên quan tới gói này ----------
    def relevant(self, code: str) -> list[str]:
        """Danh sách quyết định có thể đổi được một tiêu chí nào đó của gói."""
        t, out = self.e.tenders[code], []
        sim, staff = t.req("similar"), t.req("staff")
        kinds = {k.id: k.kind for k in self.e.ws.company.contracts}
        roles = {p.role for p in staff.positions} if staff else set()
        for lv in self.e.levers.values():
            if lv.type == "partner" and t.field in lv.fields \
                    or lv.type == "document" and sim and kinds.get(lv.contract) == sim.kind \
                    or lv.type == "hire" and lv.person and lv.person.role in roles \
                    or lv.type in ("settle", "liquid") and t.req("finance"):
                out.append(lv.id)
        if t.req("finance") and t.req("finance").credit_allowed:
            out.append("credit:" + code)
        return out

    def cost(self, code: str, ids) -> tuple[int, int]:
        """Tổng chi phí ước tính và số việc chưa khai chi phí. Chi phí tháng nhân theo thời gian thực hiện gói."""
        t, total, blank = self.e.tenders[code], 0, 0
        for i in ids:
            if i.startswith("credit:"):
                r = self.e.tenders[i[7:]].req("finance")
                fee = self.e.ws.credit_fee
                if fee is None:
                    blank += 1
                else:
                    total += round(r.value * fee / 100)
                continue
            lv = self.e.levers[i]
            if lv.cost is None and lv.monthly is None:
                blank += 1
            total += (lv.cost or 0) + round((lv.monthly or 0) * (t.months or 1))
        return total, blank

    def days(self, i: str) -> int:
        return self.e.ws.credit_days if i.startswith("credit:") else self.e.levers[i].days

    @staticmethod
    def split(ids):
        return frozenset(i for i in ids if not i.startswith("credit:")), tuple(i[7:] for i in ids if i.startswith("credit:"))

    # ---------- thử sức chịu ----------
    def _variant(self, key) -> Engine:
        if key not in self._var:
            ws = self.e.ws.model_copy(deep=True)
            what, x = key
            for p in [ws.company, *ws.partners]:
                if what == "staff":
                    p.staff = [h for h in p.staff if h.id != x]
                elif what == "contract":
                    p.contracts = [k for k in p.contracts if k.id != x]
                elif what == "liquid" and p.liquid is not None:
                    p.liquid = round(p.liquid * x)
                elif what == "revenue":
                    p.revenue = {y: None if v is None else round(v * x) for y, v in p.revenue.items()}
            self._var[key] = Engine(ws)
        return self._var[key]

    def shocks(self, code: str, levers: frozenset, shares: dict, credits: tuple, detail=True) -> list[dict]:
        """Mỗi tình huống xấu lấy ca bất lợi nhất. Giữ nguyên các quyết định đang bật, xem gói còn đạt không."""
        e, t = self.e, self.e.tenders[code]
        now = e.tender(code, levers, shares, credits, ())
        team = [e.ws.company] + ([e.partners[now["partner"]]] if now["partner"] else [])
        out = []

        def add(id_, title, runs):
            """runs: danh sách (mô tả, kết quả). Giữ ca xấu nhất."""
            if not runs:
                return
            bad = next((r for r in runs if r[1]["status"] != "pass"), None)
            name, r = bad or runs[0]
            out.append(dict(id=id_, title=title, ok=bad is None, case=name if bad else "", tried=len(runs),
                            why=[k for k, c in r["cells"].items() if c["status"] != "pass"], cells=r["cells"] if detail else None))

        run = lambda key: self._variant(key).tender(code, levers, shares, credits, ())
        staff = t.req("staff")
        for role in ("manager", "tech", "safety"):
            if staff and any(p.role == role for p in staff.positions):
                rs = [(h.name, run(("staff", h.id))) for p in team for h in p.staff if h.role == role]
                rs += [(e.levers[l].person.name, e.tender(code, levers - {l}, shares, credits, ())) for l in levers
                       if e.levers[l].type == "hire" and e.levers[l].person.role == role]
                add("staff-" + role, f"Mất một {ROLE[role]}", rs)
        sim = t.req("similar")
        if sim:
            add("contract", "Một hợp đồng tương tự không được công nhận",
                [(k.name, run(("contract", k.id))) for p in team for k in p.contracts if k.kind == sim.kind])
        if t.req("finance"):
            add("liquid", f"Nguồn lực tài chính bị tính thấp hơn {round((1 - LIQUID) * 100)}%", [("", run(("liquid", LIQUID)))])
        if t.req("revenue"):
            add("revenue", f"Doanh thu bị điều chỉnh giảm {round((1 - REVENUE) * 100)}%", [("", run(("revenue", REVENUE)))])
        wins = []
        for w in e.tenders:
            if w != code:
                r = e.tender(w, levers, shares, credits, ())
                if r["status"] == "pass":
                    wins.append((e.tenders[w].short, e.tender(code, levers, shares, credits, ((w, r["partner"], r["share"]),))))
        add("win", "Trúng một gói khác trước gói này", wins)
        return out

    def depends(self, code, levers, shares, credits) -> list[str]:
        """Quyết định nào vắng mặt thì gói không còn đạt."""
        ids = [*levers, *("credit:" + c for c in credits if c == code)]
        out = []
        for i in ids:
            lv, cr = self.split([x for x in ids if x != i])
            if self.e.tender(code, lv, shares, cr, ())["status"] != "pass":
                out.append(i)
        return out

    # ---------- một màn thử ----------
    def view(self, code: str, sc: Scenario) -> dict:
        e = self.e
        levers = frozenset(x for x in sc.levers if x in e.levers)
        credits = tuple(c for c in sc.credits if c in e.tenders)
        shares = sc.shares
        now, base = e.tender(code, levers, shares, credits, ()), e.tender(code, frozenset(), {}, (), ())
        rel = self.relevant(code)
        on = [i for i in rel if i in levers or i[7:] in credits and i.startswith("credit:")]
        choices = []
        for i in rel:
            lv, cr = self.split(([*on, i] if i not in on else [x for x in on if x != i]))
            alt = e.tender(code, lv | (levers - set(rel)), shares, cr, ())
            a, b = (now, alt) if i in on else (alt, now)  # a: có quyết định, b: không có
            c, blank = self.cost(code, [i])
            choices.append(dict(id=i, on=i in on, days=self.days(i), cost=None if blank else c, then=alt["status"],
                                effect=[dict(crit=k, have=v["have"], was=b["cells"][k]["have"], unit=v["unit"], status=v["status"], was_status=b["cells"][k]["status"], credit=v.get("credit", False))
                                        for k, v in a["cells"].items() if v["status"] != b["cells"][k]["status"] or v["have"] != b["cells"][k]["have"]]))
        total, blank = self.cost(code, on)
        shocks = self.shocks(code, levers, shares, credits) if now["status"] == "pass" else []
        res = {c: (e.tender(c, frozenset(), {}, (), ())["status"], e.tender(c, levers, shares, credits, ())["status"]) for c in e.tenders}
        t = e.tenders[code]
        return dict(code=code, row=now, base=base, choices=choices, on=on, cost=total, unpriced=blank, days=max(map(self.days, on), default=0),
                    kept=round((t.price or 0) * now["share"] / 100) if t.price else None, shocks=shocks,
                    depends=self.depends(code, levers, shares, credits) if now["status"] == "pass" else [],
                    others=dict(up=[c for c, (a, b) in res.items() if c != code and a != "pass" and b == "pass"], down=[c for c, (a, b) in res.items() if c != code and a == "pass" and b != "pass"]))

    # ---------- so các cách làm ----------
    def paths(self, code: str, max_changes=3, min_share=50, max_days: int | None = None) -> dict:
        """Thử hết tổ hợp, giữ các cách không bị cách nào khác vượt trên cả bốn mặt:
        chi phí, thời gian, phần việc giữ lại, số tình huống xấu chịu được."""
        e, t = self.e, self.e.tenders[code]
        rel = [i for i in self.relevant(code) if max_days is None or self.days(i) <= max_days]
        found, tried, solved = {}, 0, set()
        for k in range(0, max_changes + 1):
            for combo in combinations(rel, k):
                lv, cr = self.split(combo)
                partners = [i for i in combo if i in e.levers and e.levers[i].type == "partner"]
                if len(partners) > 1:
                    continue  # mẫu của Bộ Tài chính cho phép nhiều thành viên, bản này tính liên danh hai bên
                for s in (range(min_share, 81, 5) if partners else (100,)):
                    tried += 1
                    sh = {partners[0]: s} if partners else {}
                    r = e.tender(code, lv, sh, cr, ())
                    solved |= {c for c, v in r["cells"].items() if v["status"] == "pass"}
                    if r["status"] == "pass" and (not partners or r["partner"]):
                        found[(combo, s)] = dict(ids=list(combo), shares=sh, share=r["share"], partner=r["partner"])
        out = []
        for p in found.values():
            lv, cr = self.split(p["ids"])
            sh = self.shocks(code, lv, p["shares"], cr, detail=False)
            cost, blank = self.cost(code, p["ids"])
            out.append(p | dict(cost=cost, unpriced=blank, days=max(map(self.days, p["ids"]), default=0), kept=round((t.price or 0) * p["share"] / 100),
                                held=sum(x["ok"] for x in sh), of=len(sh), shocks=[dict(id=x["id"], title=x["title"], ok=x["ok"]) for x in sh]))
        key = lambda p: (p["cost"], p["days"], -p["kept"], -p["held"])
        out.sort(key=lambda p: (len(p["ids"]), key(p)))
        best, seen = [], set()
        for p in out:
            if key(p) in seen:
                continue  # hiệu quả như nhau thì giữ cách ít việc hơn
            seen.add(key(p))
            if not any(all(a <= b for a, b in zip(key(q), key(p))) and key(q) != key(p) for q in out):
                best.append(p)
        picks = {}
        if best:
            picks = dict(cheap=min(best, key=lambda p: (p["cost"], -p["held"], -p["kept"], p["days"])), fast=min(best, key=lambda p: (p["days"], p["cost"], -p["kept"], -p["held"])),
                         work=min(best, key=lambda p: (-p["kept"], p["cost"], -p["held"], p["days"])), firm=min(best, key=lambda p: (-p["held"], p["cost"], -p["kept"], p["days"])))
        for i, p in enumerate(best):
            p["best"] = [k for k, v in picks.items() if v is p]
        blocked = [c for c in e.tender(code, frozenset(), {}, (), ())["cells"] if c not in solved]
        return dict(code=code, tried=tried, passing=len(found), options=sorted(best, key=lambda p: (p["cost"], -p["kept"])), blocked=blocked)

    def fallback(self, code: str, sc: Scenario) -> list[dict]:
        """Với mỗi tình huống xấu làm hỏng phương án: thêm đúng một quyết định nào thì chịu được."""
        e = self.e
        levers, credits = frozenset(x for x in sc.levers if x in e.levers), tuple(sc.credits)
        out = []
        for s in self.shocks(code, levers, sc.shares, credits, detail=False):
            if s["ok"]:
                continue
            fix = []
            for i in self.relevant(code):
                if i in levers or i[7:] in credits or i in e.levers and e.levers[i].type == "partner" and any(e.levers[l].type == "partner" for l in levers):
                    continue
                lv, cr = self.split([i])
                again = {x["id"]: x["ok"] for x in self.shocks(code, levers | lv, sc.shares, credits + cr, detail=False)}
                if again.get(s["id"]):
                    fix.append(i)
            out.append(dict(id=s["id"], title=s["title"], case=s["case"], why=s["why"], fix=fix))
        return out
