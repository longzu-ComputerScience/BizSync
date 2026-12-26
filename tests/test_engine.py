"""Ca tính tay. Số liệu gói thầu là thật, công ty M và đối tác là giả lập."""
import json
from itertools import combinations, product

import pytest

from bizsync.engine import Engine
from bizsync.models import Scenario
from bizsync.store import demo

VH, VB, ND, BT, TA, YT, HB = ("IB2600617043-00", "IB2600594199-00", "IB2600260215-00", "IB2600249677-00",
                             "IB2600632268-00", "IB2600465134-00", "IB2600413529-00")
HK, TH, LG = "IB2600151866-00", "IB2600197906-00", "IB2600330033-00"


def engine(edit=None):
    ws = demo()
    if edit:
        edit(ws)
    return Engine(ws)


def rows(e, **sc):
    return {r["code"]: r for r in e.board(Scenario(**sc))["rows"]}


def test_hien_tai():
    r = rows(engine())
    assert {c for c in r if r[c]["status"] == "pass"} == {ND, HB, TH}
    assert {c for c in r if r[c]["status"] == "unknown"} == {BT, LG}


def test_doanh_thu_va_nltc_tinh_tay():
    r = rows(engine())
    # (24,9 + 21,0 + 19,2) / 3 = 21,7 tỷ
    assert r[VB]["cells"]["revenue"]["have"] == pytest.approx(21.7e9)
    # 9,0 - 8,4/6 - 4,2/2 = 5,5 tỷ
    assert r[BT]["cells"]["finance"]["have"] == pytest.approx(5.5e9)


def test_lien_danh_cong_doanh_thu_va_nltc_nhung_hop_dong_xet_tung_ben():
    r = rows(engine(), levers=["jv-x"], shares={"jv-x": 60})
    # 21,7 + (27,5 + 26,2 + 24,3)/3 = 47,7; NLTC 5,5 + 7,8 - 11,2/4 = 10,5
    assert r[VB]["status"] == "pass" and r[VB]["partner"] == "X"
    assert r[VB]["cells"]["revenue"]["have"] == pytest.approx(47.7e9)
    assert r[VB]["cells"]["finance"]["have"] == pytest.approx(10.5e9)
    # Văn Hán: công ty nhận 60% cần 0,6 x 15,280396 = 9,168 tỷ, H1 chỉ 8,6 và H2 thiếu chứng từ
    assert r[VH]["cells"]["similar"]["need"] == pytest.approx(9.1682376e9)
    assert r[VH]["status"] == "unknown"


@pytest.mark.parametrize("share, st", [(55, "pass"), (56, "pass"), (57, "unknown"), (74, "fail")])
def test_nguong_ty_le_lien_danh_van_han(share, st):
    # 8,6 / 15,280396 = 56,28%; 11,2 / 15,280396 = 73,30%
    assert rows(engine(), levers=["jv-x"], shares={"jv-x": share})[VH]["status"] == st


def test_hai_cong_trinh_phai_du_tong():
    # Ba Tri cần hai công trình, một cái từ 7,296 và tổng từ 14,592. H1 8,6 + H2 11,2 = 19,8
    r = rows(engine(), levers=["doc-h2"])
    assert r[BT]["status"] == "pass" and r[BT]["planned"] and r[BT]["because"] == ["doc-h2"]
    assert r[BT]["cells"]["similar"]["have"] == pytest.approx(19.8e9)


def test_hop_dong_ngoai_moc_thoi_gian_khong_duoc_tinh():
    r = rows(engine())[YT]["cells"]["similar"]
    assert r["status"] == "fail" and any("trước mốc 2023" in p for p in r["parts"])
    e = engine(lambda ws: setattr(next(k for k in ws.company.contracts if k.id == "H5"), "completed", "2023-01-01"))
    assert rows(e)[YT]["status"] == "pass"


def test_trung_goi_lam_giam_nltc():
    # Trúng Ba Tri độc lập: 5,5 - 14,590644866/7 = 3,4156 tỷ. Văn Hán liên danh: 3,4156 + 5,0 = 8,4156 < 9,260
    e = engine()
    b = e.board(Scenario(levers=["doc-h2", "jv-x"], shares={"jv-x": 60}, wins=[BT]))
    r = {x["code"]: x for x in b["rows"]}
    assert b["ledger"]["left"] == pytest.approx(3.41562e9, rel=1e-4)
    assert r[VH]["cells"]["finance"]["have"] == pytest.approx(8.41562e9, rel=1e-4)
    assert r[VH]["status"] == "fail" and r[VH]["broken_by"] == [BT]


