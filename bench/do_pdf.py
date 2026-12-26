"""Đo bộ đọc trên PDF. Chạy: python bench/do_pdf.py  (khoảng một phút, cần Edge hoặc Chrome, ghi bench/ket-qua-pdf.json)

In 18 bản trích trong data/ ra PDF theo hai kiểu (cột chữ và bảng), đọc lại rồi so với đáp án chép tay và với kết quả đọc từ văn bản.
Đây là PDF tự in từ bản trích, không phải file gốc của bên mời thầu.
"""
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from bizsync.extract import extract, read_pdf  # noqa: E402

PATHS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
CSS = '<meta charset="utf-8"><style>body{font:11pt "Times New Roman"}p{margin:4px 0}td{border:1px solid;padding:4px;vertical-align:top}td:nth-child(1){width:16%}td:nth-child(2){width:40%}</style>'
CELLS = ["Yêu cầu", "- Nhà thầu độc lập", "- Tổng các t.viên liên danh", "- Từng thành viên liên danh", "- Tài liệu cần nộp"]


def cot(text: str) -> str:
    return "".join(f"<p>{html.escape(x)}</p>" for x in text.splitlines())


def bang(text: str) -> str:
    """Mỗi tiêu chí thành một hàng năm sáu cột, giống bảng tiêu chuẩn đánh giá trong E-HSMT."""
    ln, out, i, table = text.splitlines(), [], 0, False
    head = lambda j: j + 1 < len(ln) and ln[j + 1] == "Yêu cầu"
    while i < len(ln):
        if head(i):
            row, i = [ln[i]], i + 1
            for k in CELLS:
                if i < len(ln) and ln[i] == k:
                    i, cell = i + 1, []
                    while i < len(ln) and ln[i] not in CELLS and not head(i) and not re.match("Vị trí công việc|Khả năng huy động|Yêu cầu về", ln[i]):
                        cell.append(ln[i])
                        i += 1
                    row.append(" ".join(cell))
            out.append(("" if table else "<table>") + "<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in row) + "</tr>")
            table = True
        else:
            out.append(("</table>" if table else "") + f"<p>{html.escape(ln[i])}</p>")
            table, i = False, i + 1
    return "".join(out) + ("</table>" if table else "")


def tom_tat(t):
    """Mọi thứ đọc được, trừ câu trích và vị trí."""
    skip = {"source", "checks"}
    reqs = [{**{k: v for k, v in r.model_dump().items() if k not in skip}, "positions": [(p.role, p.count, p.min_years, p.min_contracts) for p in r.positions]} for r in t.requirements]
    return reqs, t.price, t.months, t.closing, t.short, t.unread


def do(out: Path):
    browser = next((p for p in PATHS if Path(p).exists()), None) or shutil.which("chromium") or shutil.which("google-chrome")
    gold = json.loads((ROOT / "data/dap-an.json").read_text(encoding="utf8"))
    jobs = [(n, c, k) for n in ("demo", "ngoai_mau") for c in gold[n] for k in ("cot", "bang")]
    src = lambda n, c: (ROOT / "data" / {"demo": "goi-thau", "ngoai_mau": "doc-thu"}[n] / f"{c}.txt").read_text(encoding="utf8")

    def in_pdf(job, tab):
        n, c, k = job
        h, p = out / f"{c}-{k}.html", out / f"{c}-{k}.pdf"
        h.write_text(CSS + (cot if k == "cot" else bang)(src(n, c)), encoding="utf8")
        subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={out / f'ho-so-{tab}'}", "--no-pdf-header-footer", f"--print-to-pdf={p}", h.as_uri()], capture_output=True, timeout=90)
        return p

    with ThreadPoolExecutor(3) as ex:  # ba trình duyệt, mỗi cái dùng lại hồ sơ của mình cho nhanh
        parts = list(ex.map(lambda i: [in_pdf(j, i) for j in jobs[i::3]], range(3)))
    files = [parts[i % 3][i // 3] for i in range(len(jobs))]
    kq = {}
    for (n, c, k), p in zip(jobs, files):
        r = kq.setdefault(k, {}).setdefault(n, dict(nguong=0, dung=0, sot=0, sai=0, khac_ban_chu=[]))
        t = extract(*read_pdf(p.read_bytes()))
        for key in ("revenue", "finance", "similar"):
            if key in gold[n][c]:
                q = t.req(key)
                r["nguong"] += 1
                r["sot" if q is None else "dung" if q.value == gold[n][c][key] else "sai"] += 1
        if tom_tat(t) != tom_tat(extract(src(n, c))):
            r["khac_ban_chu"].append(c)
    return kq


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="bizsync-pdf-", ignore_cleanup_errors=True) as d:
        kq = do(Path(d))
    (ROOT / "bench/ket-qua-pdf.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps(kq, ensure_ascii=False, indent=1))
