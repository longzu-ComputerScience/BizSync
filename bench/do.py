"""Các phép đo của BizSync. Chạy: python bench/do.py  (khoảng một phút, ghi bench/ket-qua.json)

Gói thầu là thật. Công ty trong phép C, D và E là giả lập, sinh ngẫu nhiên với hạt giống cố định.
"""
import json
import random
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from bizsync.engine import Engine  # noqa: E402
from bizsync.extract import extract  # noqa: E402
from bizsync.lab import Lab  # noqa: E402
from bizsync.models import Contract, Scenario  # noqa: E402
from bizsync.store import demo  # noqa: E402
from bizsync.verify import verify  # noqa: E402

GOLD = json.loads((ROOT / "data/dap-an.json").read_text(encoding="utf8"))
KEYS = ("revenue", "finance", "similar")


def text(folder, code):
    return (ROOT / "data" / folder / f"{code}.txt").read_text(encoding="utf8")


def doc():
    """A. Đọc ngưỡng tiền: đúng, sót, sai."""
    out = {}
    for name, folder in (("demo", "goi-thau"), ("ngoai_mau", "doc-thu")):
        ok = miss = wrong = 0
        for code, g in GOLD[name].items():
            t = extract(text(folder, code))
            for k in KEYS:
                if k in g:
                    r = t.req(k)
                    ok += bool(r and r.value == g[k]); miss += r is None; wrong += bool(r and r.value != g[k])
        out[name] = dict(goi=len(GOLD[name]), nguong=ok + miss + wrong, dung=ok, sot=miss, sai=wrong)
    return out


