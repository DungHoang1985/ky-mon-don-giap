# -*- coding: utf-8 -*-
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
DU_LIEU = GOC / "du-lieu-kiem-thu"
QUY_TAC = GOC / "quy-tac"
BK = timezone(timedelta(hours=8))  # giờ Bắc Kinh: mốc trong sách Trung Quốc và trên trang Đài Thiên văn HK


def doc_csv(ten: str, thu_muc: Path = DU_LIEU) -> list[dict]:
    with (thu_muc / ten).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def gio_bk(s: str) -> datetime:
    """'YYYY-MM-DD HH:MM' giờ Bắc Kinh."""
    return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=BK)


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """addopts đã có -q; gõ thêm -q thành -qq và pytest bỏ dòng tổng số test (lặp hai lần ở lượt L4b và lượt 5 Minh Pháp, 06/12/2026):
    khi đó tự in lại dòng tổng để báo cáo luôn có số đếm."""
    if config.get_verbosity() > -2:
        return
    dem = {k: len(v) for k, v in terminalreporter.stats.items() if k and k != "warnings" and v}
    terminalreporter.write_line("Tổng (in lại vì -qq): " + ", ".join(f"{n} {k}" for k, n in sorted(dem.items())))
