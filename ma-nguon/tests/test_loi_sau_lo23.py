# -*- coding: utf-8 -*-
"""Sửa lời sau lô kiểm mù 23 điểm (lo/kiem-mu-23-diem/DOI_CHIEU.md nhóm 1–2; Thủy Còi quyết theo quyền anh Dũng giao 19/12/2026).

1. DB-KS cha mẹ hỏi cho con (C1, 考生 = 时干 — TKCM tr.pdf 221): câu sách L5D-KS-01/02/04 có chủ ngữ «Bạn» phải nói về thí sinh
   («Con (thí sinh) …»); chính thí sinh hỏi thì giữ «Bạn».
2. Phi Bàn câu chưa xét vì thiếu can sinh (V30 (a)): chữ nói đúng thứ còn thiếu theo lý do chưa xét (ngày sinh / năm sinh),
   không luôn ghi «cần năm sinh».

Mỗi phép kiểm có một ca cố ý sai phải trượt (đánh dấu «ca cố ý sai»).
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from kmdg import l5_duong_ban_dung_than as D
from kmdg import loi_luan as LL
from kmdg import loi_luan_duong_ban as LDB
from kmdg import xuat_json as X
from kmdg.duong_ban import luan_doan_muc_tu_thoi_diem
from kmdg.l5_yeu_to import THIEU_SINH

TZ = timezone(timedelta(hours=7))
CHA_ME = {"考生": ("时干",)}
THI_SINH = {"考生": ("日干",)}
KS_BAN = ("L5D-KS-01", "L5D-KS-02", "L5D-KS-04")   # câu DB-KS có chủ ngữ «Bạn» (quy-tac/nhan_cau_l5.csv)


# ------------------------------------------------------------------ 1. DB-KS: câu sách theo người hỏi

def _nghia_ks(ma: str, vai: dict) -> str:
    c = LDB._cau_ap(D.MUC["DB-KS"], SimpleNamespace(ma=ma, nguon="TKCM"), vai=vai)
    return LL._nh(c)[3]


@pytest.mark.parametrize("ma, cha_me, thi_sinh", [
    ("L5D-KS-01", "Con (thí sinh) thi đỗ vào trường mong muốn", "Bạn thi đỗ vào trường mong muốn"),
    ("L5D-KS-02", "Con (thí sinh) vẫn đỗ được vào trường khá tốt", "Bạn vẫn đỗ được vào trường khá tốt"),
    ("L5D-KS-04", "Con (thí sinh) chắc chắn thi không đỗ", "Bạn chắc chắn thi không đỗ"),
    ("L5D-KS-03", "Điểm thi không cao nhưng vẫn được tuyển", "Điểm thi không cao nhưng vẫn được tuyển"),
])
def test_ks_cau_sach_theo_nguoi_hoi(ma, cha_me, thi_sinh):
    assert _nghia_ks(ma, CHA_ME) == cha_me
    assert _nghia_ks(ma, THI_SINH) == thi_sinh
    assert _nghia_ks(ma, {}) == thi_sinh   # không chọn = chính thí sinh hỏi (mặc định)
    # ca cố ý sai: cha mẹ hỏi mà lời vẫn là lời của thí sinh tự hỏi → phải khác (trừ câu không có chủ ngữ «Bạn»)
    assert (_nghia_ks(ma, CHA_ME) != thi_sinh) == (ma in KS_BAN)


def test_ks_ten_chu_ngu_lay_tu_ten_vai_chon(monkeypatch):
    """Tên chủ ngữ lấy từ TEN_VAI_CHON (C1), không gõ chuỗi riêng: đổi tạm tên vai thì nguyên câu sách đổi theo (Codex vòng 1 NHẸ:
    so với giá trị cố định không bắt được mã gõ cứng «Con (thí sinh)»)."""
    m = D.MUC["DB-KS"]
    assert LDB.ten_chu_ngu(m, CHA_ME) == LDB.TEN_VAI_CHON[("DB-KS", "考生", ("时干",))] == "con (thí sinh)"
    assert LDB.ten_chu_ngu(m, THI_SINH) is None
    assert LDB.ten_chu_ngu(D.MUC["DB-JB"], {}) is None
    assert not LL.la_ta(LDB.ten_chu_ngu(m, CHA_ME))
    # ca cố ý sai: mã gõ cố định «Con (thí sinh)» thì đổi tên tạm dưới đây không đổi câu → trượt
    monkeypatch.setitem(LDB.TEN_VAI_CHON, ("DB-KS", "考生", ("时干",)), "người con đi thi")
    assert _nghia_ks("L5D-KS-04", CHA_ME) == "Người con đi thi chắc chắn thi không đỗ"
    assert _nghia_ks("L5D-KS-01", CHA_ME) == "Người con đi thi thi đỗ vào trường mong muốn"
    assert _nghia_ks("L5D-KS-04", THI_SINH) == "Bạn chắc chắn thi không đỗ"   # tự hỏi giữ nguyên
    assert _nghia_ks("L5D-KS-04", {}) == "Bạn chắc chắn thi không đỗ"


def test_ks_cha_me_loi_luan_ca_lo_kiem_mu():
    """Ca mẫu nhóm 1 của DOI_CHIEU.md (db_DB-KS_20260113_0200): Kết quả và Vì sao không còn gọi thí sinh là «bạn»."""
    t = datetime(2026, 1, 13, 2, tzinfo=TZ)
    ll = luan_doan_muc_tu_thoi_diem(t, "DB-KS", vai_chon={"考生": ["时干"]})[1].loi_luan
    assert ll["ket_qua"][0] == "Nghiêng về xấu: con (thí sinh) chắc chắn thi không đỗ."
    ks = [y["loi"] for y in ll["vi_sao"] if y.get("ma", "").startswith("L5D-KS-")]
    assert ks == ["Con (thí sinh) chắc chắn thi không đỗ — theo Thần Kỳ Chi Môn tr. 201."]
    # ca cố ý sai: cùng giờ, không chọn người hỏi (chính thí sinh, can ngày) → câu sách vẫn gọi «bạn»
    mac = luan_doan_muc_tu_thoi_diem(t, "DB-KS")[1].loi_luan
    assert not any("con (thí sinh)" in s.lower() for s in mac["ket_qua"])


@pytest.mark.slow
def test_ks_cha_me_khong_con_ban_o_cau_sach():
    """Quét 360 giờ (bước 2 giờ): cha mẹ hỏi thì không câu sách DB-KS nào (Kết quả, Vì sao) có «bạn»; có gặp đủ cả 3 câu."""
    gap = set()
    for j in range(360):
        t = datetime(2026, 1, 1, tzinfo=TZ) + timedelta(hours=2 * j)
        ll = luan_doan_muc_tu_thoi_diem(t, "DB-KS", vai_chon={"考生": ["时干"]})[1].loi_luan
        for y in ll["vi_sao"]:
            if y.get("ma") in KS_BAN:
                gap.add(y["ma"])
                assert y["loi"].startswith("Con (thí sinh) "), y["loi"]
        kl = ll["ket_qua"][0]
        assert not any(kl.startswith(f"Nghiêng về {h}: bạn") for h in ("tốt", "xấu")), kl
    assert gap == set(KS_BAN)


def test_ks_json_cong_khai():
    """Đầu ra JSON công khai (web Nhật trạch) theo cùng lời."""
    r = X.lap_luan_doan_muc_chuyen_ban_json("2026-01-13T02:00:00+07:00", "DB-KS", vai_chon={"考生": ["时干"]})
    assert r["luan_doan"]["loi_luan"]["ket_qua"][0] == "Nghiêng về xấu: con (thí sinh) chắc chắn thi không đỗ."
    # ca cố ý sai: chính thí sinh hỏi qua JSON (vai_chon can ngày) → không có «con (thí sinh)»
    r2 = X.lap_luan_doan_muc_chuyen_ban_json("2026-01-13T02:00:00+07:00", "DB-KS", vai_chon={"考生": ["日干"]})
    assert "con (thí sinh)" not in r2["luan_doan"]["loi_luan"]["ket_qua"][0]


# ------------------------------------------------------------------ 2. Phi Bàn: thiếu ngày sinh / năm sinh

def test_thu_thieu_sinh_theo_ly_do():
    assert LL.thu_thieu_sinh(f"{THIEU_SINH}: chưa nhập ngày sinh của người trong việc (…)") == {"ngày sinh"}
    assert LL.thu_thieu_sinh(f"{THIEU_SINH}: chưa nhập năm sinh của người trong việc (…)") == {"năm sinh"}
    # vai nhiều yếu tố sinh (DT-CY): lý do gộp nêu cả hai → lấy cả hai, không chỉ lần đầu (Codex vòng 1 VỪA)
    gop = f"{THIEU_SINH}: chưa nhập năm sinh của người trong việc (…); {THIEU_SINH}: chưa nhập ngày sinh của người trong việc (…)"
    assert LL.thu_thieu_sinh(gop) == {"năm sinh", "ngày sinh"}
    # ca cố ý sai: lý do không phải thiếu can sinh → rỗng
    assert LL.thu_thieu_sinh("QU-11 chưa chọn hướng") == set()


def test_vai_nhieu_yeu_to_sinh_thu_du_thieu():
    """Gốc (l5_yeu_to.vi_tri_nhieu, dùng ở l5_quan_he._vt): vai 人 DT-CY = (nguoi:年命, nguoi:日干) chưa nhập gì → lý do nêu cả hai."""
    from kmdg.l5_dung_than import luan_doan_tu_thoi_diem
    ld = luan_doan_tu_thoi_diem(datetime(2026, 1, 3, tzinfo=TZ), "DT-CY")
    ld = ld[1] if isinstance(ld, tuple) else ld
    ly = {c.ma: x for c, x in ld.chua_xet}
    assert set(ly) == {f"DT-CY-0{i}" for i in range(1, 5)}
    for x in ly.values():   # ca cố ý sai «chỉ lấy yếu tố thiếu đầu tiên» → thiếu «ngày sinh» → trượt
        assert LL.thu_thieu_sinh(x) == {"năm sinh", "ngày sinh"}, x


CY_LOI = {"năm sinh và ngày sinh": "Nhập năm sinh và ngày sinh của người trong việc (bạn, hoặc người bệnh, người đi xa… nếu sách "
                                   "xét người đó) để xét điều sách nêu theo năm mệnh / can ngày sinh.",
          "ngày sinh": "Nhập ngày sinh của người trong việc (bạn, hoặc người bệnh, người đi xa… nếu sách xét người đó) để xét điều "
                       "sách nêu theo can ngày sinh.",
          "năm sinh": "Nhập năm sinh của người trong việc (bạn, hoặc người bệnh, người đi xa… nếu sách xét người đó) để xét điều "
                      "sách nêu theo năm mệnh."}


@pytest.mark.parametrize("kw, thieu", [
    ({}, "năm sinh và ngày sinh"),
    ({"nien_menh": "甲子"}, "ngày sinh"),
    ({"ngay_sinh": "1984-03-05"}, "năm sinh"),
    ({"nien_menh": "甲子", "ngay_sinh": "1984-03-05"}, None),
])
def test_cy_bon_to_hop_dau_vao(kw, thieu):
    """DT-CY (vai 人 = năm sinh + ngày sinh, CQ tr.pdf 52) qua JSON công khai: lời xin đúng thứ còn thiếu ở cả 3 chỗ."""
    ll = X.lap_luan_doan_json("2026-01-03T00:00:00+07:00", "DT-CY", **kw)["luan_doan"]["loi_luan"]
    cy = [y["loi"] for y in ll["vi_sao"] if y["loai"] == "thieu" and y["ma"].startswith("DT-CY-")]
    nm = [x["loi"] for x in ll.get("can_nhap_them") or [] if x["khoa"] == "nien_menh"]
    if thieu is None:   # đủ cả hai → hết lời xin
        assert cy == [] and nm == []
        return
    assert len(cy) == 4 and all(f"(cần {thieu} mới xét được)" in s for s in cy), cy
    assert ll["ket_qua"][0] == f"Chưa đủ thông tin để kết luận; hãy nhập {thieu} của người trong việc."
    assert nm == [CY_LOI[thieu]]


def _wv(**kw):
    return X.lap_luan_doan_json("2026-01-03T00:00:00+07:00", "DT-WV", **kw)["luan_doan"]["loi_luan"]


def test_wv_da_nhap_nam_sinh_thieu_ngay_sinh():
    """Ca mẫu nhóm 2 (pb_DT-WV_20260103_0000): năm sinh đã nhập, thiếu ngày sinh → chữ nói «ngày sinh»."""
    ll = _wv(nien_menh="甲子")
    thieu = {y["ma"]: y["loi"] for y in ll["vi_sao"] if y["loai"] == "thieu" and y["ma"] in ("DT-WV-02", "DT-WV-03", "DT-WV-04")}
    assert thieu == {
        "DT-WV-02": "Thăng chức nhờ ý đặc biệt của vua (cần ngày sinh mới xét được) — theo Kỳ Môn Chỉ Quy tr. 34.",
        "DT-WV-03": "Thăng chức nhờ cấp trên tiến cử (cần ngày sinh mới xét được) — theo Kỳ Môn Chỉ Quy tr. 34.",
        "DT-WV-04": "Thăng chức nhờ cơ quan bộ tiến cử (cần ngày sinh mới xét được) — theo Kỳ Môn Chỉ Quy tr. 34.",
    }
    assert ll["ket_qua"][0] == "Chưa đủ thông tin để kết luận; hãy nhập ngày sinh của người trong việc."
    nm = [x["loi"] for x in ll["can_nhap_them"] if x["khoa"] == "nien_menh"]
    assert nm == ["Nhập ngày sinh của người trong việc (bạn, hoặc người bệnh, người đi xa… nếu sách xét người đó) để xét "
                  "điều sách nêu theo can ngày sinh."]
    # ca cố ý sai: không chỗ nào còn xin năm sinh (đã nhập)
    assert not any("năm sinh" in y["loi"] for y in ll["vi_sao"] if y["loai"] == "thieu")
    # ca cố ý sai: đã nhập ngày sinh → ba câu không còn ở dạng chưa xét vì thiếu sinh
    ll2 = _wv(nien_menh="甲子", ngay_sinh="1984-03-05")
    assert not any("cần ngày sinh" in y["loi"] for y in ll2["vi_sao"])
    assert not any(x["khoa"] == "nien_menh" for x in ll2.get("can_nhap_them") or [])


def test_nien_ten_theo_thu_thieu():
    assert LL.ten_thieu_sinh({"ngày sinh"}) == "ngày sinh của người trong việc"
    assert LL.ten_thieu_sinh({"năm sinh"}) == "năm sinh của người trong việc"
    assert LL.ten_thieu_sinh({"năm sinh", "ngày sinh"}) == "năm sinh và ngày sinh của người trong việc"
    # ca cố ý sai: thiếu năm sinh không được nói thành ngày sinh
    assert "ngày sinh" not in LL.ten_thieu_sinh({"năm sinh"})


def test_db_mp_van_noi_nam_sinh():
    """Dương Bàn / Minh Pháp: câu chưa xét loại nien_menh thật sự cần năm sinh (年命) → giữ «cần năm sinh» (mặc định của lõi)."""
    v = LL.VaoLoiLuan(ap=[], chua_xet=[], vai_c=[], cung_vai=None, ten_vai=None, cap_cung=None, giai_cuu=[], the=None,
                      cb=None, dien_cho=None)
    assert v.thieu_cau(SimpleNamespace(ma="X")) == "năm sinh"


# ------------------------------------------------------------------ 3. Tên vai DT-HH 伙 (Thủy Còi quyết 19/12/2026 theo quyền anh Dũng giao)

def test_hh_ten_vai_nguoi_hun_von():
    """«bạn hùn vốn» dễ đọc thành phần của chính người hỏi → «người hùn vốn» (khớp DB-HH «người hùn hạp»)."""
    from kmdg.nhan_cau_bang import TEN_VAI
    assert TEN_VAI[("DT-HH", "伙")] == "người hùn vốn"
    assert not LL.la_ta(TEN_VAI[("DT-HH", "伙")])
    gap = False
    for j in range(24):   # lời luận thật dùng tên mới, không còn tên cũ
        t = (datetime(2026, 1, 1, tzinfo=TZ) + timedelta(hours=2 * j)).isoformat()
        ll = X.lap_luan_doan_json(t, "DT-HH")["luan_doan"]["loi_luan"]
        loi = " ".join(ll["ket_qua"]) + " ".join(y["loi"] for y in ll["vi_sao"])
        assert "bạn hùn vốn" not in loi   # ca cố ý sai: tên cũ còn ở bảng thì trượt
        gap |= "người hùn vốn" in loi
    assert gap