def chen_loi():
    """B. Cố ý làm sai bản đọc rồi xem bước kiểm chứng bắt được bao nhiêu."""
    out, clean, flagged = {}, 0, 0
    files = [("goi-thau", c) for c in GOLD["demo"]] + [("doc-thu", c) for c in GOLD["ngoai_mau"]]
    for folder, code in files:
        s = text(folder, code)
        for k in KEYS:
            base = extract(s)
            r = base.req(k)
            if not r:
                continue
            clean += 1
            flagged += any(not c["ok"] for c in r.checks)
            before = {c["text"] for c in r.checks if not c["ok"]}
            v = r.value
            digits = str(v)
            i = next((i for i in range(1, len(digits)) if digits[i] != digits[i - 1]), 1)
            other = next((base.req(o) for o in KEYS if o != k and base.req(o) and base.req(o).value != v), None)
            cases = {"thiếu ba số 0": dict(value=v // 1000), "thừa một số 0": dict(value=v * 10),
                     "đảo hai chữ số": dict(value=int(digits[: i - 1] + digits[i] + digits[i - 1] + digits[i + 1:])), "số bịa từ giá gói": dict(value=round(base.price * 0.7))}
            if other:
                cases["lấy nhầm số và câu của tiêu chí khác"] = dict(value=other.value, source=other.source)
            # Khó nhất: câu trích đúng tiêu chí nhưng nhặt nhầm một số khác trong chính câu đó
            nums = {int(re.sub(r"\D", "", n)) for n in re.findall(r"\d{1,3}(?:[.,]\d{3})+", r.source.quote)} - {v}
            if nums:
                cases["nhầm số khác trong cùng câu"] = dict(value=max(nums))
            for name, ch in cases.items():
                if ch["value"] == v:
                    continue
                t = base.model_copy(deep=True)
                q = t.req(k)
                for a, b in ch.items():
                    setattr(q, a, b)
                verify(t, s)
                bad = [c["text"] for c in t.req(k).checks if not c["ok"] and c["text"] not in before]
                d = out.setdefault(name, dict(ca=0, bat_cau_trich=0, bat_tat_ca=0))
                d["ca"] += 1
                d["bat_cau_trich"] += any("Không thấy số" in b for b in bad)
                d["bat_tat_ca"] += bool(bad)
    return dict(loi=out, ban_dung=clean, bao_nham=flagged)


def cong_ty(rng):
    """Một nhà thầu giả lập cỡ nhỏ và vừa, cùng danh sách thay đổi với bản demo."""
    ws = demo()
    size = rng.uniform(0.5, 1.6)
    for p, s in [(ws.company, size)] + [(q, rng.uniform(0.5, 1.5)) for q in ws.partners]:
        p.revenue = {y: round(v * s * rng.uniform(0.85, 1.15)) for y, v in p.revenue.items()}
        p.liquid = round(p.liquid * s * rng.uniform(0.6, 1.4))
        for o in p.ongoing:
            o.unpaid = round(o.unpaid * s * rng.uniform(0.3, 1.2))
        for k in p.contracts:
            k.value = round(k.value * s * rng.uniform(0.6, 1.4))
    c = ws.company
    if rng.random() < 0.5:
        c.contracts.append(Contract(id="H6", name="H6", kind=rng.choice(["infra", "road", "civil"]), grade=rng.choice([3, 4]),
                                    value=round(rng.uniform(3e9, 12e9)), completed="2024-03-01"))
    c.staff = [h for h in c.staff if rng.random() < 0.85 or h.role == "manager"]
    return ws


SHARES = (50, 60, 70)


def evaluate(e, st):
    lv, sh, cr = frozenset(l for l in st if ":" not in l), {l.split(":")[0]: int(l.split(":")[1]) for l in st if l.startswith("jv")}, [l[7:] for l in st if l.startswith("credit:")]
    lv = frozenset(list(lv) + list(sh))
    return sum(e.tender(c, lv, sh, cr, ())["status"] == "pass" for c in e.tenders)


def moves(e, st):
    used = {x.split(":")[0] for x in st if not x.startswith("credit")}
    for l in e.levers.values():
        if l.id not in used:
            yield from ([f"{l.id}:{s}" for s in SHARES] if l.type == "partner" else [l.id])
    for c, t in e.tenders.items():
        if t.req("finance") and "credit:" + c not in st:
            yield "credit:" + c


def tung_buoc(e, k):
    st = []
    for _ in range(k):
        now = evaluate(e, st)
        best = max(((evaluate(e, st + [m]), m) for m in moves(e, st)), default=(now, None), key=lambda x: x[0])
        if best[0] <= now:
            break
        st.append(best[1])
    return evaluate(e, st)


def tung_goi(e, k):
    """Cách làm thường gặp: đi từ gói lớn nhất, vá xong gói này mới sang gói khác."""
    st = []
    for c, _ in sorted(e.tenders.items(), key=lambda x: -(x[1].price or 0)):
        lv = frozenset(x.split(":")[0] for x in st if not x.startswith("credit"))
        sh = {x.split(":")[0]: int(x.split(":")[1]) for x in st if x.startswith("jv")}
        if e.tender(c, lv, sh, [x[7:] for x in st if x.startswith("credit")], ())["status"] == "pass":
            continue
        for u in e.unlocks(c, 2):
            add = [f"{x}:{u['shares'][x] // 10 * 10}" if x.startswith("jv") else x for x in u["set"]]
            add = [a for a in add if a.split(":")[0] not in {x.split(":")[0] for x in st if not x.startswith("credit")} and a not in st]
            if len(st) + len(add) <= k:
                st += add
                break
    return evaluate(e, st)


def tim(n=50, k=3):
    """C. Tìm phương án so với hai cách làm đơn giản. D. Trúng một gói làm hỏng gói khác thường tới mức nào."""
    rng = random.Random(2026)
    s = dict(ban_dau=0, tung_goi=0, tung_buoc=0, tim=0)
    hon_goi = hon_buoc = 0
    t_search, hits, by = [], [], {"it": [], "vua": [], "du": []}
    for _ in range(n):
        e = Engine(cong_ty(rng))
        a = evaluate(e, [])
        g, b = tung_goi(e, k), tung_buoc(e, k)
        t0 = time.perf_counter()
        r = e.search(k)
        t_search.append(time.perf_counter() - t0)
        s["ban_dau"] += a; s["tung_goi"] += g; s["tung_buoc"] += b; s["tim"] += r["top"]
        hon_goi += r["top"] > g; hon_buoc += r["top"] > b
        p = r["picks"]["wide"]
        x = e.cross(Scenario(levers=p["levers"], shares=p["shares"], credits=p["credits"]))
        if len(x["codes"]) >= 2:
            lost = [sum(v["status"] != "pass" for v in row.values()) for row in x["grid"].values()]
            left = e.ws.company.liquid - sum(o.unpaid / o.months_left for o in e.ws.company.ongoing)
            hits.append(any(lost))
            by["it" if left < 4e9 else "vua" if left < 8e9 else "du"].append(any(lost))
    t_search.sort()
    return dict(cong_ty=n, toi_da_thay_doi=k, trung_binh={a: round(b / n, 2) for a, b in s.items()}, hon_tung_goi=hon_goi / n, hon_tung_buoc=hon_buoc / n,
                giay_trung_vi=round(t_search[n // 2], 2), giay_lon_nhat=round(t_search[-1], 2),
                trung_lam_hong=dict(chung=round(sum(hits) / len(hits), 2), theo_nltc={a: dict(n=len(b), ty_le=round(sum(b) / len(b), 2) if b else None) for a, b in by.items()}))


def _mot_cong_ty(ws):
    e, out = Engine(ws), []
    lab = Lab(e)
    for c, t in e.tenders.items():
        if c == "IB2600330033-00" or e.tender(c, frozenset(), {}, (), ())["status"] == "pass":
            continue  # gói Láng không có đủ tiêu chí trong văn bản đã đọc
        t0 = time.perf_counter()
        p = lab.paths(c, 3)
        o, g = p["options"], time.perf_counter() - t0
        pick = {k: next(x for x in o if k in x["best"]) for k in ("cheap", "work", "firm")} if o else {}
        out.append(dict(giay=g, thu=p["tried"], cach=len(o), **{k: dict(cost=v["cost"], kept=v["kept"], held=v["held"], of=v["of"]) for k, v in pick.items()}))
    return out


def so_cach(n=50):
    """E. Màn So cách làm: gói chưa đủ thì có mở được không, và có thật sự phải đánh đổi không."""
    rng = random.Random(2026)
    with ProcessPoolExecutor(4) as ex:
        xs = [x for r in ex.map(_mot_cong_ty, [cong_ty(rng) for _ in range(n)]) for x in r]
    ok = [x for x in xs if x["cach"]]
    m = len(ok)
    mid = lambda v: sorted(v)[len(v) // 2]
    return dict(cong_ty=n, goi_moi_cong_ty=9, chua_du=len(xs), mo_duoc=m, ty_le_mo=round(m / len(xs), 2), to_hop_trung_binh=round(sum(x["thu"] for x in xs) / len(xs)),
                cach_trung_binh=round(sum(x["cach"] for x in ok) / m, 1), co_danh_doi=round(sum(x["cach"] > 1 for x in ok) / m, 2),
                re_nhat_khong_ben_nhat=round(sum(x["cheap"]["held"] < x["firm"]["held"] for x in ok) / m, 2),
                re_nhat_khong_giu_nhieu_nhat=round(sum(x["cheap"]["kept"] < x["work"]["kept"] for x in ok) / m, 2),
                chiu_duoc=dict(re_nhat=round(sum(x["cheap"]["held"] / x["cheap"]["of"] for x in ok) / m, 2), ben_nhat=round(sum(x["firm"]["held"] / x["firm"]["of"] for x in ok) / m, 2)),
                chi_phi_trung_vi_trieu=dict(re_nhat=round(mid([x["cheap"]["cost"] for x in ok]) / 1e6), ben_nhat=round(mid([x["firm"]["cost"] for x in ok]) / 1e6)),
                giay_trung_vi=round(mid([x["giay"] for x in xs]), 2))


def toc_do():
    e = Engine(demo())
    t0 = time.perf_counter(); e.board(Scenario()); a = time.perf_counter() - t0
    t0 = time.perf_counter(); e.board(Scenario(levers=["doc-h2", "jv-x"], wins=["IB2600249677-00"])); b = time.perf_counter() - t0
    return dict(lan_dau_ms=round(a * 1000, 1), doi_kich_ban_ms=round(b * 1000, 1))


if __name__ == "__main__":
    t0 = time.time()
    kq = dict(doc=doc(), kiem_chung=chen_loi(), tinh_lai=toc_do(), tim=tim(), so_cach=so_cach())
    kq["tong_giay"] = round(time.time() - t0, 1)
    (ROOT / "bench/ket-qua.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(kq, ensure_ascii=False, indent=1))
