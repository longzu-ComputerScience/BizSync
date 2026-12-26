"""Engine tính trạng thái đủ điều kiện. Không có LLM, không có số ngẫu nhiên.

Ba trạng thái: pass, fail, unknown. Thiếu dữ liệu thì ra unknown, không tự chuyển thành pass.
Quy tắc theo Mẫu 3A và biểu 08B, 08C, 08D của Bộ Tài chính, ghi rõ trong docs/kien-truc.md.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from .models import Party, Requirement, Scenario, Tender, Workspace

RANK = {"pass": 0, "unknown": 1, "fail": 2}
WORST = lambda xs: max(xs, key=RANK.get, default="unknown")
CORE = {"works": ("revenue", "finance", "similar", "staff"), "goods": ("revenue", "similar"), "service": ("revenue", "similar")}
LEGAL = ("history", "tax", "net_worth", "warranty")


def ty(x: float) -> str:
    return f"{x / 1e9:,.2f}".replace(",", " ").replace(".", ",") + " tỷ"


def monthly(party: Party) -> float:
    """ĐTH: tổng giá trị chưa thanh toán chia số tháng còn lại."""
    return sum(o.unpaid / o.months_left for o in party.ongoing if o.months_left > 0)


class Engine:
    def __init__(self, ws: Workspace):
        self.ws = ws
        self.tenders = {t.code: t for t in ws.tenders if t.approved}
        self.levers = {lv.id: lv for lv in ws.levers}
        self.partners = {p.id: p for p in ws.partners}
        self._cell = lru_cache(maxsize=200_000)(self._evaluate_config)
        self._party = lru_cache(maxsize=4_000)(self._apply)

    # ---------- trạng thái công ty sau khi áp các thay đổi ----------
    def _apply(self, levers: frozenset) -> Party:
        c = self.ws.company.model_copy(deep=True)
        for lid in levers:
            lv = self.levers[lid]
            if lv.type == "document":
                for k in c.contracts:
                    if k.id == lv.contract:
                        k.missing = []
            elif lv.type == "hire" and lv.person:
                c.staff.append(lv.person)
            elif lv.type == "settle":
                c.ongoing = [o for o in c.ongoing if o.id != lv.ongoing]
            elif lv.type == "liquid" and c.liquid is not None:
                c.liquid += lv.amount or 0
        return c

    def configs(self, t: Tender, levers, shares) -> list[tuple]:
        """Các cách dự thầu: độc lập, hoặc liên danh với từng đối tác đang bật."""
        out = [(None, 100)]
        for lid in sorted(levers):
            lv = self.levers[lid]
            if lv.type == "partner" and t.field in lv.fields:
                out.append((lv.partner, shares.get(lid, lv.share)))
        return out

    # ---------- từng tiêu chí ----------
    def _revenue(self, r: Requirement, team, cfg):
        vals, miss = [], []
        for p, _ in team:
            ys = sorted(p.revenue, reverse=True)[: r.years or 3]
            got = [p.revenue[y] for y in ys]
            if len(got) < (r.years or 3) or any(v is None for v in got):
                miss.append(p.name)
            else:
                vals.append((p.name, sum(got) / len(got)))
        have = sum(v for _, v in vals)
        if have >= r.value:
            st = "pass"
        else:
            st = "unknown" if miss else "fail"
        parts = [f"{n}: {ty(v)}" for n, v in vals] + [f"{n}: thiếu số liệu" for n in miss]
        return dict(status=st, have=have, need=r.value, unit="vnd", parts=parts,
                    rule="Bình quân doanh thu của các thành viên cộng lại")

    def _load(self, won) -> Counter:
        """Yêu cầu hàng tháng mà các gói giả định trúng đặt lên từng bên."""
        extra, me = Counter(), self.ws.company.id
        for w, partner, share in won:
            t = self.tenders[w]
            if t.price and t.months:
                extra[me] += t.price * share / 100 / t.months
                if partner:
                    extra[partner] += t.price * (100 - share) / 100 / t.months
        return extra

    def _finance(self, r: Requirement, team, cfg, credit, won):
        extra = self._load(won)
        have, miss, parts = 0.0, False, []
        for p, _ in team:
            if p.liquid is None:
                miss = True
                parts.append(f"{p.name}: chưa có TNL")
                continue
            d, e = monthly(p), extra[p.id]
            have += p.liquid - d - e
            parts.append(f"{p.name}: TNL {ty(p.liquid)} trừ {ty(d)} mỗi tháng cho hợp đồng đang làm"
                         + (f", trừ {ty(e)} mỗi tháng cho gói giả định trúng" if e else ""))
        st = "pass" if have >= r.value and not miss else "unknown" if miss else "fail"
        if credit and r.credit_allowed:
            st = "pass"
            parts.append(f"Cam kết tín dụng cho đúng gói này: {ty(r.value)}")
        return dict(status=st, have=have, need=r.value, unit="vnd", parts=parts, credit=bool(credit and r.credit_allowed),
                    rule="NLTC = TNL trừ yêu cầu hàng tháng của các hợp đồng đang và sẽ làm")

    @staticmethod
    def _similar_one(r: Requirement, p: Party, share: int):
        v, x = r.value * share / 100, (r.total or r.value) * share / 100
        parts, good, maybe = [], [], []
        for k in p.contracts:
            why = None
            if k.kind != r.kind:
                continue
            if r.grade and k.grade is None:
                maybe.append(k.value); why = "chưa rõ cấp công trình"
            elif r.grade and k.grade > r.grade:
                why = "thấp hơn cấp yêu cầu"
            elif k.completed is None:
                maybe.append(k.value); why = "chưa rõ ngày hoàn thành"
            elif r.since and k.completed < r.since:
                why = f"hoàn thành {k.completed[:7]}, trước mốc {r.since[:4]}"
            elif k.missing:
                maybe.append(k.value); why = "thiếu " + ", ".join(k.missing)
            else:
                good.append(k.value)
            parts.append(f"{p.name}: {k.name}, {ty(k.value)}" + (f" ({why})" if why else ""))

        def enough(vals):
            if not vals:
                return False
            if max(vals) >= x:
                return True
            return r.count > 1 and len(vals) >= r.count and max(vals) >= v and sum(vals) >= x

        st = "pass" if enough(good) else "unknown" if enough(good + maybe) or r.kind in (None, "other") else "fail"
        if not parts:
            parts = [f"{p.name}: không có hợp đồng cùng loại"]
        have = sum(good) if r.count > 1 else max(good, default=0)
        return dict(status=st, have=have, need=x, parts=parts)

    def _similar(self, r: Requirement, team, cfg):
        rs = [self._similar_one(r, p, s) for p, s in team]
        tight = max(rs, key=lambda q: (RANK[q["status"]], q["need"] - q["have"]))
        rule = "Hợp đồng cùng loại, đủ cấp, trong mốc thời gian, đủ chứng từ"
        if len(team) > 1:
            rule += ". Mỗi thành viên phải đáp ứng phần việc mình nhận"
        return dict(status=tight["status"], have=tight["have"], need=tight["need"], unit="vnd",
                    parts=[x for q in rs for x in q["parts"]], rule=rule)

    def _staff(self, t: Tender, r: Requirement, team, won):
        """Xếp người cho các gói đã trúng cộng gói đang xét, mỗi người một gói."""
        def slots(tt: Tender, partner, tag):
            rr, out = tt.req("staff"), []
            kind = tt.req("similar").kind if tt.req("similar") else None
            allowed = {self.ws.company.id} | ({partner} if partner else set())
            for p in rr.positions if rr else []:
                if p.role != "other":
                    out += [(tag, p, kind, allowed)] * p.count
            return out

        people = [(self.ws.company.id, h) for h in team[0][0].staff]
        ids = {p.id for p, _ in team[1:]} | {w[1] for w in won if w[1]}
        for pid in ids:
            people += [(pid, h) for h in self.partners[pid].staff]
        own = slots(t, team[1][0].id if len(team) > 1 else None, t.code)
        need = [s for w, partner, _ in won for s in slots(self.tenders[w], partner, w)] + own

        def fits(h, slot):
            owner, person = h
            _, p, kind, allowed = slot
            if owner not in allowed or person.role != p.role:
                return False
            if p.role != "safety" and kind and kind not in person.kinds:
                return False
            if p.min_years is None and p.min_contracts is None:
                return False
            return (p.min_years is not None and person.years >= p.min_years) or \
                   (p.min_contracts is not None and person.contracts >= p.min_contracts)

        taken: dict[int, int] = {}

        def place(i, seen):
            for j, h in enumerate(people):
                if j not in seen and fits(h, need[i]):
                    seen.add(j)
                    if j not in taken or place(taken[j], seen):
                        taken[j] = i
                        return True
            return False

        missing = [need[i] for i in range(len(need)) if not place(i, set())]
        unread = [p for p in r.positions if p.role != "other" and p.min_years is None and p.min_contracts is None]
        short = [m for m in missing if m[0] == t.code]
        st = "unknown" if unread else "fail" if missing else "pass"
        by = {i: people[j][1].name for j, i in taken.items()}
        parts = []
        for i, s in enumerate(need):
            if s[0] == t.code:
                parts.append(f"{s[1].title[:60]}: {by.get(i, 'chưa có người phù hợp')}")
        busy = [f"{by[i]} ở gói {self.tenders[s[0]].short}" for i, s in enumerate(need) if s[0] != t.code and i in by]
        if busy:
            parts.append("Đã giữ chỗ: " + ", ".join(busy))
        other = sum(p.role == "other" for p in r.positions)
        if other:
            parts.append(f"{other} vị trí khác cần người xét")
        n = len(own)
        return dict(status=st, have=n - max(len(short), 1 if missing else 0), need=n, unit="person", parts=parts,
                    rule="Mỗi người chỉ nhận một gói trong cùng thời gian")

    def _legal(self, t: Tender, team):
        items, sts = [], []
        for typ in LEGAL:
            r = t.req(typ)
            if not r:
                continue
            for p, _ in team:
                if typ == "history":
                    ok = None if p.defaults is None else p.defaults < r.value
                    txt = f"{p.name}: {'chưa khai' if ok is None else p.defaults} hợp đồng không hoàn thành"
                elif typ == "tax":
                    ok, txt = p.tax_done, f"{p.name}: nghĩa vụ thuế {'đã xong' if p.tax_done else 'chưa rõ' if p.tax_done is None else 'chưa xong'}"
                elif typ == "net_worth":
                    ok = None if p.net_worth is None else p.net_worth > 0
                    txt = f"{p.name}: tài sản ròng {'chưa khai' if ok is None else ty(p.net_worth)}"
                else:
                    ok, txt = p.warranty, f"{p.name}: cam kết bảo hành {'có' if p.warranty else 'chưa rõ' if p.warranty is None else 'không'}"
                    if p.id != self.ws.company.id:
                        continue
                sts.append("unknown" if ok is None else "pass" if ok else "fail")
                items.append(txt)
        if not sts:
            return None
        return dict(status=WORST(sts), have=sum(s == "pass" for s in sts), need=len(sts), unit="item", parts=items,
                    rule="Lịch sử hợp đồng, thuế, tài sản ròng, bảo hành")

    def _evaluate_config(self, code, levers: frozenset, cfg, credit: bool, won: tuple):
        t, me = self.tenders[code], self._party(levers)
        team = [(me, cfg[1])] + ([(self.partners[cfg[0]], 100 - cfg[1])] if cfg[0] else [])
        cells = {}
        for typ in CORE.get(t.field, CORE["goods"]):
            r = t.req(typ)
            if r is None or (typ != "staff" and r.value is None):
                cells[typ] = dict(status="unknown", have=None, need=None, unit="", parts=["Văn bản đã đọc không có tiêu chí này"], rule="")
            elif typ == "revenue":
                cells[typ] = self._revenue(r, team, cfg)
            elif typ == "finance":
                cells[typ] = self._finance(r, team, cfg, credit, won)
            elif typ == "similar":
                cells[typ] = self._similar(r, team, cfg)
            else:
                cells[typ] = self._staff(t, r, team, won)
        legal = self._legal(t, team)
        cells["legal"] = legal or dict(status="unknown", have=None, need=None, unit="", parts=["Văn bản đã đọc không có tiêu chí này"], rule="")
        return dict(code=code, status=WORST(c["status"] for c in cells.values()), cells=cells, partner=cfg[0], share=cfg[1])

    # ---------- một gói, nhiều gói ----------
    def tender(self, code, levers: frozenset, shares: dict, credits, won: tuple):
        """Chọn cách dự thầu tốt nhất trong các cách đang mở. Ngang nhau thì ưu tiên độc lập."""
        t = self.tenders[code]
        rs = [self._cell(code, levers, cfg, code in credits, won) for cfg in self.configs(t, levers, shares)]
        return min(rs, key=lambda r: (RANK[r["status"]], sum(RANK[c["status"]] for c in r["cells"].values())))

    def settle_wins(self, sc: Scenario, levers) -> tuple[tuple, list[str]]:
        """Lần lượt nhận từng gói giả định trúng. Gói không còn đủ điều kiện thì không nhận được."""
        won, refused = (), []
        for code in sc.wins:
            if code not in self.tenders:
                continue
            r = self.tender(code, levers, sc.shares, sc.credits, won)
            if r["status"] == "pass":
                won += ((code, r["partner"], r["share"]),)
            else:
                refused.append(code)
        return won, refused

    def board(self, sc: Scenario) -> dict:
        levers = frozenset(x for x in sc.levers if x in self.levers)
        won, refused = self.settle_wins(sc, levers)
        base = {c: self.tender(c, frozenset(), {}, (), ()) for c in self.tenders}
        rows = []
        for code in self.tenders:
            taken = next((w for w in won if w[0] == code), None)
            r = dict(self._cell(code, levers, taken[1:], code in sc.credits, tuple(w for w in won if w[0] != code)) if taken
                     else self.tender(code, levers, sc.shares, sc.credits, won))
            r["won"] = bool(taken)
            if taken:
                r["status"] = "pass"
            r["refused"] = code in refused
            r["base"] = base[code]["status"]
            r["base_cells"] = {k: dict(status=v["status"], have=v["have"], need=v["need"]) for k, v in base[code]["cells"].items()}
            # Đạt nhờ thay đổi dự kiến thì không được trình bày như năng lực đã xác minh
            others = tuple(w for w in won if w[0] != code)
            r["planned"] = r["status"] == "pass" and self.tender(code, frozenset(), {}, (), others)["status"] != "pass"
            r["because"] = self.because(code, sc, levers, others) if r["planned"] else []
            r["broken_by"] = self.broken_by(code, sc, levers, won) if r["status"] != "pass" and won else []
            rows.append(r)
        me = self._party(levers)
        dth = monthly(me)
        win_load = sum(self.tenders[c].price * s / 100 / self.tenders[c].months for c, _, s in won if self.tenders[c].price and self.tenders[c].months)
        rev = [v for v in me.revenue.values() if v is not None]
        return dict(
            rows=rows, resources=self.resources(levers, won), open=sum(r["status"] == "pass" for r in rows), base_open=sum(v["status"] == "pass" for v in base.values()),
            unknown=sum(r["status"] == "unknown" for r in rows), total=len(rows), refused=refused,
            ledger=dict(liquid=me.liquid, ongoing=dth, won=win_load, left=None if me.liquid is None else me.liquid - dth - win_load,
                        base_left=None if self.ws.company.liquid is None else self.ws.company.liquid - monthly(self.ws.company),
                        revenue=sum(rev) / len(rev) if rev else None),
        )

    def resources(self, levers: frozenset, won: tuple) -> dict:
        """Năng lực chung mà mọi gói cùng dùng: tài chính từng bên, nhân sự theo vai trò, hợp đồng chứng minh được."""
        me, load = self._party(levers), self._load(won)
        team = [me] + [self.partners[lv.partner] for lv in map(self.levers.get, sorted(levers)) if lv.type == "partner" and lv.partner in self.partners]
        finance = [dict(id=p.id, name=p.name, liquid=p.liquid, ongoing=monthly(p), won=load[p.id],
                        left=None if p.liquid is None else p.liquid - monthly(p) - load[p.id]) for p in team]
        old, busy = {h.id for h in self.ws.company.staff}, Counter()
        for w, _, _ in won:
            rr = self.tenders[w].req("staff")
            for pos in rr.positions if rr else []:
                busy[pos.role] += pos.count
        staff = [dict(role=role, own=sum(h.role == role and h.id in old for h in me.staff), hired=sum(h.role == role and h.id not in old for h in me.staff),
                      partner=sum(h.role == role for p in team[1:] for h in p.staff), busy=busy[role]) for role in ("manager", "tech", "safety")]
        before = {k.id: k for k in self.ws.company.contracts}
        proof = [dict(id=k.id, name=k.name, kind=k.kind, value=k.value, ok=bool(k.completed) and not k.missing, was=bool(k.completed) and not before[k.id].missing,
                      missing=k.missing) for k in me.contracts]
        return dict(finance=finance, staff=staff, proof=proof)

    def because(self, code, sc, levers, won):
        """Bỏ thử từng thay đổi: thay đổi nào vắng mặt thì gói này không còn đạt."""
        out = [l for l in levers if self.tender(code, levers - {l}, sc.shares, sc.credits, won)["status"] != "pass"]
        if code in sc.credits and self.tender(code, levers, sc.shares, [c for c in sc.credits if c != code], won)["status"] != "pass":
            out.append("credit:" + code)
        return out

    def broken_by(self, code, sc, levers, won):
        """Gói hỏng chỉ vì đã trúng gói khác."""
        if self.tender(code, levers, sc.shares, sc.credits, ())["status"] != "pass":
            return []
        solo = [w[0] for w in won if self.tender(code, levers, sc.shares, sc.credits, tuple(x for x in won if x != w))["status"] == "pass"]
        return solo or [w[0] for w in won]

    def cross(self, sc: Scenario) -> dict:
        """Nếu trúng từng gói thì các gói còn lại ra sao."""
        levers = frozenset(x for x in sc.levers if x in self.levers)
        now = {c: self.tender(c, levers, sc.shares, sc.credits, ()) for c in self.tenders}
        opened = [c for c in now if now[c]["status"] == "pass"]
        grid = {}
        for w in opened:
            won = ((w, now[w]["partner"], now[w]["share"]),)
            grid[w] = {}
            for c in opened:
                if c != w:
                    r = self.tender(c, levers, sc.shares, sc.credits, won)
                    grid[w][c] = dict(status=r["status"], why=[k for k, v in r["cells"].items() if v["status"] != "pass"])
        return dict(codes=opened, grid=grid)

    def share_curve(self, sc: Scenario, lever: str) -> list[dict]:
        """Số gói đủ điều kiện khi tỷ lệ liên danh chạy từ 20% đến 80%."""
        levers = frozenset(x for x in sc.levers if x in self.levers) | {lever}
        won, _ = self.settle_wins(sc, frozenset(x for x in sc.levers if x in self.levers))
        fields = self.levers[lever].fields
        out = []
        for s in range(20, 81, 5):
            sh = {**sc.shares, lever: s}
            out.append(dict(share=s, open=[c for c, t in self.tenders.items() if t.field in fields
                                           and self.tender(c, levers, sh, sc.credits, won)["status"] == "pass"]))
        return out

    # ---------- tìm phương án ----------
    def search(self, max_changes=4, max_days=30, target: int | None = None, must: list[str] = (), min_share=50) -> dict:
        """Thử hết tổ hợp thay đổi trong danh sách. Cam kết tín dụng chỉ tác động đúng một gói
        nên được thêm sau, mỗi cam kết mở tối đa một gói."""
        core = [l for l in self.levers.values() if l.days <= max_days]
        credit_ok = self.ws.credit_days <= max_days
        shares = tuple(range(min_share, 81, 5)) or (min_share,)
        pool, tried = [], 0
        for k in range(0, min(max_changes, len(core)) + 1):
            for combo in combinations(core, k):
                levers = frozenset(l.id for l in combo)
                partners = [l.id for l in combo if l.type == "partner"]
                for ss in product(shares, repeat=len(partners)):
                    tried += 1
                    sh = dict(zip(partners, ss))
                    res = {c: self.tender(c, levers, sh, (), ()) for c in self.tenders}
                    opened = [c for c in res if res[c]["status"] == "pass"]
                    room = max_changes - k
                    extra = []
                    if credit_ok:
                        extra = [c for c in res if c not in opened and self.tender(c, levers, sh, (c,), ())["status"] == "pass"]
                        extra.sort(key=lambda c: (c not in must, c))
                    for n in range(0, min(room, len(extra)) + 1):
                        cr = extra[:n]
                        op = opened + cr
                        if any(m not in op for m in must):
                            continue
                        pool.append(dict(levers=sorted(levers), shares=sh, credits=cr, changes=k + n, open=op, kept=self.kept(res, op),
                                         days=max([l.days for l in combo] + ([self.ws.credit_days] if cr else []), default=0)))
        best_by_k = {}
        for p in pool:
            key = (len(p["open"]), p["kept"], -p["days"])
            if p["changes"] not in best_by_k or key > best_by_k[p["changes"]][0]:
                best_by_k[p["changes"]] = (key, p)
        curve = [dict(changes=k, open=len(best_by_k[k][1]["open"]), option=best_by_k[k][1]) for k in sorted(best_by_k)]
        top = max((len(p["open"]) for p in pool), default=0)
        base = sum(self.tender(c, frozenset(), {}, (), ())["status"] == "pass" for c in self.tenders)
        goal = min(target or max(base + 1, round(top * 0.75)), top)
        picks = {}
        if pool:
            picks["lean"] = min((p for p in pool if len(p["open"]) >= goal), key=lambda p: (p["changes"], -len(p["open"]), -p["kept"], p["days"]))
            picks["wide"] = min((p for p in pool if len(p["open"]) == top), key=lambda p: (p["changes"], -p["kept"], p["days"]))
            # Vững khi trúng: xét các phương án mở ít nhất `goal` gói, tối đa hoá số gói còn giữ được ở lần trúng xấu nhất
            uniq = {}
            for p in pool:
                if len(p["open"]) >= goal:
                    uniq.setdefault((tuple(p["levers"]), tuple(sorted(p["shares"].items())), tuple(p["credits"])), p)
            cand = sorted(uniq.values(), key=lambda p: (-len(p["open"]), p["changes"], -p["kept"], p["days"]))[:250]
            picks["steady"] = max(cand, key=lambda p: (*self.steadiness(p), len(p["open"]), -p["changes"], p["kept"], -p["days"]))
        for p in picks.values():
            p["worst"], p["average"] = self.steadiness(p)
        return dict(tried=tried, pool=len(pool), base=base, top=top, goal=goal, curve=curve, picks=picks)

    def kept(self, res, opened) -> int:
        """Giá trị phần việc công ty tự làm trong các gói đang mở, để không đổi quá nhiều phần cho đối tác."""
        return round(sum((self.tenders[c].price or 0) * res[c]["share"] / 100 for c in opened))

    def steadiness(self, p) -> tuple[int, float]:
        """Trúng một gói bất kỳ trong nhóm đang đạt, còn dự tiếp được bao nhiêu gói: xấu nhất và trung bình."""
        g = self.cross(Scenario(levers=p["levers"], shares=p["shares"], credits=p["credits"]))["grid"]
        n = [sum(v["status"] == "pass" for v in row.values()) for row in g.values()]
        return (min(n), round(sum(n) / len(n), 2)) if n else (0, 0.0)

    def rescue(self, code: str, sc: Scenario) -> list[dict]:
        """Gói mất vì đã trúng gói khác: từng quyết định chưa bật nào giữ lại được nó, vẫn giữ nguyên các gói đã trúng."""
        levers = frozenset(x for x in sc.levers if x in self.levers)
        out = []
        for lid in [l for l in self.levers if l not in levers] + ["credit:" + code] * (code not in sc.credits):
            credits = [*sc.credits, code] if lid.startswith("credit:") else sc.credits
            for share in (reversed(range(50, 81, 5)) if lid in self.levers and self.levers[lid].type == "partner" else (None,)):
                nx = sc.model_copy(update=dict(levers=[*levers] + [lid] * (lid in self.levers), credits=credits, shares={**sc.shares, **({lid: share} if share else {})}))
                now = frozenset(nx.levers)
                won, refused = self.settle_wins(nx, now)
                if not refused and self.tender(code, now, nx.shares, credits, won)["status"] == "pass":
                    out.append(dict(set=[lid], shares={lid: share} if share else {}))
                    break
        return out

    def unlocks(self, code, max_changes=3) -> list[dict]:
        """Các nhóm thay đổi tối thiểu làm một gói đủ điều kiện. Không nhóm nào chứa nhóm khác."""
        found: list[dict] = []
        core = list(self.levers)
        for k in range(0, max_changes + 1):
            for combo in combinations(core, k):
                for credit in (False, True):
                    s = set(combo) | ({"credit:" + code} if credit else set())
                    if len(s) > max_changes or any(set(f["set"]) <= s for f in found):
                        continue
                    partners = [l for l in combo if self.levers[l].type == "partner"]
                    ok = []
                    for ss in product(range(50, 81, 5), repeat=len(partners)):
                        sh = dict(zip(partners, ss))
                        if self.tender(code, frozenset(combo), sh, (code,) if credit else (), ())["status"] == "pass":
                            ok.append(sh)
                    if ok:
                        found.append(dict(set=sorted(s), shares=ok[-1]))
        return sorted(found, key=lambda f: len(f["set"]))
