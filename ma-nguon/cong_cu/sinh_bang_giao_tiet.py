# -*- coding: utf-8 -*-
"""Sinh kmdg/bang_giao_tiet.py: thời khắc giao tiết 1900–2052 tính sẵn bằng Skyfield + de421 (kế hoạch ghép web G0.5, D1).

Bảng giữ đúng số của Skyfield (anh Dũng chốt Q1 09/11/2026: giữ Skyfield, không theo ephem) và đúng độ phân giải engine vẫn dùng
(giây nguyên, phần lẻ cắt bỏ như l0_lich._giao_tiet_skyfield). Nhờ bảng, engine lúc chạy không cần numpy, Skyfield, de421
(chỉ V6 c — giờ chân thái dương — còn cần Skyfield).

    python cong_cu/sinh_bang_giao_tiet.py          # ghi lại kmdg/bang_giao_tiet.py (~15 s)
    python cong_cu/sinh_bang_giao_tiet.py --kiem   # chỉ kiểm, lệch thì thoát mã 1
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

GOC_MA = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC_MA))
DICH = GOC_MA / "kmdg" / "bang_giao_tiet.py"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def noi_dung() -> str:
    from kmdg.l0_lich import NAM_LICH_DEN, NAM_LICH_TU, _giao_tiet_skyfield
    dong = [
        "# -*- coding: utf-8 -*-",
        '"""Thời khắc giao tiết 1900–2052 (UTC), SINH TỰ ĐỘNG bởi cong_cu/sinh_bang_giao_tiet.py từ Skyfield + de421 — không sửa tay.',
        "",
        "GIAO_TIET[năm] = ((giây Unix UTC, chỉ số tiết 0 = Đông chí … 23), …): các thời khắc giao tiết có UTC trong năm dương lịch đó,",
        "theo thứ tự thời gian; giây nguyên (phần lẻ cắt bỏ như l0_lich._giao_tiet_skyfield). Kiểm: tests/test_bang_giao_tiet.py.",
        '"""',
        "",
        "GIAO_TIET = {",
    ]
    for nam in range(NAM_LICH_TU, NAM_LICH_DEN + 1):
        cap = ", ".join(f"({int((t - EPOCH).total_seconds())}, {i})" for t, i in _giao_tiet_skyfield(nam))
        dong.append(f"    {nam}: ({cap}),")
    dong.append("}")
    return "\n".join(dong) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kiem", action="store_true", help="chỉ so với tệp hiện có")
    a = ap.parse_args(argv)
    moi = noi_dung()
    cu = DICH.read_bytes().decode("utf-8") if DICH.exists() else None
    if a.kiem:
        if cu != moi:
            print(f"LỆCH: {DICH} khác bảng sinh từ Skyfield")
            return 1
        print("khớp")
        return 0
    DICH.write_bytes(moi.encode("utf-8"))
    print(f"đã ghi {DICH} ({len(moi.encode('utf-8')) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
