import json
from pathlib import Path

import pytest

from bizsync.extract import extract

DATA = Path(__file__).parent.parent / "data"
GOLD = json.loads((DATA / "dap-an.json").read_text(encoding="utf8"))


def read(folder, code):
    return extract((DATA / folder / f"{code}.txt").read_text(encoding="utf8"))


@pytest.mark.parametrize("code", GOLD["demo"])
def test_goi_demo_khop_dap_an_tay(code):
    g, t = GOLD["demo"][code], read("goi-thau", code)
    assert t.code == code and t.price == g["price"]
    for k in ("revenue", "finance", "similar"):
        assert (t.req(k).value if t.req(k) else None) == g.get(k), k
    if "since" in g:
        assert t.req("similar").since == g["since"] and t.req("similar").total == g.get("total")
    if "staff" in g:
        assert sum(p.count for p in t.req("staff").positions) == g["staff"]
    assert all(c["ok"] for r in t.requirements for c in r.checks)


@pytest.mark.parametrize("code", GOLD["ngoai_mau"])
def test_goi_la_khong_duoc_doc_sai_so(code):
    """Gói chưa gặp: được phép bỏ sót, nhưng phải báo là chưa đọc được, và không được ra số khác đáp án."""
    g, t = GOLD["ngoai_mau"][code], read("doc-thu", code)
    for k in ("revenue", "finance", "similar"):
        r = t.req(k)
        if r is None:
            assert k not in g or k in t.unread
        else:
            assert r.value == g[k]


def test_goi_khong_co_tieu_chi_thi_de_trong():
    t = read("goi-thau", "IB2600330033-00")
    assert t.requirements == [] and t.price


@pytest.mark.parametrize("sua, mong", [
    (("20.265.000.000", "2.026.500.000"), "Lệch công thức mẫu"),
    (("4.378.000.000(8)", "43.780.000.000(8)"), "Lệch công thức mẫu"),
    (("Giá trị tối thiểu: 4.378.000.000", "Giá trị tối thiểu: 3.378.000.000"), "Giá trị cam kết tín dụng khác"),
    (("14.592.000.000", "13.592.000.000"), "không bằng số công trình"),
])
def test_ho_so_bat_thuong_thi_gan_co(sua, mong):
    s = (DATA / "goi-thau/IB2600249677-00.txt").read_text(encoding="utf8")
    assert sua[0] in s
    t = extract(s.replace(*sua))
    assert any(mong in c["text"] and not c["ok"] for r in t.requirements for c in r.checks)


def test_nhan_su_bang_va_ghi_chu_lech_nhau():
    s = (DATA / "goi-thau/IB2600632268-00.txt").read_text(encoding="utf8")
    s = s.replace("(Tối thiểu 05 năm hoặc 01 hợp đồng)", "(Tối thiểu 07 năm hoặc 01 hợp đồng)", 1)
    assert any("ghi chú ghi 7 năm" in c["text"] for c in extract(s).req("staff").checks)
