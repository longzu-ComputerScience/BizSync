"""Dữ liệu làm việc, lưu ở var/ (không đưa lên git).

Hai không gian tách nhau: "mau" là bộ demo đọc từ data/, "rieng" là hồ sơ người dùng tự lập. Khôi phục mẫu không đụng tới hồ sơ riêng.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .extract import extract
from .models import Lever, Party, Person, Tender, Workspace

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
VAR = Path(os.environ.get("BIZSYNC_VAR", ROOT / "var"))


def demo() -> Workspace:
    ws = Workspace(**json.loads((DATA / "cong-ty.json").read_text(encoding="utf8")))
    for f in sorted((DATA / "goi-thau").glob("*.txt")):
        t = extract(f.read_text(encoding="utf8"))
        t.approved = True  # đội đã đối chiếu tay, xem tests/test_extract.py
        ws.tenders.append(t)
    order = {"works": 0, "goods": 1, "service": 2}
    ws.tenders.sort(key=lambda t: (order.get(t.field, 3), -(t.price or 0)))
    return ws


FILES = {"mau": "workspace.json", "rieng": "rieng.json"}
TEXTS = {"mau": "goi-thau", "rieng": "goi-thau-rieng"}


def active() -> str:
    f = VAR / "dang-dung.txt"
    mode = f.read_text(encoding="utf8").strip() if f.exists() else "mau"
    return mode if mode in FILES and (mode == "mau" or has_own()) else "mau"


def has_own() -> bool:
    return (VAR / FILES["rieng"]).exists()


def activate(mode: str) -> None:
    VAR.mkdir(parents=True, exist_ok=True)
    (VAR / "dang-dung.txt").write_text(mode, encoding="utf8")


def load(mode: str | None = None) -> Workspace:
    f = VAR / FILES[mode or active()]
    return Workspace(**json.loads(f.read_text(encoding="utf8"))) if f.exists() else demo()


def save(ws: Workspace, mode: str | None = None) -> None:
    VAR.mkdir(parents=True, exist_ok=True)
    f = VAR / FILES[mode or active()]
    tmp = f.with_suffix(".tmp")
    tmp.write_text(ws.model_dump_json(indent=1), encoding="utf8")
    tmp.replace(f)


def _clear(mode: str) -> None:
    (VAR / FILES[mode]).unlink(missing_ok=True)
    for f in (VAR / TEXTS[mode]).glob("*.txt"):
        f.unlink()


def reset() -> Workspace:
    """Đưa bộ mẫu về ban đầu. Hồ sơ riêng giữ nguyên."""
    _clear("mau")
    return demo()


def create_own(name: str, with_tenders: bool, year: int) -> Workspace:
    """Hồ sơ trống: chưa khai gì thì mọi kết quả là chưa rõ, không mượn số của công ty mẫu."""
    ws = Workspace(company=Party(id="M", name=name, synthetic=False, revenue={str(y): None for y in range(year - 1, year - 4, -1)}),
                   partners=[], levers=[], tenders=demo().tenders if with_tenders else [])
    _clear("rieng")
    save(ws, "rieng")
    activate("rieng")
    return ws


def drop_own() -> None:
    _clear("rieng")
    activate("mau")


def write_text(code: str, text: str) -> None:
    d = VAR / TEXTS[active()]
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{code}.txt").write_text(text, encoding="utf8")


def text_of(t: Tender) -> str:
    for base in (VAR / TEXTS[active()], DATA / "goi-thau"):
        f = base / f"{t.code}.txt"
        if f.exists():
            return f.read_text(encoding="utf8")
    return ""


ALL_KINDS = ["road", "civil", "infra", "it"]
HIRE = {"manager": "chỉ huy trưởng", "tech": "kỹ thuật thi công", "safety": "cán bộ an toàn"}


def with_levers(ws: Workspace) -> Workspace:
    """Sinh danh sách thay đổi từ hồ sơ: hợp đồng thiếu chứng từ, đối tác, và với hồ sơ riêng thêm quyết toán sớm, thuê người.

    Bộ mẫu đã có danh sách chọn sẵn trong data/cong-ty.json nên chỉ bổ sung phần người dùng thêm vào."""
    own = not ws.company.synthetic
    lv = [] if own else [x for x in ws.levers if not x.id.startswith(("tu-", "them-"))]
    docs, partners = {x.contract for x in lv}, {x.partner for x in lv}
    for k in ws.company.contracts:
        if k.missing and k.id not in docs:
            lv.append(Lever(id=f"tu-doc-{k.id}", type="document", title=f"Bổ sung chứng từ cho {k.name}", detail=f"Đang thiếu {', '.join(k.missing)} nên hợp đồng chưa được tính", days=7, contract=k.id))
    for p in ws.partners:
        if p.id not in partners:
            lv.append(Lever(id=f"tu-jv-{p.id}", type="partner", title=f"Liên danh với {p.name}", detail="Mỗi bên nhận phần việc theo tỷ lệ", days=10, partner=p.id, share=60, fields=["works", "goods", "service"]))
    if own:
        for o in ws.company.ongoing:
            lv.append(Lever(id=f"tu-settle-{o.id}", type="settle", title=f"Quyết toán sớm {o.name}", detail="Hết phần chưa thanh toán nên không còn chiếm nguồn lực hàng tháng", days=20, ongoing=o.id))
        for role, what in HIRE.items():
            lv.append(Lever(id=f"tu-hire-{role}", type="hire", title=f"Thuê thêm {what}", detail="Giả định người có 5 năm kinh nghiệm và 2 hợp đồng tương tự", days=15,
                            person=Person(id=f"moi-{role}", name=f"Người thuê thêm, {what}", role=role, kinds=ALL_KINDS, years=5, contracts=2)))
    for x in ws.custom:
        if not any(y.id == x.id for y in lv):
            lv.append(x)
    ws.levers = [x.model_copy(update=ws.tweaks[x.id]) if x.id in ws.tweaks else x for x in lv]
    return ws
