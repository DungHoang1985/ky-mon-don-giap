"""BAN_GIAO.md không được phình: tối đa 5 mục phiên, tối đa 60 KB (phiên 35, 11/12/2026).

Phiên cũ hơn chuyển nguyên văn sang nhat-ky/ (CLAUDE.md mục Cách làm việc).
"""
from pathlib import Path

import pytest

BAN_GIAO = Path(__file__).resolve().parents[2] / "BAN_GIAO.md"
SO_PHIEN_TOI_DA = 5
CO_TOI_DA = 60_000  # byte


def loi_ban_giao(noi_dung: bytes) -> list[str]:
    loi = []
    if len(noi_dung) > CO_TOI_DA:
        loi.append(f"BAN_GIAO.md {len(noi_dung)} byte > {CO_TOI_DA}: chuyển phiên cũ / điểm vụn sang nhat-ky/")
    chu = noi_dung.decode("utf-8")
    so_phien = sum(1 for d in chu.splitlines() if d.startswith("## Phiên "))
    if so_phien > SO_PHIEN_TOI_DA:
        loi.append(f"BAN_GIAO.md có {so_phien} mục phiên > {SO_PHIEN_TOI_DA}: chuyển phiên cũ nhất sang nhat-ky/")
    return loi


def test_ban_giao_gon():
    if not BAN_GIAO.exists():
        pytest.skip("không có BAN_GIAO.md (bản chép tạm)")
    assert loi_ban_giao(BAN_GIAO.read_bytes()) == []


@pytest.mark.parametrize(
    "noi_dung",
    [
        "".join(f"## Phiên {i}\nx\n" for i in range(6)).encode("utf-8"),  # 6 phiên: phải trượt
        ("## Phiên 1\n" + "a" * 60_001).encode("utf-8"),  # quá cỡ: phải trượt
    ],
    ids=["sau_phien", "qua_co"],
)
def test_ca_co_y_sai_bi_bat(noi_dung):
    assert loi_ban_giao(noi_dung)


def test_ca_dung_khong_bi_bat():
    assert loi_ban_giao("".join(f"## Phiên {i}\nx\n" for i in range(5)).encode("utf-8")) == []