def test_cam_ket_tin_dung_cuu_dung_mot_goi():
    k = dict(levers=["doc-h2", "jv-x"], shares={"jv-x": 60}, wins=[BT])
    a, b = rows(engine(), **k), rows(engine(), **k, credits=[VH])
    assert b[VH]["status"] == "pass"
    assert {c for c in a if a[c]["status"] != b[c]["status"]} == {VH}


def test_moi_nguoi_chi_mot_goi():
    # Hai cán bộ an toàn. Trúng Ba Tri và Vụ Bản thì Hoành Bồ không còn người
    k = dict(shares={"jv-x": 60}, wins=[BT, VB])
    r = rows(engine(), levers=["doc-h2", "jv-x"], **k)
    assert r[HB]["cells"]["staff"]["status"] == "fail" and r[HB]["cells"]["finance"]["status"] == "pass"
    assert rows(engine(), levers=["doc-h2", "jv-x", "hire-at"], **k)[HB]["status"] == "pass"


def test_trung_khong_du_dieu_kien_thi_bi_tu_choi():
    b = engine().board(Scenario(wins=[VH]))
    assert b["refused"] == [VH] and b["ledger"]["won"] == 0


def test_thu_tu_trung_dang_ke_nhung_nguon_luc_khong_am():
    e = engine()
    b = e.board(Scenario(levers=["doc-h2", "jv-x"], wins=[BT, VB, TA, ND, HB]))
    assert b["refused"] and b["ledger"]["left"] >= 0


@pytest.mark.parametrize("edit, code, cell", [
    (lambda ws: ws.company.revenue.update({"2024": None}), VB, "revenue"),
    (lambda ws: setattr(ws.company, "liquid", None), ND, "finance"),
    (lambda ws: setattr(ws.company, "net_worth", None), ND, "legal"),
    (lambda ws: setattr(ws.company, "tax_done", None), TH, "legal"),
    (lambda ws: setattr(ws.company.contracts[0], "completed", None), ND, "similar"),
    (lambda ws: setattr(next(t for t in ws.tenders if t.code == TH).req("similar"), "kind", "other"), TH, "similar"),
])
def test_thieu_du_lieu_thi_chua_ro(edit, code, cell):
    r = rows(engine(edit))[code]
    assert r["cells"][cell]["status"] == "unknown" and r["status"] == "unknown"


def test_goi_khong_co_tieu_chi_khong_bao_gio_dat():
    r = rows(engine(), levers=["doc-h2", "jv-x", "jv-y", "hire", "hire-at", "settle-d2"])
    assert r[LG]["status"] == "unknown"


def test_hai_thay_doi_thay_the_nhau_van_la_du_kien():
    # Ở 55%, Ba Tri mở được bằng H2 hoặc bằng liên danh. Bỏ riêng từng cái không mất gói, nhưng vẫn không phải năng lực đã có
    r = rows(engine(), levers=["doc-h2", "jv-x"], shares={"jv-x": 55})[BT]
    assert r["status"] == "pass" and r["planned"] and r["because"] == []


def test_khong_sua_trang_thai_goc():
    e = engine()
    before = e.ws.model_dump_json()
    e.board(Scenario(levers=list(e.levers), wins=[BT, VB], credits=[VH])); e.search(3); e.unlocks(VH)
    assert e.ws.model_dump_json() == before
    assert e.board(Scenario())["open"] == 3


def test_tim_phuong_an_trung_ket_qua_thu_het():
    """Đối chiếu với cách thử hết viết riêng, gồm cả mọi nhóm cam kết tín dụng."""
    e = engine()
    works = [c for c, t in e.tenders.items() if t.req("finance")]
    items = list(e.levers) + ["credit:" + c for c in works]
    best = {}
    for k in range(3):
        for combo in combinations(items, k):
            lv = frozenset(x for x in combo if x in e.levers)
            cr = [x[7:] for x in combo if x not in e.levers]
            jv = [x for x in lv if x.startswith("jv")]
            for ss in product(range(50, 81, 5), repeat=len(jv)):
                n = sum(e.tender(c, lv, dict(zip(jv, ss)), cr, ())["status"] == "pass" for c in e.tenders)
                best[k] = max(best.get(k, 0), n)
    s = e.search(2)
    assert {c["changes"]: c["open"] for c in s["curve"]} == best
    assert [c["open"] for c in s["curve"]] == [3, 7, 8]


def test_cach_mo_toi_thieu():
    e = engine()
    assert e.unlocks(YT) == []
    sets = [u["set"] for u in e.unlocks(BT)]
    assert ["doc-h2"] in sets and all(len(s) == 1 for s in sets)
