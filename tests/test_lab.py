"""Phòng thử một gói: tác động từng quyết định, thử sức chịu, so cách làm."""
from itertools import combinations

import pytest

from bizsync import store
from bizsync.engine import Engine
from bizsync.lab import Lab
from bizsync.models import Contract, Scenario

VH, BT, YT = "IB2600617043-00", "IB2600249677-00", "IB2600413529-00"


@pytest.fixture(scope="module")
def lab():
    return Lab(Engine(store.with_levers(store.demo())))


def test_hien_trang_van_han_thieu_ba_dieu_kien(lab):
    v = lab.view(VH, Scenario())
    assert {k for k, c in v["base"]["cells"].items() if c["status"] != "pass"} == {"revenue", "finance", "similar"}
    assert v["cost"] == 0 and v["shocks"] == []


def test_tac_dong_tung_quyet_dinh_bang_bat_tat_that(lab):
    sc = Scenario(levers=["jv-x"], shares={"jv-x": 60})
    v = lab.view(VH, sc)
    for c in v["choices"]:
        ids = [x for x in v["on"] if x != c["id"]] if c["on"] else v["on"] + [c["id"]]
        lv, cr = lab.split(ids)
        assert c["then"] == lab.e.tender(VH, lv, sc.shares, cr, ())["status"], c["id"]
    assert next(c for c in v["choices"] if c["id"] == "doc-h2")["then"] == "pass"


def test_hai_quyet_dinh_du_dieu_kien_va_tong_hop_chi_phi(lab):
    v = lab.view(VH, Scenario(levers=["jv-x", "doc-h2"], shares={"jv-x": 60}))
    assert v["row"]["status"] == "pass" and v["cost"] == 33_000_000 and v["days"] == 10
    assert sorted(v["depends"]) == ["doc-h2", "jv-x"]
    assert v["kept"] == round(lab.e.tenders[VH].price * .6)


def test_thu_suc_chiu_tinh_tay(lab):
    """Nguồn lực tính 85%: 9 x 0,85 - 3,5 + 7,8 x 0,85 - 2,8 = 7,98 tỷ, thấp hơn 9,26 tỷ. Có cam kết tín dụng thì đạt."""
    lv, sh = frozenset(["jv-x", "doc-h2"]), {"jv-x": 60}
    s = {x["id"]: x for x in lab.shocks(VH, lv, sh, ())}
    assert not s["liquid"]["ok"] and s["liquid"]["cells"]["finance"]["have"] == pytest.approx(7.98e9)
    assert {x["id"]: x for x in lab.shocks(VH, lv, sh, (VH,))}["liquid"]["ok"]
    assert s["contract"]["case"].startswith("H2")


def test_suc_chiu_lay_ca_xau_nhat(lab):
    """Mất chỉ huy trưởng chỉ được coi là chịu được khi bỏ bất kỳ ai cũng vẫn đạt."""
    s = {x["id"]: x for x in lab.shocks(BT, frozenset(["doc-h2"]), {}, ())}
    manual = []
    for h in [h for h in lab.e.ws.company.staff if h.role == "manager"]:
        ws = lab.e.ws.model_copy(deep=True)
        ws.company.staff = [x for x in ws.company.staff if x.id != h.id]
        manual.append(Engine(ws).tender(BT, frozenset(["doc-h2"]), {}, (), ())["status"] == "pass")
    assert s["staff-manager"]["ok"] == all(manual)


def _score(o):
    return o["cost"], o["days"], -o["kept"], -o["held"]


@pytest.mark.parametrize("code", [VH, BT])
def test_cac_cach_dua_ra_khong_cach_nao_thua_han_cach_khac(lab, code):
    p = lab.paths(code)
    assert len(p["options"]) >= 3
    for a, b in combinations(p["options"], 2):
        x, y = _score(a), _score(b)
        assert not (all(i <= j for i, j in zip(x, y)) or all(j <= i for i, j in zip(x, y)))
    for o in p["options"]:
        lv, cr = lab.split(o["ids"])
        assert lab.e.tender(code, lv, o["shares"], cr, ())["status"] == "pass"


def test_them_mot_bien_ban_giu_duoc_nhieu_phan_viec_hon(lab):
    o = {tuple(sorted(x["ids"])): x for x in lab.paths(VH)["options"]}
    assert o[("jv-x",)]["share"] == 55 and o[("doc-h2", "jv-x")]["share"] == 70


def test_goi_khong_mo_duoc_thi_noi_ro_vuong_o_dau(lab):
    code = next(c for c, t in lab.e.tenders.items() if t.short == "Yên Trung")
    p = lab.paths(code)
    assert p["options"] == [] and p["blocked"] == ["similar"]


def test_gioi_han_ngay_loai_cach_khong_kip(lab):
    assert all(o["days"] <= 7 for o in lab.paths(BT, max_days=7)["options"])
    assert lab.paths(VH, max_days=7)["options"] == []


def test_du_phong_that_su_chiu_duoc(lab):
    sc = Scenario(levers=["jv-x", "doc-h2"], shares={"jv-x": 60})
    for r in lab.fallback(VH, sc):
        for i in r["fix"]:
            lv, cr = lab.split([*sc.levers, i])
            assert {x["id"]: x["ok"] for x in lab.shocks(VH, lv, sc.shares, cr)}[r["id"]]
    assert {r["id"]: r["fix"] for r in lab.fallback(VH, sc)}["contract"] == []


def test_doi_ho_so_thi_cach_lam_doi():
    ws = store.demo()
    ws.company.contracts.append(Contract(id="Z", name="Z", kind="road", grade=4, value=20_000_000_000, completed="2025-01-10"))
    ws.company.liquid = 20_000_000_000
    ws.company.revenue = {k: 45_000_000_000 for k in ws.company.revenue}
    assert Lab(Engine(ws)).paths(VH)["options"][0]["ids"] == []
