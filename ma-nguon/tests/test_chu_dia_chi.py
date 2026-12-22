# -*- coding: utf-8 -*-
"""Chặn lỗi chuyển giản → phồn đổi 丑 (chi Sửu) thành 醜 (xấu) trong bản chữ sách (08/12/2026).

Ca đã gặp: MP-LD.md dòng 1166–1167 「丁醜」 (đúng là 丁丑, Đinh Sửu) — chữ đi nguyên từ lớp chữ của sách gốc,
người dịch ghi chú tay trong MP-LD.dich.md. Bản tin AI 07/12/2026 (OpenCC sửa đúng lỗi này) nhắc lại.
Quy tắc: 醜 đứng sau một Thiên can, hoặc trong chuỗi địa chi 子醜 / 醜寅 / 醜卯, là lỗi chuyển chữ.
Mỗi chỗ còn giữ (vì sách gốc in như vậy) phải có trong DA_XU_LY và có ghi chú trong bản dịch của sách đó.
"""
import re
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
VBS = GOC / "van-ban-sach"

CAN = "甲乙丙丁戊己庚辛壬癸"
# Khớp chính chữ 醜; báo kèm một chữ đứng trước để định vị (「丁醜」, 「子醜」, 「、醜」).
MAU = re.compile(f"(?:(?<=[{CAN}])|(?<=子)|(?<=子[、\\s]))醜|醜(?=[、\\s]?[寅卯])")

# (mã sách, cụm khớp): lý do giữ. Thêm dòng ở đây chỉ khi sách gốc in đúng như vậy và bản dịch đã ghi chú.
DA_XU_LY = {
    ("MP-LD", "丁醜"): "lớp chữ sách gốc in 丁醜; MP-LD.dich.md có ghi chú dịch là lỗi chuyển phồn thể, đúng là 丑",
}


def tim(chu):
    return [chu[max(0, m.start() - 1):m.end()] for m in MAU.finditer(chu)]


def test_mau_bat_dung_va_khong_bat_nham():
    # ca buộc trượt: phải bắt
    assert tim("2004 年臘月（丁醜）") == ["丁醜"]
    assert tim("子醜寅卯") == ["子醜"]
    assert tim("子、醜、寅") == ["、醜"]
    assert tim("醜寅卯") == ["醜"]
    # ca đúng: không bắt
    assert tim("形醜若") == []
    assert tim("丁丑 子丑寅卯") == []
    assert tim("之醜") == []


def test_ban_chu_sach_khong_co_醜_lam_dia_chi():
    sot = []
    for tep in sorted(VBS.glob("*/*.md")):
        if tep.name.endswith(".dich.md"):
            continue
        ma = tep.parent.name
        for i, dong in enumerate(tep.read_text(encoding="utf-8").splitlines(), 1):
            for cum in tim(dong):
                if (ma, cum) not in DA_XU_LY:
                    sot.append(f"{tep.relative_to(GOC)}:{i} 「{cum}」")
    assert not sot, "醜 đứng chỗ địa chi (đúng là 丑). Sửa bản chữ, hoặc nếu sách gốc in vậy thì ghi chú trong bản dịch và thêm vào DA_XU_LY:\n" + "\n".join(sot)


def test_cho_giu_lai_co_ghi_chu_trong_ban_dich():
    for (ma, cum), ly_do in DA_XU_LY.items():
        dich = VBS / ma / f"{ma}.dich.md"
        assert dich.exists(), f"{ma}: chưa có bản dịch để ghi chú ({ly_do})"
        assert re.search(f"醜[^\\n]{{0,40}}{cum}|{cum}[^\\n]{{0,40}}丑", dich.read_text(encoding="utf-8")), \
            f"{ma}.dich.md chưa ghi chú chỗ 「{cum}」"
