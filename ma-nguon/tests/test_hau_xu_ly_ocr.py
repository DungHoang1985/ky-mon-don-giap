# -*- coding: utf-8 -*-
"""Quy tắc sửa chữ OCR (cong_cu/hau_xu_ly.py): OCR đọc cả 己 (can Kỷ), 巳 (chi Tị) và 已 (đã) thành 已.
Mỗi ca lấy từ một chỗ có thật trong sách (chữ OCR thô → chữ đúng theo ảnh trang / chuỗi can chi).
Sửa 08/11/2026 (DX3 rà soát hệ thống): trước đó S05/S06 đổi mọi 已 cạnh can chi thành 己."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "cong_cu"))
from hau_xu_ly import SUA  # noqa: E402


def sua(s: str) -> str:
    for _, mau, thay in SUA:
        s = mau.sub(thay, s)
    return s


CA = [
    # (nguồn, OCR thô, chữ đúng)
    ("CQ tr.pdf 24 chuỗi địa chi qua xuống dòng", "寅申已\n亥为中元", "寅申巳\n亥为中元"),
    ("CQ tr.pdf 231", "寅申已亥为四孟", "寅申巳亥为四孟"),
    ("CQ tr.pdf 185", "至辰已日方晴", "至辰巳日方晴"),
    ("CQ tr.pdf 185 giờ Tị", "风停雨细已时止", "风停雨细巳时止"),
    ("CQ tr.pdf 202", "或言辰已是和非", "或言辰巳是和非"),
    ("CQ tr.pdf 231 nguyệt tướng", "以已将加地盘申上", "以巳将加地盘申上"),
    ("CQ tr.pdf 233 nguyệt tướng", "六月午，七月已，八月辰", "六月午，七月巳，八月辰"),
    ("CQ tr.pdf 233 can chi liền", "出天门戊辰，入地户已已，伏太阴丁卯", "出天门戊辰，入地户己巳，伏太阴丁卯"),
    ("TKCM tr.pdf 88 chuỗi chi", "辰已午未申", "辰巳午未申"),
    ("TKCM tr.pdf 88 có dấu 、", "把寅、申、已、亥称为四孟", "把寅、申、巳、亥称为四孟"),
    ("TKCM tr.pdf 88 can chi", "甲寅、甲申、已已、己亥", "甲寅、甲申、己巳、己亥"),
    ("KNCM tr.pdf 402", "寅申已亥用中元", "寅申巳亥用中元"),
    ("CQ tr.pdf 19", "甲戌已王、甲申庚金", "甲戌己土、甲申庚金"),
    ("CQ tr.pdf 53", "得区格者", "得凶格者"),
    ("CQ tr.pdf 53 tên mục", "占出行水陆吉区", "占出行水陆吉凶"),
    ("giờ can chi", "庚辰时  辛已时  王午时", "庚辰时  辛巳时  壬午时"),
    ("TKCM tr.pdf 80 danh sách", "庚辰、辛已、王午", "庚辰、辛巳、壬午"),
    ("TKCM tr.pdf 319 qua xuống dòng", "为己已\n日", "为己巳\n日"),
    ("KNCM tr.pdf 395", "1989年己已，", "1989年己巳，"),
    # Phải giữ là 己
    ("CQ tr.pdf 24 can chi 己卯", "甲子、已卯、甲午、已酉", "甲子、己卯、甲午、己酉"),
    ("TKCM tr.pdf 88 己丑 己未", "甲戌、已丑、已未", "甲戌、己丑、己未"),
    ("CQ tr.pdf 239 戊己 + chi", "旺于四季戊已辰戌丑未年", "旺于四季戊己辰戌丑未年"),
    ("MP-TXL tr.pdf 6 dãy can", "戌、已、庚、辛", "戌、己、庚、辛"),
    ("KNCM tr.pdf 144 lục nghi", "甲戌已辰戌相冲", "甲戌己辰戌相冲"),
    ("MP-TXL tr.pdf 66 地遁格 (ảnh trang)", "乙已相逢+开门", "乙己相逢+开门"),
    # Phải giữ là 已 (đã)
    ("KNCM tr.pdf 295", "下午\n已死亡", "下午\n已死亡"),
    ("TKCM tr.pdf 316", "自己已回到家中", "自己已回到家中"),
    ("已经", "丁已经落宫", "丁已经落宫"),
]


@pytest.mark.parametrize("nguon,ocr,dung", CA, ids=[c[0] for c in CA])
def test_sua_chu_can_chi(nguon, ocr, dung):
    assert sua(ocr) == dung
