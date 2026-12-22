# -*- coding: utf-8 -*-
"""Máy kiểm bảng nguyên lý 3 trục (bản thử) — ke-hoach/KE_HOACH_NGUYEN_LY_3_TRUC.md mục 4.

Mỗi phép có một ca cố ý sai phải trượt (CLAUDE.md chung: "Phép kiểm mới phải có một ca cố ý sai").
Ca sai chọn dòng theo khóa (mục, vai), không theo số thứ tự dòng.
"""
import copy
import csv
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cong_cu import lap_nguyen_ly_vai as NL  # noqa: E402

GOC = Path(__file__).resolve().parents[2]


def _doc(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def bang():
    return _doc(NL.TEP)


@pytest.fixture(scope="module")
def ctv():
    return _doc(GOC / "quy-tac" / "cuc_tinh_vai.csv")


def _tim(rows, mm, vai):
    return next(i for i, r in enumerate(rows) if r["ma_muc"] == mm and r["vai"] == vai)


def test_sinh_lai_khop_tep():
    goc = NL.noi_dung()
    assert goc == NL.TEP.read_bytes(), "chạy lại ma-nguon/cong_cu/lap_nguyen_ly_vai.py"
    rows = NL.dong()
    rows[_tim(rows, "DT-QK", "主")]["t3_ben_xet"] = "ben_kia"      # ca cố ý sai: sửa tay một ô
    assert NL.noi_dung(rows) != goc


def test_tep_soat_tay_json(tmp_path):
    """Dữ liệu soát tay ở quy-tac/nguyen_ly_soat_tay.json (bước 2): khóa vai đủ, không thừa; công cụ đọc đúng tệp."""
    import json
    soat, loai = NL.doc_soat()
    assert soat == NL.SOAT and loai == NL.LOAI_PHAN_DUYET
    du = json.loads(NL.TEP_SOAT.read_text(encoding="utf-8"))
    del du["muc"]["PB DT-QK"]["vai"]["主"]["gc"]                       # ca cố ý sai: thiếu một khóa vai
    du["muc"]["PB DT-QK"]["vai"]["客"]["t4"] = "x"                      # thừa khóa
    p = tmp_path / "s.json"
    p.write_text(json.dumps(du, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError):
        NL.doc_soat(p)


def test_khoa_khit_cuc_tinh_vai(bang, ctv):
    assert len(bang) == len(ctv)
    assert NL.kiem_khoa(bang, ctv) == []
    assert NL.kiem_khoa(bang[:-1], ctv)                            # ca cố ý sai: thiếu một vai
    assert any("trùng" in x for x in NL.kiem_khoa(bang + bang[:1], ctv + ctv[:1]))   # khóa trùng


def test_khong_truc_nao_trong(bang):
    assert NL.kiem_trong(bang) == []
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DT-QK", "客")]["t2_chu_khach"] = ""              # xóa một ô
    sai[_tim(sai, "DT-QK", "主")]["t3_ben_xet"] = "tot"             # giá trị ngoài danh mục
    i = _tim(sai, "DT-XH", "文章")
    sai[i]["t2_chu_khach"] = "chu"                                  # chu đi với căn cứ khong_ap_vat
    j = _tim(sai, "DT-TZ", "欠债")
    sai[j]["t2_nguon"] = "CQ tr.pdf 57 「以天乙所落之宫为欠债之人」"     # theo di chuyển mà không ghi quy ước
    loi = NL.kiem_trong(sai)
    assert len(loi) == 4, loi


def test_soat_tay_du_nguon(bang):
    soat = [r for r in bang if r["trang_thai"] == "soat_tay"]
    assert len({(r["he"], r["ma_muc"]) for r in soat}) >= 15
    assert {r["he"] for r in soat} == {"PB", "DB", "MP"}
    assert NL.kiem_soat(bang) == []
    sai = copy.deepcopy(bang)
    i = _tim(sai, "DT-QK", "主")
    sai[i]["t2_chu_khach"] = sai[i]["t2_can_cu"] = "chua_xet"       # soát tay còn chua_xet
    sai[i]["t3_nguon"] = "CQ tr.pdf 51 (không có câu)"               # nguồn thiếu 「」
    k = _tim(sai, "DT-TC", "推荐")
    sai[k]["t3_nguon"] = sai[k]["t1_nguon"]                          # câu định vai ghi như câu phán
    m = _tim(sai, "MP-TZ", "伤门")
    sai[m]["t3_can_cu"] = "cau_phan"                                 # lời người giảng ghi như sách gốc
    n = _tim(sai, "DB-JY", "经纪")
    sai[n]["t1_nguon"] = "CQ tr.pdf 56 [in 41] 「以六合为经纪牙人」"      # Dương Bàn dẫn sách Phi Bàn
    j = _tim(sai, "DB-QB", "情报")                                   # bảng soát tay hết từ lô MP-2: giả lập dòng máy điền
    sai[j]["t3_can_cu"] = "gan_sd1"                                  # lọt dòng máy điền (trục 3 gan_sd1) vào soát tay
    loi = NL.kiem_soat(sai)
    for mau in ("chua_xet", "t3_nguon thiếu", "trùng câu định vai", "người giảng", "phái DB", "gan_sd1"):
        assert any(mau in x for x in loi), mau
    sai2 = copy.deepcopy(bang)
    del sai2[_tim(sai2, "DT-QK", "日干")]                            # mục soát tay thiếu một vai trong bảng → SOAT có vai ma
    assert any("không có vai này" in x for x in NL.kiem_soat(sai2))
    sai2[_tim(sai2, "DT-QK", "时干")]["trang_thai"] = "may_dien"     # mục soát tay mà một vai chưa soát
    assert any("chưa soát" in x for x in NL.kiem_soat(sai2))
    s = NL.SOAT[("DB", "DB-TS")]["日干"]                             # ca cố ý sai: nguồn trục 3 bắt đầu bằng câu định vai, dài hơn
    cu = s["t1n"]                                                    # (lỗi gặp lô DB-3 và DB-4: máy hạ thầm cau_phan)
    try:
        s["t1n"] = s["t3n"].split(" · ")[0]
        assert any("hạ thầm" in x for x in NL.kiem_soat(bang))
    finally:
        s["t1n"] = cu


def test_cau_trich_co_trong_ban_chu(bang):
    vb = NL._van_ban()
    assert set(vb) >= {"CQ", "BTDT", "TKCM", "MP-LD", "MP-TXL"}
    assert NL.kiem_cau_trich(bang, vb) == []
    sai = copy.deepcopy(bang)
    i = _tim(sai, "DT-QK", "主")
    sai[i]["t3_nguon"] = "CQ tr.pdf 51 [in 36] 「天乙所乘之宫来克值符之宫者，必来」"   # ca cố ý sai: bịa câu (生 → 克)
    assert len(NL.kiem_cau_trich(sai, vb)) == 1


def test_cau_chu_khach_tr26_tron_cau(bang):
    """Câu chủ – khách CQ tr.pdf 26 trích đúng nguyên câu chuẩn (bốn cách, không …) ở mọi dòng và ở câu máy điền DN
    (Codex vòng 2 lô 9; Codex vòng 2 việc nhỏ trục phụ, Thủy Còi chọn A 16/12/2026)."""
    assert NL.kiem_cau_chu_khach_tron(bang) == []
    assert NL.DN["PB"]["th"] == f"CQ tr.pdf 26 [in 11] 「{NL.CAU_CHU_KHACH}」"
    assert all("…" not in v for he in NL.DN.values() for v in he.values() if "tr.pdf 26" in v)
    sai = copy.deepcopy(bang)
    i = _tim(sai, "DT-QK", "主")
    # ca cố ý sai 1: trả lại câu lược bằng … như trước khi sửa
    sai[i]["th_nguon"] = "CQ tr.pdf 26 [in 11] 「或以先动为客，后动为主…或以先声为客，后声为主」"
    # ca cố ý sai 2: cắt vế động – tĩnh mà không để dấu …
    j = _tim(sai, "DT-QK", "客")
    sai[j]["th_nguon"] = "CQ tr.pdf 26 [in 11] 「或以先动为客，后动为主。或以先声为客，后声为主；或以天盘为客，地盘为主」"
    # ca cố ý sai 4: cắt vế lên tiếng trước – sau (Codex vòng 2), ghi trang kiểu khác 'tr. pdf'
    h = _tim(sai, "DT-TC", "推荐")
    sai[h]["th_nguon"] = "CQ tr. pdf 26 [in 11] 「或以先动为客，后动为主，或以动者为客，静者为主。或以天盘为客，地盘为主」"
    # ca cố ý sai 5: bỏ vế thiên – địa bàn cuối câu (Codex vòng 2: chưa trọn câu)
    t = _tim(sai, "DT-TC", "求荐")
    sai[t]["th_nguon"] = "CQ tr.pdf 26 [in 11] 「或以先动为客，后动为主，或以动者为客，静者为主。或以先声为客，后声为主」"
    loi = NL.kiem_cau_chu_khach_tron(sai)
    assert len(loi) == 4, loi
    assert any("DT-QK 主" in x and "lược bằng …" in x for x in loi), loi
    for tag in ("DT-QK 客", "DT-TC 推荐", "DT-TC 求荐"):
        assert any(tag in x and "không đúng nguyên câu chuẩn" in x for x in loi), (tag, loi)
    # luồng kiểm chung kiem_soat cũng bắt (cả dòng máy điền): ca cố ý sai 3 ở dòng may_dien
    k = _tim(sai, "DB-QB", "情报")                                   # bảng soát tay hết từ lô MP-2: giả lập dòng máy điền
    sai[k]["trang_thai"] = "may_dien"
    sai[k]["th_nguon"] = "CQ tr.pdf 26 [in 11] 「或以先动为客，后动为主…或以先声为客，后声为主」"
    loi_chung = [x for x in NL.kiem_soat(sai) if "CQ tr.pdf 26" in x]
    assert len(loi_chung) == 5, loi_chung


def test_cau_chung_tr8_chi_khi_cau_rieng_khong_neu_chieu(bang):
    assert NL.kiem_cau_chung_tr8(bang) == []
    ss = bang[_tim(bang, "MP-SS", "年命")]
    qz = bang[_tim(bang, "MP-QZ", "年命")]
    assert NL.kiem_cau_chung_tr8([ss, qz]) == []
    trich_tr8 = re.search(r"MP-LD tr\.pdf 8 \[in 8\] 「[^」]+」", ss["t3_nguon"])
    assert trich_tr8 is not None
    cau_chung = trich_tr8.group()

    sai = copy.deepcopy(bang)
    for muc in ("MP-AJ", "MP-BL"):
        r = sai[_tim(sai, muc, "年命")]
        r["t3_nguon"] = f"{cau_chung} · {r['t3_nguon']}"
    sai[_tim(sai, "MP-SS", "年命")]["t3_nguon"] += " · MP-TXL tr.pdf 57 [in 55] 「以休门宫生扶年命宫为吉」"

    loi = NL.kiem_cau_chung_tr8(sai)
    assert len(loi) == 2, loi
    assert {x.split(": ", 1)[0] for x in loi} == {"MP-AJ 年命", "MP-BL 年命"}, loi
    loi_chung = [x for x in NL.kiem_soat(sai) if "dẫn câu chung MP-LD tr.pdf 8" in x]
    assert loi_chung == loi

    # Câu giả lập để kiểm chữ phồn thể và cụm trung tính trong nguồn XY-H.
    xy_chieu = dict(ss, t3_nguon=f"{cau_chung} · XY-H tr.pdf 19 [in 17] 「死門有氣尅命則應」")
    loi_xy = NL.kiem_cau_chung_tr8([xy_chieu])
    assert len(loi_xy) == 1, loi_xy
    assert "XY-H tr.pdf 19 đã nêu chiều (克命)" in loi_xy[0]
    assert loi_xy[0] in NL.kiem_soat([xy_chieu])

    xy_trung_tinh = dict(ss, t3_nguon=f"{cau_chung} · XY-H tr.pdf 19 [in 17] 「詳其生尅命宮」")
    assert NL.kiem_cau_chung_tr8([xy_trung_tinh]) == []

    # Trang 80 không phải trang 8, còn trích dẫn không ghi trang in vẫn hợp lệ.
    aj = bang[_tim(bang, "MP-AJ", "年命")]
    tr80 = dict(aj, t3_nguon=f"{cau_chung.replace('tr.pdf 8', 'tr.pdf 80')} · {aj['t3_nguon']}")
    assert NL.kiem_cau_chung_tr8([tr80]) == []
    khong_trang_in = dict(aj, t3_nguon=f"{cau_chung.replace(' [in 8]', '')} · {aj['t3_nguon']}")
    assert any("MP-AJ 年命" in x for x in NL.kiem_cau_chung_tr8([khong_trang_in]))


def test_sua_ocr_khong_va_cham():
    """Cặp SUA_OCR của câu khác không làm hỏng câu mà OCR đúng (lỗi va chạm gặp 2 lần phiên 41): khớp theo tổ hợp cặp."""
    cq = NL._van_ban()["CQ"]
    # câu 占病 có 「休、囚」 (OCR đúng) và 「凶星」 (OCR 区星): cặp cũ 「休囚」→「休因」 không được áp cùng
    d = NL._chuan("更遇休、囚，得凶星凶格者，必死")
    assert d not in cq and NL._khop_sua_ocr(d, cq)
    assert not NL._khop_sua_ocr(NL._chuan("更遇休、囚，得吉星凶格者，必死"), cq)          # ca cố ý sai: 凶 → 吉
    # câu 占开店肆 OCR đúng chữ 日干; cặp lô 3 không được đổi sang 日于
    assert NL._khop_sua_ocr(NL._chuan("开门落宫乘凶神凶格，来冲克日干者，更不利"), cq)


def test_the_dung_chi_o_muc_cau_tr55(bang):
    assert NL.kiem_the_dung(bang) == []
    assert any("体" in r["t1_la_ai"] for r in bang if r["ma_muc"] == "DT-QM")
    sai = copy.deepcopy(bang)
    i = _tim(sai, "DT-QK", "主")
    sai[i]["t1_la_ai"] = "bạn (体)"                                  # ca cố ý sai: gọi người hỏi là 体 ở mục khác
    assert NL.kiem_the_dung(sai)
    for tu in ("bạn (用神 = 日干)", "bệnh 身体", "不用兵", "lời 「用生体吉」 trích"):   # từ ghép thường / phần trích: không chặn
        sai[i]["t1_la_ai"] = tu
        assert NL.kiem_the_dung(sai) == [], tu


def test_ngoai_le(bang):
    vb = (GOC / "bao-cao" / "nguyen-ly-3-truc" / "03-ngoai-le.md").read_text(encoding="utf-8")
    assert NL.kiem_ngoai_le(bang, vb) == []
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DT-QK", "客")]["ngoai_le"] = "NL-2;NL-99"         # mã không có mục
    sai[_tim(sai, "DT-XH", "士子")]["ngoai_le"] = "NL-4"              # NL-4 gắn tay vào dòng không lệch
    loi = NL.kiem_ngoai_le(sai, vb)
    assert any("NL-99" in x for x in loi) and any("khi và chỉ khi" in x for x in loi)
    assert any("NL-1 " in x or "'## NL-1'" in x for x in NL.kiem_ngoai_le(bang, vb.replace("## NL-1 ", "## NL-10 ")))


def test_lech_ky_hieu(bang):
    lech = [r for r in bang if NL.la_lech(r)]
    assert lech
    # chính sách CQ đặt Trực Phù = chủ ở 占胜败 (tr.pdf 47 「以值符所落之宫为主」): lệ "Trực Phù = khách" không cố định
    assert any(r["ma_muc"] == "DT-SB" and r["vai"] == "主" for r in lech)
    assert not any(r["t2_can_cu"] == "dong_suy" for r in lech)       # dòng suy không tính là lệch có chữ sách


def _sai_chot_lo4(bang) -> list:
    """Lô 4 (phiên 41) → danh sách chỗ lệch, mỗi dòng ghi nguồn: [anh] = anh Dũng chốt 14/12/2026 bằng ô tích (sau kiểm toán Gemini
    lô 1 + lô 4); [Claude] = Claude quyết theo quy tắc đã duyệt (NL-8 A, NL-9 A), ghi ở bảng "Quyết định của Claude" QUYET_DINH lô 4 —
    đổi được khi soát lại mà không cần hỏi lại anh, nhưng phải sửa cả QUYET_DINH."""
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    chot = [  # (nguồn, mục, vai, cột, giá trị)
        ("anh", "DT-DF", "处", "t3_ben_xet", "ben_kia"), ("anh", "DT-DF", "处", "t2_chu_khach", "chu"),   # chỗ đến xin = người được xin
        ("anh", "DT-DF", "人", "t2_chu_khach", "khach"),
        ("anh", "DT-WK", "红心", "t3_ben_xet", "doi_tuong_cau"),                                         # hồng tâm = thứ cần đạt
        ("anh", "DT-KC", "朱雀", "t3_ben_xet", "ben_kia"),                                               # Chu Tước = quan tiến cử (帘官)
        ("anh", "DT-CY", "官", "t3_ben_xet", "doi_tuong_cau"),                                           # cửa Khai 占差遣 = việc được cử
        ("Claude", "DT-DS", "文章", "t3_ben_xet", "ta"),                                                 # NL-9: bài thi đứng thay người hỏi
    ]
    sai = [f"[{n}] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for n, mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = [("anh", ("DT-TS", "DT-KC", "DT-DS", "DT-WK"), "thanh_su"),    # thi cử = có đỗ không
            ("anh", ("DT-SK",), "loi_hai"),                                # 岁考等第 xếp hạng = lợi hại
            ("Claude", ("DT-JY", "DT-TQ", "DT-DF"), "thanh_su"),           # TQ, DF theo NL-8 A
            ("Claude", ("DT-KD", "DT-MH"), "loi_hai")]
    for n, muc, gt in loai:
        sai += [f"[{n}] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {gt}" for r in bang
                if r["ma_muc"] in muc and r["t3_loai_phan"] != gt]
    return sai


def _sai_chot_lo5(bang) -> list:
    """Lô 5 (phiên 41): [anh] = anh Dũng chốt 14/12/2026 bằng ô tích sau kiểm toán Gemini lô 5; [Claude] = Claude quyết (QUYET_DINH lô 5)."""
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    chot = [
        ("anh", "DT-BW", "逃", "t3_ben_xet", "ben_kia"),                  # người trốn = bên kia (như kẻ trộm)
        ("anh", "DT-BE", "病人", "t2_chu_khach", "sach_khong_dinh"),      # 「以病人日干为主」: 为主 = lấy làm chính
        ("anh", "DT-BE", "病人", "t3_ben_xet", "ta"), ("anh", "DT-BJ", "日干", "t3_ben_xet", "ta"),   # người bệnh = bạn
        ("anh", "DT-NB", "奴", "t3_ben_xet", "doi_tuong_cau"), ("anh", "DT-HF", "人", "t3_ben_xet", "doi_tuong_cau"),   # người cần tìm lại
        ("Claude", "DT-BD", "捕", "t3_ben_xet", "phe_ta"), ("Claude", "DT-BW", "捕", "t3_ben_xet", "phe_ta"),
    ]
    sai = [f"[{n}] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for n, mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DT-BE": "loi_hai", "DT-BJ": "loi_hai", "DT-QI": "thanh_su", "DT-SW": "thanh_su", "DT-BD": "thanh_su", "DT-BW": "thanh_su",
            "DT-NB": "thanh_su", "DT-HF": "thanh_su", "DT-BY": "chua_xet", "DT-HB": "chua_xet", "DT-LX": "chua_xet", "DT-HD": "chua_xet"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    return sai


def test_chot_lo5(bang):
    assert _sai_chot_lo5(bang) == []
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DT-BW", "逃")]["t3_ben_xet"] = "doi_tuong_cau"     # ca cố ý sai: người trốn về "người cần tìm lại"
    sai[_tim(sai, "DT-HB", "病神")]["t3_loai_phan"] = "loi_hai"       # ca cố ý sai: mục mô tả ghi lợi hại
    loi = _sai_chot_lo5(sai)
    assert len(loi) == 2 and loi[0].startswith("[anh]")


def _sai_chot_lo6(bang) -> list:
    """Lô 6 (phiên 41): [anh] = anh Dũng chốt 14/12/2026 bằng ô tích sau kiểm toán Gemini lô 6; [Claude] = Claude quyết (QUYET_DINH lô 6)."""
    sai = []
    kien = ("DT-CS", "DT-GS", "DT-DL", "DT-ZT", "DT-BZ")
    for r in bang:   # [anh] NL-5 Phi Bàn: nguyên đơn / bị đơn sách không định chủ khách; 占问罪轻重 theo cùng cách
        if (r["ma_muc"] in kien and r["vai"] in ("原告", "被告")) or (r["ma_muc"] == "DT-WZ" and r["vai"] in ("罪人", "官")):
            if r["t2_chu_khach"] != "sach_khong_dinh":
                sai.append(f"[anh] {r['ma_muc']} {r['phia']} {r['vai']}: t2 {r['t2_chu_khach']} ≠ sach_khong_dinh")
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    chot = [("anh", "DT-ZC", "状词", "t2_chu_khach", "khach"), ("anh", "DT-ZC", "官", "t2_chu_khach", "chu"),   # vật đứng thay mang cả chủ – khách
            ("anh", "DT-DS", "文章", "t2_chu_khach", "khach"),
            ("Claude", "DT-ZC", "状词", "t3_ben_xet", "ta"), ("Claude", "DT-ZC", "官", "t3_ben_xet", "ben_kia"),
            ("Claude", "DT-WZ", "官", "t3_ben_xet", "ben_kia"), ("Claude", "DT-QJ", "罪人", "t3_ben_xet", "ta")]
    sai += [f"[{n}] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for n, mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DT-CS": "loi_hai", "DT-GS": "loi_hai", "DT-DL": "loi_hai", "DT-BZ": "loi_hai", "DT-QJ": "loi_hai", "DT-WZ": "loi_hai",
            "DT-ZT": "thanh_su", "DT-ZC": "thanh_su", "DT-CX": "thanh_su", "DT-YX": "thanh_su", "DT-XS": "chua_xet"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    for r in bang:   # [Claude] điềm của lô 6 = không xét lợi hại
        if (r["ma_muc"], r["vai"]) in {("DT-GS", "壬"), ("DT-GS", "蛇"), ("DT-GS", "大格"), ("DT-BZ", "庚"), ("DT-CX", "二门"),
                                       ("DT-XS", "景"), ("DT-XS", "朱")} and r["t3_ben_xet"] != "khong_xet":
            sai.append(f"[Claude] {r['ma_muc']} {r['phia']} {r['vai']}: t3 {r['t3_ben_xet']} ≠ khong_xet")
    for r in bang:   # [Claude] quan xét giữa hai bên kiện = trung gian
        if r["ma_muc"] in ("DT-GS", "DT-DL", "DT-ZT") and r["vai"] in ("问官", "官") and r["t3_ben_xet"] != "trung_gian":
            sai.append(f"[Claude] {r['ma_muc']} {r['phia']} {r['vai']}: t3 {r['t3_ben_xet']} ≠ trung_gian")
    return sai


def test_chot_lo6(bang):
    assert _sai_chot_lo6(bang) == []
    sai = copy.deepcopy(bang)
    i = next(i for i, r in enumerate(sai) if r["ma_muc"] == "DT-CS" and r["phia"] == "原告" and r["vai"] == "原告")
    sai[i]["t2_chu_khach"] = "khach"                                  # ca cố ý sai: nguyên đơn = khách (phương án anh không chọn)
    sai[_tim(sai, "DT-ZC", "状词")]["t2_chu_khach"] = "khong_ap"      # ca cố ý sai: vật đứng thay không mang chủ – khách
    loi = _sai_chot_lo6(sai)
    assert len(loi) == 2 and all(x.startswith("[anh]") for x in loi)
    sai2 = copy.deepcopy(bang)
    sai2[_tim(sai2, "DT-WZ", "官")]["t3_ben_xet"] = "ta"               # ca cố ý sai [Claude]: quan định tội về phía ta
    sai2[_tim(sai2, "DT-CX", "二门")]["t3_ben_xet"] = "doi_tuong_cau"  # ca cố ý sai [Claude]: điềm thành thứ cần tốt
    loi2 = _sai_chot_lo6(sai2)
    assert len(loi2) == 2 and all(x.startswith("[Claude]") for x in loi2)


def _sai_chot_lo7(bang) -> list:
    """Lô 7 (phiên 42, CQ tr.pdf 65–68): [anh] = anh Dũng chốt 14/12/2026 bằng ô tích sau kiểm toán Gemini lô 7; [Claude] = Claude quyết
    theo quy tắc đã duyệt (QUYET_DINH lô 7)."""
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    sai = []
    for r in bang:   # [anh] hôn nhân, lấy thiếp: sách không định chủ khách (nhà trai đến hỏi, cô dâu / thiếp về nhà chồng — hai chiều)
        if r["ma_muc"] in ("DT-HN", "DT-NC") and r["vai"] != "媒" and r["t2_chu_khach"] != "sach_khong_dinh":
            sai.append(f"[anh] {r['ma_muc']} {r['vai']}: t2 {r['t2_chu_khach']} ≠ sach_khong_dinh")
    for vai in ("女", "男"):   # [anh] hôn nhân: tách hai phía ở bước 4; bảng tạm giữ bên cần thuận + ghi chú điều anh chốt
        r = [x for x in bang if x["ma_muc"] == "DT-HN" and x["vai"] == vai]
        if [x["t3_ben_xet"] for x in r] != ["ben_kia"] or "tách hai phía" not in r[0]["ghi_chu"]:
            sai.append(f"[anh] DT-HN {vai}: chưa ghi tạm bên kia + việc tách hai phía")
    chot = [
        ("anh", "DT-BN", "杜", "t3_ben_xet", "ta"),                       # đường trốn = phần của bạn (NL-9 mở rộng, như 占出行水陆)
        ("Claude", "DT-BN", "日干", "t3_ben_xet", "ta"),
        ("Claude", "DT-PW", "公文", "t3_ben_xet", "doi_tuong_cau"),       # văn phê = thứ cần nhận (không áp NL-9)
        ("Claude", "DT-PW", "值符", "t3_ben_xet", "ben_kia"),
        ("Claude", "DT-YS", "产母", "t3_ben_xet", "ta"), ("Claude", "DT-YS", "小儿", "t3_ben_xet", "ta"),
        ("Claude", "DT-YS", "地星", "t3_ben_xet", "ta"), ("Claude", "DT-CM", "生时", "t3_ben_xet", "ta"),
        ("Claude", "DT-HN", "媒", "t3_ben_xet", "trung_gian"), ("Claude", "DT-HN", "媒", "t2_chu_khach", "khong_ap"),
        ("Claude", "DT-NC", "夫", "t3_ben_xet", "ta"), ("Claude", "DT-NC", "妻", "t3_ben_xet", "ben_kia"),
        ("Claude", "DT-NC", "妾", "t3_ben_xet", "ben_kia"),
        ("Claude", "DT-TX", "母", "t3_ben_xet", "ta"), ("Claude", "DT-TX", "胎", "t3_ben_xet", "ta"),   # mục mô tả giữ quan hệ người hỏi
        ("Claude", "DT-TX", "产室", "t3_ben_xet", "khong_xet"), ("Claude", "DT-YS", "产室", "t3_ben_xet", "khong_xet"),
        ("Claude", "DT-PW", "值符", "t2_chu_khach", "chu"), ("Claude", "DT-PW", "公文", "t2_chu_khach", "khong_ap"),
        ("anh", "DT-BN", "杜", "t2_chu_khach", "sach_khong_dinh"),       # vật đứng thay mang chủ khách người hỏi (anh chốt lô 6)
    ]
    for mm, vai in (("DT-BN", "日干"), ("DT-YS", "产母"), ("DT-YS", "小儿"), ("DT-YS", "地星"), ("DT-TX", "母"), ("DT-TX", "胎"),
                    ("DT-CM", "生时")):   # [Claude] người hỏi trốn đi / mẹ con: sách không tả ai đến chỗ ai
        if g(mm, vai, "t2_chu_khach") != ["sach_khong_dinh"]:
            sai.append(f"[Claude] {mm} {vai} t2: {g(mm, vai, 't2_chu_khach')} ≠ sach_khong_dinh")
    sai += [f"[{n}] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for n, mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DT-QZ": "loi_hai", "DT-QN": "loi_hai", "DT-HG": "loi_hai", "DT-MM": "loi_hai", "DT-YS": "loi_hai", "DT-CM": "loi_hai",
            "DT-BN": "thanh_su", "DT-HN": "thanh_su", "DT-NC": "thanh_su", "DT-PW": "chua_xet", "DT-TX": "chua_xet"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    for r in bang:   # [Claude] điềm của lô 7 (chim kêu, quái lạ, mộng) = không xét lợi hại, không mang chủ – khách
        if r["ma_muc"] in ("DT-QZ", "DT-QN", "DT-HG", "DT-MM") and (r["t3_ben_xet"], r["t2_chu_khach"]) != ("khong_xet", "khong_ap"):
            sai.append(f"[Claude] {r['ma_muc']} {r['vai']}: (t3, t2) ({r['t3_ben_xet']}, {r['t2_chu_khach']}) ≠ (khong_xet, khong_ap)")
    return sai


def test_chot_lo7(bang):
    assert _sai_chot_lo7(bang) == []
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DT-HN", "男")]["t2_chu_khach"] = "khach"           # ca cố ý sai [anh]: nhà trai đi cầu = khách (phương án anh không chọn)
    sai[_tim(sai, "DT-BN", "杜")]["t3_ben_xet"] = "doi_tuong_cau"     # ca cố ý sai [anh]: đường trốn về "thứ cần được" như máy cũ
    sai[_tim(sai, "DT-HN", "女")]["t3_ben_xet"] = "ta"                # ca cố ý sai [anh]: tự mặc định nhà gái hỏi, không tách phía
    loi = _sai_chot_lo7(sai)
    assert len(loi) == 3 and all(x.startswith("[anh]") for x in loi)
    sai2 = copy.deepcopy(bang)
    sai2[_tim(sai2, "DT-YS", "小儿")]["t3_ben_xet"] = "ben_kia"       # ca cố ý sai [Claude]: đứa bé thành bên kia
    sai2[_tim(sai2, "DT-MM", "蛇门")]["t3_ben_xet"] = "ta"            # ca cố ý sai [Claude]: điềm thành một bên
    sai2[_tim(sai2, "DT-TX", "胎")]["t3_loai_phan"] = "loi_hai"       # ca cố ý sai [Claude]: mục mô tả ghi lợi hại
    loi2 = _sai_chot_lo7(sai2)
    assert len(loi2) == 3 and all(x.startswith("[Claude]") for x in loi2)
    sai3 = copy.deepcopy(bang)   # ca cố ý sai cho phần khóa thêm sau phản biện Sonnet (mỗi đổi phải bị bắt đúng một lần)
    doi = [("DT-NC", "夫", "t3_ben_xet", "ben_kia"), ("DT-NC", "妾", "t3_ben_xet", "ta"), ("DT-TX", "母", "t3_ben_xet", "ben_kia"),
           ("DT-TX", "产室", "t3_ben_xet", "ta"), ("DT-PW", "值符", "t2_chu_khach", "khach"), ("DT-HN", "媒", "t2_chu_khach", "chu"),
           ("DT-CM", "生时", "t2_chu_khach", "chu"), ("DT-BN", "杜", "t2_chu_khach", "khach")]
    for mm, vai, cot, gt in doi:
        sai3[_tim(sai3, mm, vai)][cot] = gt
    loi3 = _sai_chot_lo7(sai3)
    assert len(loi3) == len(doi) and sum(x.startswith("[anh]") for x in loi3) == 1


def _sai_chot_lo8(bang) -> list:
    """Lô 8 (phiên 43, CQ tr.pdf 68–70): [anh] = anh Dũng chốt 14/12/2026 bằng ô tích sau kiểm toán Gemini lô 8; [Claude] = Claude quyết
    theo quy tắc / tiền lệ đã duyệt (QUYET_DINH lô 8)."""
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    chot = [
        # [Claude] tiền lệ: người hỏi / bên kia / thứ cần được / nơi chốn / NL-9
        ("Claude", "DT-MN", "买主", "t3_ben_xet", "ta"), ("Claude", "DT-MN", "奴", "t3_ben_xet", "ben_kia"),
        ("Claude", "DT-MN", "买主", "t2_chu_khach", "sach_khong_dinh"), ("Claude", "DT-MN", "奴", "t2_chu_khach", "sach_khong_dinh"),
        ("Claude", "DT-XP", "室女", "t3_ben_xet", "ta"), ("Claude", "DT-XP", "命", "t3_ben_xet", "ta"),
        ("Claude", "DT-XP", "差官", "t3_ben_xet", "ben_kia"), ("Claude", "DT-XP", "天子", "t3_ben_xet", "ben_kia"),
        ("Claude", "DT-XQ", "岁", "t3_ben_xet", "ben_kia"), ("Claude", "DT-XQ", "命", "t3_ben_xet", "ta"),
        ("Claude", "DT-XQ", "室女", "t3_ben_xet", "ta"), ("Claude", "DT-XQ", "戊", "t3_ben_xet", "doi_tuong_cau"),
        ("Claude", "DT-MF", "买主", "t3_ben_xet", "ta"), ("Claude", "DT-MF", "宅", "t3_ben_xet", "doi_tuong_cau"),
        ("Claude", "DT-MF", "买主", "t2_chu_khach", "sach_khong_dinh"),
        ("Claude", "DT-FM", "生人", "t3_ben_xet", "ta"), ("Claude", "DT-FM", "死者", "t3_ben_xet", "phe_ta"),   # nhà người hỏi = phía mình
        ("Claude", "DT-FM", "死门", "t3_ben_xet", "khong_xet"),                                                 # nơi chốn (như 占迁移 方)
        ("Claude", "DT-KW", "开", "t3_ben_xet", "ta"), ("Claude", "DT-WG", "门", "t3_ben_xet", "ta"),           # NL-9
        ("Claude", "DT-WG", "星", "t3_ben_xet", "ta"), ("Claude", "DT-KW", "开", "t2_chu_khach", "sach_khong_dinh"),
        ("Claude", "DT-LY", "命", "t3_ben_xet", "ta"), ("Claude", "DT-LY", "景", "t3_ben_xet", "doi_tuong_cau"),  # có vai người hỏi: không NL-9
    ]
    chot += [
        ("anh", "DT-MF", "地", "t3_ben_xet", "doi_tuong_cau"), ("anh", "DT-MF", "地", "t2_chu_khach", "khong_ap"),   # cửa Tử = đất
        ("anh", "DT-XQ", "岁", "t2_chu_khach", "sach_khong_dinh"), ("anh", "DT-XQ", "命", "t2_chu_khach", "sach_khong_dinh"),
        ("anh", "DT-XQ", "室女", "t2_chu_khach", "sach_khong_dinh"),   # vua – cô gái trong cung: sách không định chủ khách
    ]
    sai = [f"[{n}] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for n, mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] đổi tên lời thường ngay (cực tính chưa đổi — bước 4)
    ten = {("DT-MF", "地"): "đất", ("DT-YU", "任"): "tuyết, giá lạnh mùa đông", ("DT-YU", "朱地"): "điềm hạn hán",
           ("DT-YW", "朱地"): "điềm hạn hán", ("DT-YU", "白入荧"): "điềm mưa đá", ("DT-YW", "白入荧"): "điềm mưa đá"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    for mm, vai in (("DT-KW", "开"), ("DT-WG", "门"), ("DT-WG", "星")):   # [Claude] NL-9: mục không có vai người hỏi
        if g(mm, vai, "ngoai_le") != ["NL-9"]:
            sai.append(f"[Claude] {mm} {vai}: ngoại lệ {g(mm, vai, 'ngoai_le')} ≠ NL-9")
    loai = {"DT-MN": "loi_hai", "DT-XQ": "loi_hai", "DT-MF": "loi_hai", "DT-FM": "loi_hai", "DT-KW": "loi_hai", "DT-WG": "loi_hai",
            "DT-LY": "loi_hai", "DT-XP": "thanh_su", "DT-HS": "chua_xet", "DT-YU": "chua_xet", "DT-XE": "chua_xet"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    for r in bang:   # [Claude] nước sông, mưa, tuyết, điềm trộm / giao long = không xét lợi hại, không mang chủ – khách
        if (r["ma_muc"] in ("DT-HS", "DT-YU", "DT-XE") or (r["ma_muc"], r["vai"]) == ("DT-MN", "蓬地")) and \
                (r["t3_ben_xet"], r["t2_chu_khach"]) != ("khong_xet", "khong_ap"):
            sai.append(f"[Claude] {r['ma_muc']} {r['vai']}: (t3, t2) ({r['t3_ben_xet']}, {r['t2_chu_khach']}) ≠ (khong_xet, khong_ap)")
    return sai


def test_chot_lo8(bang):
    assert _sai_chot_lo8(bang) == []
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DT-MF", "地")]["t3_ben_xet"] = "ben_kia"           # ca cố ý sai [anh]: cửa Tử = người bán (phương án anh không chọn)
    sai[_tim(sai, "DT-XQ", "室女")]["t2_chu_khach"] = "khach"         # ca cố ý sai [anh]: cô gái vào cung = khách (anh không chọn)
    loi = _sai_chot_lo8(sai)
    assert len(loi) == 2 and all(x.startswith("[anh]") for x in loi)
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DT-YU", "白入荧")]
    try:
        NCB.TEN_VAI[("DT-YU", "白入荧")] = "điềm khô hạn"            # ca cố ý sai [anh]: tên cũ sai câu sách 「主冰雹」
        assert [x for x in _sai_chot_lo8(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DT-YU", "白入荧")] = cu
    sai2 = copy.deepcopy(bang)
    doi = [("DT-MN", "奴", "t3_ben_xet", "doi_tuong_cau"),    # ca cố ý sai [Claude]: người hầu thành "thứ cần được" như hàng hóa
           ("DT-FM", "死者", "t3_ben_xet", "ben_kia"),        # ca cố ý sai [Claude]: tổ tiên thành bên kia như SD-1
           ("DT-KW", "开", "ngoai_le", ""),                   # ca cố ý sai [Claude]: bỏ NL-9
           ("DT-YU", "朱地", "t3_ben_xet", "ben_kia"),        # ca cố ý sai [Claude]: điềm hạn thành một bên
           ("DT-HS", "休", "t3_loai_phan", "loi_hai")]        # ca cố ý sai [Claude]: mục mô tả ghi lợi hại
    for mm, vai, cot, gt in doi:
        sai2[_tim(sai2, mm, vai)][cot] = gt
    loi2 = _sai_chot_lo8(sai2)
    assert len(loi2) == len(doi) and all(x.startswith("[Claude]") for x in loi2)


def _sai_chot_lo9(bang) -> list:
    """Lô 9 (phiên 45, CQ tr.pdf 71–73): [Claude] = Claude quyết theo tiền lệ đã duyệt (QUYET_DINH lô 9; lô 5 anh chốt: kẻ trốn có
    người đuổi đối đầu = bên kia, người đi lạc / bỏ trốn không có người đuổi = người cần tìm lại)."""
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    chot = [
        ("DT-BT", "癸", "t3_ben_xet", "ben_kia"), ("DT-BT", "时", "t3_ben_xet", "ta"), ("DT-BT", "时地", "t3_ben_xet", "ta"),
        ("DT-BT", "癸", "t2_chu_khach", "chu"), ("DT-BT", "时", "t2_chu_khach", "khach"),        # người đuổi đến chỗ kẻ trốn (「追赶」)
        ("DT-BT", "门", "t3_ben_xet", "khong_xet"),                                              # trạng thái cung, như 合星 占走失
        ("DT-ZB", "人", "t3_ben_xet", "doi_tuong_cau"), ("DT-ZB", "日干", "t3_ben_xet", "doi_tuong_cau"),
        ("DT-ZN", "奴", "t3_ben_xet", "doi_tuong_cau"), ("DT-ZQ", "人", "t3_ben_xet", "doi_tuong_cau"),
        ("DT-ZB", "人", "t2_chu_khach", "sach_khong_dinh"), ("DT-ZN", "奴", "t2_chu_khach", "sach_khong_dinh"),
        ("DT-ZQ", "人", "t2_chu_khach", "sach_khong_dinh"),
        ("DT-ZM", "畜", "t3_ben_xet", "doi_tuong_cau"), ("DT-ZM", "船", "t3_ben_xet", "doi_tuong_cau"),
        ("DT-NY", "死", "t3_ben_xet", "doi_tuong_cau"), ("DT-NY", "元地", "t3_ben_xet", "ben_kia"),
        ("DT-ZM", "景", "t3_ben_xet", "khong_xet"), ("DT-NY", "朱", "t3_ben_xet", "khong_xet"),
    ]
    chot += [(mm, v, "t3_ben_xet", "ben_kia") for mm, vs in (("DT-ZB", ("勾", "勾地")), ("DT-ZN", ("勾",)),
                                                             ("DT-ZQ", ("勾", "元", "勾地", "元地"))) for v in vs]   # kẻ dụ dỗ
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DT-BT": "thanh_su", "DT-ZB": "thanh_su", "DT-ZN": "thanh_su", "DT-ZQ": "thanh_su", "DT-ZM": "thanh_su", "DT-NY": "thanh_su",
            "DT-FQ": "chua_xet", "DT-YW": "chua_xet", "DT-JQ": "chua_xet", "DT-GQ": "chua_xet"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    for r in bang:   # [Claude] mục mô tả (được mùa, mưa, tạnh) = không xét lợi hại, không mang chủ – khách
        if r["ma_muc"] in ("DT-FQ", "DT-YW", "DT-JQ", "DT-GQ") and (r["t3_ben_xet"], r["t2_chu_khach"]) != ("khong_xet", "khong_ap"):
            sai.append(f"[Claude] {r['ma_muc']} {r['vai']}: (t3, t2) ({r['t3_ben_xet']}, {r['t2_chu_khach']}) ≠ (khong_xet, khong_ap)")
    # Codex vòng 1 lô 9 (cùng Gemini V6): điềm chỉ có một câu vừa gọi tên vừa phán → trục 3 căn cứ cau_phan (cả 占雨 lô 8)
    for mm, vs in (("DT-YW", ("蛇地", "虎狂", "龙逃", "白入荧", "蛇矫")), ("DT-YU", ("虎狂", "龙逃", "白入荧", "荧入白"))):
        sai += [f"[Claude] {mm} {v} t3_can_cu: {g(mm, v, 't3_can_cu')} ≠ cau_phan" for v in vs if g(mm, v, "t3_can_cu") != ["cau_phan"]]
    # phản biện Codex lô 8 (nhẹ): DT-FM cửa Tử trích trọn câu mở đầu mục
    if not all("「凡坟墓之地，死者居之吉则招福，凶则招祸」" in x for x in g("DT-FM", "死门", "t1_nguon")):
        sai.append("[Claude] DT-FM 死门 t1_nguon: câu 「凡坟墓之地…」 chưa trọn")
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] đổi 7 tên lời thường lệch câu sách (anh Dũng chốt 15/12/2026, phương án A qua Orca)
    ten = {("DT-YW", "蛇矫"): "điềm cầu vồng", ("DT-YW", "蛇地"): "sấm sét lạ", ("DT-YW", "虎狂"): "điềm gió lớn, không mưa",
           ("DT-YW", "壬"): "long thần, chủ mưa", ("DT-YW", "蓬"): "thần nước", ("DT-GQ", "景"): "mưa lúc có lúc không",
           ("DT-BT", "门"): "cửa nơi kẻ trốn"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_lo9(bang):
    assert _sai_chot_lo9(bang) == []
    sai = copy.deepcopy(bang)
    doi = [("DT-BT", "癸", "t3_ben_xet", "doi_tuong_cau"),   # ca cố ý sai: kẻ trốn có người đuổi thành "người cần tìm lại"
           ("DT-ZN", "奴", "t3_ben_xet", "ben_kia"),         # ca cố ý sai: người hầu bỏ trốn (không người đuổi) thành bên kia như SD-1
           ("DT-ZQ", "元地", "t3_ben_xet", "khong_xet"),     # ca cố ý sai: kẻ dụ dỗ thành điềm
           ("DT-YW", "蛇矫", "t3_ben_xet", "ben_kia"),       # ca cố ý sai: điềm cầu vồng thành một bên
           ("DT-ZM", "畜", "t3_loai_phan", "loi_hai"),       # ca cố ý sai: tìm gia súc ghi lợi hại
           ("DT-YU", "白入荧", "t3_can_cu", "chi_cau_dinh_vai")]   # ca cố ý sai: câu phán duy nhất ghi là chỉ câu định vai
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_lo9(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi)
    sai2 = copy.deepcopy(bang)
    sai2[_tim(sai2, "DT-FM", "死门")]["t1_nguon"] = "CQ tr.pdf 69 [in 54] 「凡坟墓之地，死者居之」"   # ca cố ý sai: câu cắt cụt như cũ
    assert len(_sai_chot_lo9(sai2)) == 1
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DT-YW", "蛇矫")]
    try:
        NCB.TEN_VAI[("DT-YW", "蛇矫")] = "điềm mưa giông"            # ca cố ý sai [anh]: tên cũ sai câu sách 「蛇夭矫虹霓见」
        assert [x for x in _sai_chot_lo9(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DT-YW", "蛇矫")] = cu


def _sai_chot_lo10(bang) -> list:
    """Lô 10 (phiên 46, CQ tr.pdf 73–75): [Claude] = Claude quyết theo tiền lệ đã duyệt (QUYET_DINH lô 10; 占失物 / 占何人盗 /
    占捕盗贼 lô 5; vai đứng thay người hỏi mang chủ – khách của người hỏi, anh chốt lô 6; NL-8 A)."""
    def g(mm, vai, cot):
        return [r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai]
    chot = [
        ("DT-SF", "主", "t3_ben_xet", "ta"), ("DT-SF", "物", "t3_ben_xet", "doi_tuong_cau"),
        ("DT-HW", "盗", "t3_ben_xet", "ben_kia"), ("DT-CF", "盗", "t3_ben_xet", "ben_kia"),
        ("DT-BH", "方", "t3_ben_xet", "khong_xet"), ("DT-BH", "方", "t3_can_cu", "chi_cau_dinh_vai"),
        ("DT-YB", "伤", "t3_ben_xet", "doi_tuong_cau"), ("DT-YB", "杜", "t3_ben_xet", "doi_tuong_cau"), ("DT-YB", "日干", "t3_ben_xet", "ta"),
        ("DT-DM", "冲", "t3_ben_xet", "doi_tuong_cau"), ("DT-DM", "日干", "t3_ben_xet", "ta"),
        ("DT-DU", "时", "t3_ben_xet", "ta"), ("DT-DU", "时", "t2_chu_khach", "khach"),       # can giờ đứng thay người đi đường
        ("DT-SU", "时", "t3_ben_xet", "ta"), ("DT-SU", "时", "t2_chu_khach", "khach"),       # can giờ bị sao dữ khắc = người trọ
        ("DT-QD", "死", "t3_ben_xet", "doi_tuong_cau"), ("DT-QD", "日干", "t3_ben_xet", "ta"),
    ]
    chot += [("DT-BH", v, c, gt) for v in ("贼", "贼二") for c, gt in (("t3_ben_xet", "ben_kia"), ("t2_chu_khach", "chu"))]
    chot += [("DT-BH", v, c, gt) for v in ("捕", "捕二") for c, gt in (("t3_ben_xet", "phe_ta"), ("t2_chu_khach", "khach"))]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DT-SF": "thanh_su", "DT-BH": "thanh_su", "DT-DM": "thanh_su", "DT-QD": "thanh_su", "DT-YB": "loi_hai", "DT-DU": "loi_hai",
            "DT-SU": "loi_hai", "DT-HW": "chua_xet", "DT-CF": "chua_xet"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-8" for r in bang
            if r["ma_muc"] in ("DT-DM", "DT-QD") and "NL-8" not in r["ngoai_le"].split(";")]   # được không kèm tốt / xấu
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-9" for r in bang     # Gemini lô 10: can giờ đứng thay người hỏi,
            if r["ma_muc"] in ("DT-DU", "DT-SU") and r["vai"] == "时"   # bước 3–4 A6 thêm vai sao dữ (bên gây hại, không NL-9)
            and "NL-9" not in r["ngoai_le"].split(";")]   # như 占行船 景 lô 3
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] tên lời thường (Thủy Còi quyết theo quyền anh Dũng giao 16/12/2026, tiền lệ lô 9)
    ten = {("DT-SU", "时"): "bạn (người nghỉ trọ)", ("DT-DU", "时"): "đường đi"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_lo10(bang):
    assert _sai_chot_lo10(bang) == []
    sai = copy.deepcopy(bang)
    doi = [("DT-BH", "捕", "t3_ben_xet", "ta"),              # ca cố ý sai: người được sai đi bắt thành chính người hỏi như SD-1
           ("DT-SU", "时", "t3_ben_xet", "ben_kia"),         # ca cố ý sai: can giờ đọc là quán trọ (bên kia) như máy điền cũ
           ("DT-DU", "时", "t3_ben_xet", "doi_tuong_cau"),   # ca cố ý sai: đường đi thành thứ cần được như SD-1
           ("DT-HW", "盗", "t3_loai_phan", "thanh_su"),      # ca cố ý sai: mục mô tả ghi thành sự
           ("DT-QD", "死", "ngoai_le", ""),                  # ca cố ý sai: được đất kèm tốt / xấu mà bỏ NL-8
           ("DT-SU", "时", "ngoai_le", "")]                  # ca cố ý sai: can giờ đứng thay người hỏi mà bỏ NL-9
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_lo10(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DT-SU", "时")]
    try:
        NCB.TEN_VAI[("DT-SU", "时")] = "quán trọ"                     # ca cố ý sai [anh]: tên cũ lệch câu sách 「恶星克时干…主侵害」
        assert [x for x in _sai_chot_lo10(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DT-SU", "时")] = cu


def _sai_chot_lo11(bang) -> list:
    """Lô 11 (phiên 47, CQ tr.pdf 46–47 việc binh quyển 6, tr.pdf 184–215 武侯玄机赋 + 八门 / 九星主事): [Claude] = Claude quyết theo
    tiền lệ đã duyệt (QUYET_DINH lô 11; NL-8 A, NL-9 A; nơi chốn như 占迁移, anh chốt phiên 40; điềm như 占雨)."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("DT-TJ", "武士", "t3_ben_xet", "ta"), ("DT-TJ", "武士", "t2_chu_khach", "khach"), ("DT-TJ", "主帅", "t3_ben_xet", "ben_kia"),
        ("DT-GO", "攻", "t3_ben_xet", "ta"), ("DT-GO", "守", "t3_ben_xet", "ben_kia"), ("DT-GO", "地禽", "t3_ben_xet", "ben_kia"),
        ("DT-SC", "守", "t3_ben_xet", "ta"), ("DT-SC", "攻", "t3_ben_xet", "ben_kia"),
        ("DT-LJ", "主", "t3_ben_xet", "ta"), ("DT-LJ", "客", "t3_ben_xet", "ben_kia"),
        ("DT-ZL", "庚", "t3_ben_xet", "ben_kia"), ("DT-ZL", "白入荧", "t3_ben_xet", "khong_xet"),
        ("DT-SB", "日干", "t2_chu_khach", "chu"), ("DT-SB", "景惊", "t3_ben_xet", "khong_xet"),
        ("DT-XB", "将", "t3_ben_xet", "ta"), ("DT-ZJ", "将", "t3_ben_xet", "phe_ta"), ("DT-KJ", "将", "t3_ben_xet", "ben_kia"),
        ("DT-XB", "将", "t2_chu_khach", "sach_khong_dinh"), ("DT-ZJ", "将", "t2_chu_khach", "chu"), ("DT-KJ", "将", "t2_chu_khach", "khach"),
        ("DT-BU", "将", "t3_ben_xet", "ta"), ("DT-BU", "将", "t2_chu_khach", "khach"), ("DT-TT", "将", "t3_ben_xet", "khong_xet"),
        ("DT-VC", "符", "t3_ben_xet", "ta"), ("DT-VB", "本宫", "t3_ben_xet", "khong_xet"),
        ("DT-VS", "值符", "t3_ben_xet", "khong_xet"), ("DT-VS", "九天", "t3_ben_xet", "khong_xet"), ("DT-VS", "生门", "t3_ben_xet", "khong_xet"),
        ("DT-YQ", "门", "t3_ben_xet", "khong_xet"), ("DT-YQ", "星", "t3_ben_xet", "khong_xet"), ("DT-YQ", "本宫", "t3_ben_xet", "khong_xet"),
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    # 占胜败: hai bên theo phía người hỏi chọn (phía chủ → chủ là ta, khách là bên kia; phía khách ngược lại)
    # can ngày thuộc phía chủ (「又日干加庚主胜」, sửa theo kiểm toán Gemini lô 11)
    sb = {(r["phia"], r["vai"]): r["t3_ben_xet"] for r in bang if r["ma_muc"] == "DT-SB" and r["vai"] in ("主", "客", "日干")}
    if sb != {("主", "主"): "ta", ("主", "客"): "ben_kia", ("客", "主"): "ben_kia", ("客", "客"): "ta",
              ("主", "日干"): "ta", ("客", "日干"): "ben_kia"}:
        sai.append(f"[Claude] DT-SB 主 / 客 theo phía: {sb}")
    loai = {"DT-TJ": "thanh_su", "DT-GO": "thanh_su", "DT-SC": "thanh_su", "DT-LJ": "thanh_su", "DT-ZL": "thanh_su", "DT-ZF": "thanh_su",
            "DT-SB": "loi_hai", "DT-XB": "loi_hai", "DT-ZJ": "loi_hai", "DT-KJ": "loi_hai", "DT-BU": "thanh_su", "DT-TT": "chua_xet",
            "DT-VC": "loi_hai", "DT-VS": "loi_hai", "DT-VB": "loi_hai", "DT-YQ": "loi_hai", "DT-ZK": "loi_hai"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-8" for r in bang
            if r["ma_muc"] in ("DT-ZL", "DT-ZF") and "NL-8" not in r["ngoai_le"].split(";")]   # đến / đi hay không kèm thắng bại
    sai += [f"[Claude] {mm} {v}: thiếu NL-9" for mm, v in (("DT-XB", "将"), ("DT-XB", "使"), ("DT-BU", "将"), ("DT-BU", "使"))
            if "NL-9" not in bang[_tim(bang, mm, v)]["ngoai_le"].split(";")]   # mục không có vai người hỏi
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] tên lời thường (Thủy Còi quyết theo quyền anh Dũng giao 16/12/2026, tiền lệ lô 9–10)
    ten = {("DT-SB", "日干"): "bên chủ (can ngày)", ("DT-GO", "地禽"): "tướng giữ thành"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_lo11(bang):
    assert _sai_chot_lo11(bang) == []
    assert not [r for r in bang if r["he"] == "PB" and r["trang_thai"] != "soat_tay"]   # Phi Bàn soát tay hết
    sai = copy.deepcopy(bang)
    doi = [("DT-KJ", "将", "t3_ben_xet", "ta"),              # ca cố ý sai: tướng địch thành người hỏi như SD-1
           ("DT-VS", "生门", "t3_ben_xet", "doi_tuong_cau"),  # ca cố ý sai: đất đóng quân thành thứ cần được như SD-1
           ("DT-XB", "使", "ngoai_le", ""),                   # ca cố ý sai: bỏ NL-9
           ("DT-TT", "将", "t3_loai_phan", "loi_hai"),        # ca cố ý sai: mục thời tiết ghi lợi hại
           ("DT-ZF", "-", "ngoai_le", "")]                   # ca cố ý sai: giặc đến không kèm hại mà bỏ NL-8
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_lo11(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    sai2 = copy.deepcopy(bang)
    sai2[next(i for i, r in enumerate(sai2) if r["ma_muc"] == "DT-SB" and r["phia"] == "客" and r["vai"] == "客")]["t3_ben_xet"] = "ben_kia"
    assert len(_sai_chot_lo11(sai2)) == 1                   # ca cố ý sai: phía khách mà bên khách không là ta
    sai3 = copy.deepcopy(bang)
    sai3[next(i for i, r in enumerate(sai3) if r["ma_muc"] == "DT-SB" and r["phia"] == "客" and r["vai"] == "日干")]["t3_ben_xet"] = "ta"
    assert len(_sai_chot_lo11(sai3)) == 1                   # ca cố ý sai: can ngày là ta cả khi người hỏi chọn phía khách (bản trước kiểm toán)
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DT-SB", "日干")]
    try:
        NCB.TEN_VAI[("DT-SB", "日干")] = "bạn"                       # ca cố ý sai [anh]: tên cũ lệch câu 「又日干加庚主胜」
        assert [x for x in _sai_chot_lo11(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DT-SB", "日干")] = cu


DB1 = ("DB-JB", "DB-HN", "DB-HT", "DB-KS", "DB-WS", "DB-FD", "DB-TW", "DB-GZ", "DB-TY")


def _sai_chot_db1(bang) -> list:
    """Lô DB-1 (phiên 48, Dương Bàn TKCM tr.pdf 186–234: bệnh, hôn nhân, thai sản, thi văn / võ, học đạo, học võ, việc làm, xuất ngũ):
    [Claude] = Claude quyết theo tiền lệ Phi Bàn đã duyệt (QUYET_DINH lô DB-1; NL-8 A; người bệnh / mẹ con là ta, anh chốt lô 5;
    hôn nhân tạm bên kia, anh chốt phiên 42; vật không đứng thay người hỏi khi mục có vai người hỏi)."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("DB-JB", "病", "t3_ben_xet", "ben_kia"), ("DB-JB", "医", "t3_ben_xet", "phe_ta"), ("DB-JB", "本人", "t3_ben_xet", "ta"),
        ("DB-HN", "女", "t3_ben_xet", "ben_kia"), ("DB-HN", "男", "t3_ben_xet", "ben_kia"), ("DB-HN", "媒", "t3_ben_xet", "trung_gian"),
        ("DB-HN", "女", "t2_chu_khach", "sach_khong_dinh"),
        ("DB-HT", "产室", "t3_ben_xet", "khong_xet"), ("DB-HT", "产母", "t3_ben_xet", "ta"), ("DB-HT", "胎儿", "t3_ben_xet", "ta"),
        ("DB-KS", "考生", "t2_chu_khach", "khach"), ("DB-KS", "主考", "t2_chu_khach", "chu"), ("DB-KS", "学校", "t3_ben_xet", "ben_kia"),
        ("DB-KS", "文章", "t3_ben_xet", "doi_tuong_cau"), ("DB-WS", "考生", "t3_ben_xet", "ta"),
        ("DB-WS", "靶", "t3_ben_xet", "doi_tuong_cau"), ("DB-WS", "箭", "t3_ben_xet", "doi_tuong_cau"),   # [anh] 占武科举 PB phiên 41
        ("DB-WS", "年命", "t2_chu_khach", "khach"), ("DB-KS", "学校", "t2_chu_khach", "sach_khong_dinh"),   # sau kiểm toán Gemini
        ("DB-KS", "副考", "t3_can_cu", "sach_khong_phan"), ("DB-HN", "年命", "t3_ben_xet", "ta"),
        ("DB-FD", "访道", "t2_chu_khach", "khach"), ("DB-FD", "传道", "t2_chu_khach", "chu"), ("DB-FD", "访道", "t3_ben_xet", "ta"),
        ("DB-TW", "武士", "t2_chu_khach", "khach"), ("DB-TW", "武师", "t2_chu_khach", "chu"), ("DB-TW", "武师", "t3_ben_xet", "ben_kia"),
        ("DB-GZ", "本人", "t2_chu_khach", "sach_khong_dinh"), ("DB-GZ", "上司", "t3_ben_xet", "ben_kia"),
        ("DB-GZ", "职门", "t3_ben_xet", "doi_tuong_cau"),
        ("DB-TY", "官长", "t3_ben_xet", "ben_kia"), ("DB-TY", "退役", "t3_ben_xet", "ta"),
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DB-JB": "loi_hai", "DB-HN": "thanh_su", "DB-HT": "loi_hai", "DB-KS": "thanh_su", "DB-WS": "thanh_su", "DB-FD": "thanh_su",
            "DB-TW": "thanh_su", "DB-GZ": "thanh_su", "DB-TY": "thanh_su"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-8" for r in bang
            if r["ma_muc"] in ("DB-HN", "DB-GZ", "DB-TY") and "NL-8" not in r["ngoai_le"].split(";")]   # thành không + tốt xấu
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] tên lời thường (Thủy Còi quyết A theo quyền anh Dũng giao 16/12/2026, tiền lệ lô 9–11)
    ten = {("DB-HT", "时星"): "đứa con (sao trên can giờ)", ("DB-HT", "胎门"): "thai nhi (theo cửa)"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_db1(bang):
    assert _sai_chot_db1(bang) == []
    assert not [r for r in bang if r["ma_muc"] in DB1 and r["trang_thai"] != "soat_tay"]   # lô DB-1 soát tay hết (46 dòng)
    assert len([r for r in bang if r["ma_muc"] in DB1]) == 46
    sai = copy.deepcopy(bang)
    doi = [("DB-KS", "学校", "t3_ben_xet", "doi_tuong_cau"),   # ca cố ý sai: trường như vật cần được (SD-1) dù sách xét như một bên
           ("DB-TY", "官长", "t3_ben_xet", "khong_xet"),       # ca cố ý sai: cấp trên không xét như SD-1
           ("DB-FD", "访道", "t2_chu_khach", "sach_khong_dinh"),  # ca cố ý sai: bỏ 「入山访道」 (người học đến thầy)
           ("DB-HT", "产母", "t3_loai_phan", "thanh_su"),      # ca cố ý sai: mục thai sản ghi thành sự
           ("DB-GZ", "上司", "ngoai_le", ""),                  # ca cố ý sai: bỏ NL-8
           ("DB-WS", "靶", "t3_ben_xet", "ben_kia")]           # ca cố ý sai: hồng tâm như bên kia (bản trước kiểm toán, trái điều anh chốt)
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_db1(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DB-HT", "时星")]
    try:
        NCB.TEN_VAI[("DB-HT", "时星")] = "vận của đứa con"           # ca cố ý sai [anh]: tên cũ lệch câu 「…主子死母腹内」
        assert [x for x in _sai_chot_db1(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DB-HT", "时星")] = cu


DB2 = ("DB-QT", "DB-TZ", "DB-MH", "DB-MM", "DB-FC", "DB-KD", "DB-HH", "DB-DK", "DB-FK")


def _sai_chot_db2(bang) -> list:
    """Lô DB-2 (phiên 48, Dương Bàn TKCM tr.pdf 251–254 chương 经营求财: cầu tài chung, đầu tư, mua hàng, bán hàng, nhà đất, mở cửa hàng,
    hùn hạp, vay, cho vay): [Claude] = Claude quyết theo tiền lệ Phi Bàn đã duyệt (QUYET_DINH lô DB-2; 占求财 / 占贸易 / 占买货 / 占脱货 /
    占合伙 / 占借贷; NL-8 A)."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("DB-QT", "资本", "t3_ben_xet", "ta"), ("DB-QT", "利息", "t3_ben_xet", "doi_tuong_cau"), ("DB-QT", "财星", "t3_ben_xet", "khong_xet"),
        ("DB-QT", "同行", "t3_ben_xet", "ben_kia"), ("DB-TZ", "资本", "t3_ben_xet", "ta"), ("DB-MH", "货物", "t3_ben_xet", "doi_tuong_cau"),
        ("DB-MM", "卖方", "t3_ben_xet", "ta"), ("DB-MM", "买方", "t3_ben_xet", "ben_kia"),
        ("DB-FC", "买卖人", "t3_ben_xet", "ta"), ("DB-FC", "房屋", "t3_ben_xet", "doi_tuong_cau"),
        ("DB-KD", "店", "t3_ben_xet", "doi_tuong_cau"), ("DB-KD", "顾客", "t3_ben_xet", "doi_tuong_cau"),   # sau kiểm toán Gemini
        ("DB-HH", "伙", "t3_ben_xet", "ben_kia"), ("DB-HH", "天干", "t3_ben_xet", "ben_kia"), ("DB-HH", "天干", "dc_theo_ky_hieu", "khach"),
        ("DB-DK", "银行", "t3_ben_xet", "ben_kia"), ("DB-DK", "银行", "t2_chu_khach", "chu"), ("DB-DK", "借贷", "t2_chu_khach", "khach"),
        ("DB-FK", "放贷", "t3_ben_xet", "ta"), ("DB-FK", "借贷", "t3_ben_xet", "ben_kia"), ("DB-FK", "借贷", "t2_chu_khach", "sach_khong_dinh"),   # sau kiểm toán Gemini
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DB-QT": "thanh_su", "DB-TZ": "loi_hai", "DB-MH": "loi_hai", "DB-MM": "thanh_su", "DB-FC": "loi_hai", "DB-KD": "loi_hai",
            "DB-HH": "loi_hai", "DB-DK": "thanh_su", "DB-FK": "loi_hai"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-8" for r in bang
            if r["ma_muc"] in ("DB-QT", "DB-MM", "DB-DK") and "NL-8" not in r["ngoai_le"].split(";")]
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] tên lời thường (Thủy Còi quyết A theo quyền anh Dũng giao 16/12/2026)
    ten = {("DB-FC", "买卖人"): "bạn (người mua / bán nhà)", ("DB-FC", "时干"): "căn nhà / mảnh đất (theo can giờ)",
           ("DB-MM", "卖方"): "bạn (bên bán)", ("DB-QT", "同行"): "đối thủ cùng nghề"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_db2(bang):
    assert _sai_chot_db2(bang) == []
    assert not [r for r in bang if r["ma_muc"] in DB2 and r["trang_thai"] != "soat_tay"]   # lô DB-2 soát tay hết (49 dòng)
    assert len([r for r in bang if r["ma_muc"] in DB2]) == 51   # 49 + 2 vai DB-DK cách thứ hai (bước 3–4 A7)
    sai = copy.deepcopy(bang)
    doi = [("DB-FC", "买卖人", "t3_ben_xet", "ben_kia"),     # ca cố ý sai: Trực phù như đối tác (SD-1) dù sách gọi là người mua / bán nhà
           ("DB-HH", "伙", "t3_ben_xet", "khong_xet"),        # ca cố ý sai: người hùn như SD-1 (trung)
           ("DB-DK", "银行", "t3_ben_xet", "doi_tuong_cau"),  # ca cố ý sai: người cho vay như thứ cần được (SD-1)
           ("DB-TZ", "资本", "t3_loai_phan", "thanh_su"),     # ca cố ý sai: đầu tư ghi thành sự
           ("DB-QT", "开门", "ngoai_le", ""),                 # ca cố ý sai: bỏ NL-8
           ("DB-KD", "顾客", "t3_ben_xet", "ben_kia")]         # ca cố ý sai: khách hàng như bên kia (bản trước kiểm toán)
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_db2(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DB-FC", "时干")]
    try:
        NCB.TEN_VAI[("DB-FC", "时干")] = "việc mua bán"            # ca cố ý sai [anh]: tên cũ lệch câu 「以时干为房屋或地皮」
        assert [x for x in _sai_chot_db2(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DB-FC", "时干")] = cu


DB3 = ("DB-CX", "DB-XR", "DB-XS", "DB-SW", "DB-XA")


def _sai_chot_db3(bang) -> list:
    """Lô DB-3 (phiên 49, Dương Bàn TKCM tr.pdf 291–342: xuất hành, người đi xa, người đi lạc, mất đồ, vụ án hình sự): [Claude] = Claude
    quyết theo tiền lệ Phi Bàn đã duyệt (QUYET_DINH lô DB-3; 出行 DT-CH, 占行人 DT-GK, 占走失 DT-ZS / DT-ZB, 占失物 DT-SW, 占捕盗 DT-BH;
    đồ dùng của người đi = thứ cần tốt như 占武科举)."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("DB-CX", "本人", "t3_ben_xet", "ta"), ("DB-CX", "本人", "t2_chu_khach", "sach_khong_dinh"),
        ("DB-CX", "车", "t3_ben_xet", "doi_tuong_cau"), ("DB-CX", "船", "t3_ben_xet", "doi_tuong_cau"), ("DB-CX", "车", "ngoai_le", ""),   # không NL-9: mục có vai riêng cho người đi
        ("DB-XR", "行人", "t2_chu_khach", "khach"), ("DB-XR", "行人", "t3_ben_xet", "ben_kia"), ("DB-XR", "庚", "t3_ben_xet", "khong_xet"),
        ("DB-XS", "用神", "t3_ben_xet", "doi_tuong_cau"), ("DB-XS", "时干", "t3_ben_xet", "doi_tuong_cau"),
        ("DB-XS", "用神", "t2_chu_khach", "sach_khong_dinh"), ("DB-XS", "六合", "t3_ben_xet", "khong_xet"),
        ("DB-SW", "失主", "t3_ben_xet", "ta"), ("DB-SW", "钱物", "t3_ben_xet", "doi_tuong_cau"), ("DB-SW", "玄武", "t3_ben_xet", "ben_kia"),
        ("DB-XA", "罪犯", "t2_chu_khach", "chu"), ("DB-XA", "罪犯", "t3_ben_xet", "ben_kia"),
        ("DB-XA", "白虎", "t2_chu_khach", "khach"), ("DB-XA", "白虎", "t3_ben_xet", "phe_ta"), ("DB-XA", "伤门", "t3_ben_xet", "phe_ta"),
        ("DB-XA", "景门", "t3_ben_xet", "khong_xet"),
        ("DB-XA", "壬", "t3_ben_xet", "khong_xet"), ("DB-XA", "壬", "t3_can_cu", "cau_phan"),   # sau kiểm toán Gemini: cách cục, không phải người
        ("DB-CX", "开门", "t3_ben_xet", "khong_xet"),   # sau kiểm toán Gemini: giờ xuất phát (can địa bàn cung cửa Khai)
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"DB-CX": "loi_hai", "DB-XR": "thanh_su", "DB-XS": "thanh_su", "DB-SW": "thanh_su", "DB-XA": "thanh_su"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-8" for r in bang
            if r["ma_muc"] in ("DB-XR", "DB-XS") and "NL-8" not in r["ngoai_le"].split(";")]
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] tên lời thường (Thủy Còi quyết A theo quyền anh Dũng giao 16/12/2026)
    ten = {("DB-CX", "开门"): "giờ xuất phát (can địa bàn ở cung cửa Khai)", ("DB-XA", "壬"): "dấu hiệu tự thú, tự kiện",
           ("DB-XS", "时干"): "con cái đi lạc (theo can giờ)", ("DB-XS", "年干"): "người già đi lạc (theo can năm)",
           ("DB-XS", "月干"): "người cùng lứa đi lạc (theo can tháng)",
           ("DB-XR", "行人星"): "người đi xa (theo sao đại diện)"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_db3(bang):
    assert _sai_chot_db3(bang) == []
    assert not [r for r in bang if r["ma_muc"] in DB3 and r["trang_thai"] != "soat_tay"]   # lô DB-3 soát tay hết (42 dòng)
    assert len([r for r in bang if r["ma_muc"] in DB3]) == 42
    sai = copy.deepcopy(bang)
    doi = [("DB-XS", "时干", "t3_ben_xet", "khong_xet"),    # ca cố ý sai: can giờ như «việc tìm kiếm» dù sách gọi là con cái đi lạc
           ("DB-XA", "白虎", "t3_ben_xet", "ta"),           # ca cố ý sai: người phá án như chính người hỏi (SD-1)
           ("DB-XR", "行人", "t2_chu_khach", "sach_khong_dinh"),   # ca cố ý sai: bỏ «người đi xa về» là khách
           ("DB-CX", "本人", "t3_loai_phan", "thanh_su"),   # ca cố ý sai: xuất hành ghi thành sự
           ("DB-XS", "六合", "ngoai_le", ""),               # ca cố ý sai: bỏ NL-8
           ("DB-XA", "壬", "t3_ben_xet", "ben_kia")]         # ca cố ý sai: Nhâm như kẻ phạm tội (bản trước kiểm toán)
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_db3(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DB-XS", "年干")]
    try:
        NCB.TEN_VAI[("DB-XS", "年干")] = "bậc trên giúp đỡ"            # ca cố ý sai [anh]: tên cũ lệch câu 「问测老年人走失以年干为用神」
        assert [x for x in _sai_chot_db3(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DB-XS", "年干")] = cu


DB4 = ("DB-TJ", "DB-JS", "DB-QB", "DB-ZB", "DB-PQ", "DB-DR", "DB-GC", "DB-SC", "DB-TS", "DB-HS", "DB-DL", "DB-YZ")


def _sai_chot_db4(bang) -> list:
    """Lô DB-4 (phiên 50, Dương Bàn TKCM tr.pdf 370–400: thi đấu, chiến sự, tin quân sự, kế hoạch tác chiến, giặc đến, đánh / giữ thành,
    thời tiết, nước sông, nhà ở, mộ phần): [Claude] = Claude quyết theo tiền lệ Phi Bàn đã duyệt (QUYET_DINH lô DB-4; 占胜败 DT-SB,
    占信息虚实 DT-XS, 占贼来去 DT-ZL, 占攻城 DT-GO, 占守城 DT-SC, 占雨 DT-YU, 占河水 DT-HS, 占买田宅 DT-MF, 占坟墓 DT-FM)."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("DB-TJ", "主队", "t2_chu_khach", "chu"), ("DB-TJ", "客队", "t2_chu_khach", "khach"), ("DB-TJ", "裁判", "t3_ben_xet", "trung_gian"),
        ("DB-TJ", "器械", "t3_ben_xet", "khong_xet"),
        ("DB-JS", "主", "t2_chu_khach", "chu"), ("DB-JS", "客", "t2_chu_khach", "khach"), ("DB-JS", "景门", "t3_ben_xet", "khong_xet"),
        ("DB-JS", "我方", "t3_ben_xet", "ta"), ("DB-JS", "敌方", "t3_ben_xet", "ben_kia"),
        ("DB-QB", "情报", "t3_ben_xet", "khong_xet"),
        ("DB-ZB", "官长", "t3_ben_xet", "ta"), ("DB-ZB", "上级", "t3_ben_xet", "phe_ta"), ("DB-PQ", "年命", "t3_ben_xet", "phe_ta"),   # bước 4 (3h): 年命 sang mục «phái ai đi»
        ("DB-PQ", "官长", "t3_ben_xet", "khong_xet"),
        ("DB-DR", "敌", "t2_chu_khach", "khach"), ("DB-DR", "敌", "t3_ben_xet", "ben_kia"), ("DB-DR", "敌", "ngoai_le", "NL-8"),
        ("DB-GC", "攻", "t3_ben_xet", "ta"), ("DB-GC", "攻", "t2_chu_khach", "khach"), ("DB-GC", "守营", "t3_ben_xet", "ben_kia"),
        ("DB-SC", "守", "t3_ben_xet", "ta"), ("DB-SC", "守", "t2_chu_khach", "chu"), ("DB-SC", "蓬", "t3_ben_xet", "ben_kia"),
        ("DB-TS", "蓬", "t3_ben_xet", "khong_xet"), ("DB-HS", "休门", "t3_ben_xet", "khong_xet"),
        ("DB-DL", "人", "t3_ben_xet", "ta"), ("DB-DL", "住宅", "t3_ben_xet", "doi_tuong_cau"), ("DB-DL", "地皮", "t3_ben_xet", "doi_tuong_cau"),
        ("DB-YZ", "墓", "t3_ben_xet", "khong_xet"),
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    phia = {("DB-TJ", "主队", "主队"): "ta", ("DB-TJ", "主队", "客队"): "ben_kia", ("DB-TJ", "客队", "客队"): "ta",
            ("DB-TJ", "客队", "主队"): "ben_kia", ("DB-TJ", "主队", "金牌地"): "doi_tuong_cau", ("DB-TJ", "主队", "金牌天"): "ben_kia",
            ("DB-TJ", "客队", "金牌天"): "doi_tuong_cau", ("DB-TJ", "客队", "金牌地"): "ben_kia",
            ("DB-JS", "主", "主"): "ta", ("DB-JS", "主", "客"): "ben_kia", ("DB-JS", "客", "客"): "ta", ("DB-JS", "客", "主"): "ben_kia"}
    sai += [f"[Claude] {r['ma_muc']} phía {r['phia']} {r['vai']}: {r['t3_ben_xet']} ≠ {phia[(r['ma_muc'], r['phia'], r['vai'])]}"
            for r in bang if (r["ma_muc"], r["phia"], r["vai"]) in phia and r["t3_ben_xet"] != phia[(r["ma_muc"], r["phia"], r["vai"])]]
    loai = {"DB-TJ": "loi_hai", "DB-JS": "loi_hai", "DB-QB": "chua_xet", "DB-ZB": "loi_hai", "DB-PQ": "chua_xet", "DB-DR": "thanh_su", "DB-GC": "thanh_su",
            "DB-SC": "thanh_su", "DB-TS": "chua_xet", "DB-HS": "chua_xet", "DB-DL": "loi_hai", "DB-YZ": "loi_hai"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    from kmdg.nhan_cau_bang import TEN_VAI   # [anh] tên lời thường (Thủy Còi quyết A theo quyền anh Dũng giao 16/12/2026)
    ten = {("DB-JS", "景门"): "thế phá trận", ("DB-JS", "惊门"): "thế dẹp loạn", ("DB-GC", "守营"): "tướng giữ thành"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_db4(bang):
    assert _sai_chot_db4(bang) == []
    assert not [r for r in bang if r["ma_muc"] in DB4 and r["trang_thai"] != "soat_tay"]   # lô DB-4 soát tay hết (55 dòng)
    assert len([r for r in bang if r["ma_muc"] in DB4]) == 60   # 55 dòng lô DB-4 + 官长 mục «phái ai đi» + 4 dòng chỉ ở bảng vai (DB-YZ 2, DB-JS 2 phía), bước 4
    assert not [r for r in bang if r["ma_muc"] == "DB-ZB" and r["vai"] == "年命"]   # câu chọn người không còn ở kế hoạch tác chiến
    assert not [r for r in bang if r["he"] == "DB" and r["trang_thai"] != "soat_tay"]   # Dương Bàn soát tay hết sau lô DB-4
    sai = copy.deepcopy(bang)
    doi = [("DB-TJ", "裁判", "t3_ben_xet", "ben_kia"),        # ca cố ý sai: trọng tài như đội bên kia
           ("DB-PQ", "年命", "t3_ben_xet", "ta"),             # ca cố ý sai: tướng được phái như chính người hỏi (SD-1)
           ("DB-DR", "敌", "t2_chu_khach", "sach_khong_dinh"),   # ca cố ý sai: bỏ «giặc đến» là khách
           ("DB-QB", "情报", "t3_loai_phan", "thanh_su"),      # ca cố ý sai: tin tức ghi thành sự
           ("DB-YZ", "墓", "t3_ben_xet", "doi_tuong_cau")]     # ca cố ý sai: ngôi mộ như thứ cần đạt (trái tiền lệ 占坟墓)
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_db4(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    sai = copy.deepcopy(bang)
    i = next(i for i, r in enumerate(sai) if (r["ma_muc"], r["phia"], r["vai"]) == ("DB-TJ", "客队", "金牌天"))
    sai[i]["t3_ben_xet"] = "ben_kia"                         # ca cố ý sai: giải vàng phía đội mình như bên kia
    assert len(_sai_chot_db4(sai)) == 1
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("DB-JS", "景门")]
    try:
        NCB.TEN_VAI[("DB-JS", "景门")] = "thế lợi mưu lược"     # ca cố ý sai [anh]: tên cũ lệch câu 「景门宜破阵」
        assert [x for x in _sai_chot_db4(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("DB-JS", "景门")] = cu


MP1 = ("MP-QC", "MP-HS", "MP-GM", "MP-BN", "MP-XW", "MP-JZ", "MP-TW", "MP-SS", "MP-HY", "MP-BL", "MP-WS", "MP-BB")


def _sai_chot_mp1(bang) -> list:
    """Lô MP-1 (phiên 51, Minh Pháp MP-LD tr.pdf 11: cầu tài, giá cả, công danh, bắt người, tìm đồ, nhà cửa, người bỏ đi, qua sông,
    hôn nhân, lánh nạn, văn thư tin tức, bệnh): [Claude] = Claude quyết theo tiền lệ đã duyệt (QUYET_DINH lô MP-1; 占求财 DT-QC,
    占捕逃亡 DT-BW, 讨债 MP-TZ, 占走失 DT-ZS, 占婚姻 DT-HN, 占远信 DT-YX, 占病 DT-BE); [anh] = tên lời thường Thủy Còi quyết A."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("MP-QC", "生门", "t3_ben_xet", "doi_tuong_cau"), ("MP-QC", "年命", "t3_ben_xet", "ta"), ("MP-HS", "生门", "t3_ben_xet", "khong_xet"),
        ("MP-GM", "开门", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-BN", "伤门", "t3_ben_xet", "ta"), ("MP-BN", "伤门", "t2_chu_khach", "khach"), ("MP-BN", "六合", "t2_chu_khach", "chu"),
        ("MP-BN", "六合", "t3_ben_xet", "ben_kia"), ("MP-XW", "伤门", "t3_ben_xet", "ben_kia"), ("MP-XW", "年命", "t3_ben_xet", "ta"),
        ("MP-JZ", "值使 (太乙)", "t3_ben_xet", "doi_tuong_cau"), ("MP-TW", "六合", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-TW", "太阴 (nữ)", "t3_ben_xet", "doi_tuong_cau"), ("MP-SS", "休门", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-HY", "休门", "t3_ben_xet", "doi_tuong_cau"), ("MP-HY", "男家 (值符)", "t3_ben_xet", "ben_kia"),
        ("MP-HY", "女家 (地乙)", "t3_ben_xet", "ben_kia"), ("MP-HY", "媒 (六合)", "t3_ben_xet", "trung_gian"),
        ("MP-BL", "杜门", "t3_ben_xet", "doi_tuong_cau"), ("MP-WS", "景门", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-WS", "朱雀", "t3_ben_xet", "doi_tuong_cau"), ("MP-BB", "天芮", "t3_ben_xet", "ben_kia"), ("MP-BB", "年命", "t3_ben_xet", "ta"),
        ("MP-BB", "生门", "t3_ben_xet", "khong_xet"), ("MP-BB", "死门", "t3_ben_xet", "khong_xet"),
        ("MP-HY", "媒 (六合)", "t2_chu_khach", "khong_ap"),   # sau kiểm toán Gemini: người mai mối là người thứ ba
        ("MP-HY", "休门", "t3_can_cu", "sach_khong_phan"),   # sau kiểm toán Gemini: không dùng câu chung tr.pdf 8 cho hôn nhân
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    loai = {"MP-QC": "thanh_su", "MP-HS": "chua_xet", "MP-GM": "thanh_su", "MP-BN": "thanh_su", "MP-XW": "thanh_su", "MP-JZ": "loi_hai",
            "MP-TW": "thanh_su", "MP-SS": "loi_hai", "MP-HY": "thanh_su", "MP-BL": "loi_hai", "MP-WS": "thanh_su", "MP-BB": "loi_hai"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: thiếu NL-8" for r in bang
            if r["ma_muc"] in ("MP-TW", "MP-HY", "MP-WS", "MP-QC", "MP-GM") and "NL-8" not in r["ngoai_le"].split(";")]
    from kmdg.nhan_cau_bang import TEN_VAI
    ten = {("MP-WS", "景门"): "văn thư, tin tức", ("MP-WS", "朱雀"): "văn thư, tin tức (xem kèm)"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    # năm sinh Minh Pháp không là vai riêng trong lời web (engine viết «年命» trong câu), tên chỉ ở bảng vai cuc_tinh_vai.csv
    with open(NL.GOC / "quy-tac" / "cuc_tinh_vai.csv", encoding="utf-8") as f:
        tv = {r["ten_vai"] for r in csv.DictReader(f) if (r["ma_muc"], r["vai"]) == ("MP-BB", "年命")}
    sai += [f"[anh] tên bảng vai (MP-BB, 年命): {tv} ≠ người bệnh (năm sinh)" for _ in [0] if tv != {"người bệnh (năm sinh)"}]
    return sai


def test_chot_mp1(bang):
    assert _sai_chot_mp1(bang) == []
    assert not [r for r in bang if r["ma_muc"] in MP1 and r["trang_thai"] != "soat_tay"]   # lô MP-1 soát tay hết (27 dòng)
    assert len([r for r in bang if r["ma_muc"] in MP1]) == 27
    sai = copy.deepcopy(bang)
    doi = [("MP-QC", "生门", "t3_ben_xet", "ben_kia"),        # ca cố ý sai: nguồn tiền như bên kia (SD-1)
           ("MP-BN", "伤门", "t3_ben_xet", "phe_ta"),         # ca cố ý sai: người truy bắt không đứng thay người hỏi (trái MP-TZ)
           ("MP-BN", "六合", "t2_chu_khach", "khach"),        # ca cố ý sai: kẻ trốn là khách theo người giảng
           ("MP-HS", "生门", "t3_loai_phan", "loi_hai"),      # ca cố ý sai: giá cả ghi lợi hại
           ("MP-HY", "媒 (六合)", "ngoai_le", ""),            # ca cố ý sai: bỏ NL-8
           ("MP-BB", "生门", "t3_ben_xet", "phe_ta")]          # ca cố ý sai: cửa Sinh như thuốc (SD-1)
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_mp1(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("MP-WS", "朱雀")]
    try:
        NCB.TEN_VAI[("MP-WS", "朱雀")] = "tin tức"                    # ca cố ý sai [anh]: tên cũ chia cung tin / cung giấy tờ
        assert [x for x in _sai_chot_mp1(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("MP-WS", "朱雀")] = cu


MP2 = ("MP-KS", "MP-AJ", "MP-QZ", "MP-QM", "MP-LT", "MP-PF", "MP-JY", "MP-MS", "MP-BY", "MP-WQ", "MP-TH", "MP-QT", "MP-DF", "MP-GC",
       "MP-ZZ", "MP-GY", "XY-LY", "XY-GS", "XY-HN", "XY-ZT")


def _sai_chot_mp2(bang) -> list:
    """Lô MP-2 (phiên 51, Minh Pháp MP-LD tr.pdf 12–13 + Xu Yếu XY-H tr.pdf 19–20, 35–38): [Claude] = Claude quyết theo tiền lệ đã
    duyệt (QUYET_DINH lô MP-2); [anh] = tên lời thường Thủy Còi quyết A theo quyền anh Dũng giao (msg_d02addb0e7b2)."""
    def g(mm, vai, cot):
        return sorted({r[cot] for r in bang if r["ma_muc"] == mm and r["vai"] == vai})
    chot = [
        ("MP-KS", "惊门", "t3_ben_xet", "trung_gian"),   # anh Dũng chốt 16/12/2026 «giữ cách đọc mới» (cùng 白虎 doi_tuong_cau)
        ("MP-AJ", "中五宫", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-QZ", "朱雀", "t3_ben_xet", "khong_xet"), ("MP-QM", "天禽", "t3_ben_xet", "khong_xet"),
        ("MP-LT", "白虎", "t3_ben_xet", "doi_tuong_cau"), ("MP-LT", "玄武", "t3_ben_xet", "ben_kia"), ("MP-PF", "天辅", "t3_ben_xet", "khong_xet"),
        ("MP-JY", "卖家 (主, 地乙)", "t2_chu_khach", "chu"), ("MP-JY", "买家 (客, 天乙)", "t2_chu_khach", "khach"),
        ("MP-JY", "中人 (太乙)", "t3_ben_xet", "trung_gian"), ("MP-MS", "时干", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-BY", "壬", "t3_ben_xet", "khong_xet"), ("MP-WQ", "丙", "t3_ben_xet", "khong_xet"), ("MP-TH", "天任", "t3_ben_xet", "doi_tuong_cau"),
        ("MP-TH", "太岁", "t3_ben_xet", "khong_xet"), ("MP-QT", "玄武", "t3_ben_xet", "ben_kia"), ("MP-DF", "天盘庚", "t2_chu_khach", "khach"),
        ("MP-DF", "天盘丙", "t3_ben_xet", "phe_ta"), ("MP-GC", "开门", "t3_ben_xet", "ta"), ("MP-GC", "开门", "ngoai_le", "NL-9"),
        ("MP-ZZ", "天禽 (主帅 ta)", "t3_ben_xet", "ta"), ("MP-ZZ", "丙 (大将 ta)", "t3_ben_xet", "phe_ta"),
        ("MP-ZZ", "庚 (大将 địch)", "t3_ben_xet", "ben_kia"), ("MP-GY", "太岁", "t3_ben_xet", "doi_tuong_cau"),
        ("XY-LY", "时干", "t3_ben_xet", "khong_xet"), ("XY-GS", "天芮", "t3_ben_xet", "phe_ta"), ("XY-GS", "生门", "t3_ben_xet", "phe_ta"),
        ("XY-HN", "六合 (đi xa)", "t2_chu_khach", "khach"), ("XY-HN", "天乙 (đi gần)", "t2_chu_khach", "khach"),
        ("XY-ZT", "六合", "t3_ben_xet", "doi_tuong_cau"),
        # sau kiểm toán Gemini lô MP-2: ý người đến hỏi không phải bên di chuyển; người / việc / vật thứ ba = khong_ap
        ("XY-LY", "时干", "t2_chu_khach", "khong_ap"), ("MP-KS", "惊门", "t2_chu_khach", "khong_ap"),
        ("MP-JY", "中人 (太乙)", "t2_chu_khach", "khong_ap"), ("XY-ZT", "六合", "t2_chu_khach", "khong_ap"),
        # bước 4 (anh Dũng chọn A tách Đằng Xà 16/12/2026): ma quỷ = câu mô tả (旺動螣蛇破祟魔), thầy cúng như thầy thuốc
        ("XY-GS", "螣蛇", "t3_ben_xet", "khong_xet"), ("XY-GS", "螣蛇 (thầy cúng)", "t3_ben_xet", "phe_ta"),
    ]
    sai = [f"[Claude] {mm} {vai} {cot}: {g(mm, vai, cot)} ≠ {gt}" for mm, vai, cot, gt in chot if g(mm, vai, cot) != [gt]]
    phia = {("MP-JY", "卖家 (主, 地乙)", "卖家 (主, 地乙)"): "ta", ("MP-JY", "卖家 (主, 地乙)", "买家 (客, 天乙)"): "ben_kia",
            ("MP-JY", "买家 (客, 天乙)", "买家 (客, 天乙)"): "ta", ("MP-JY", "买家 (客, 天乙)", "卖家 (主, 地乙)"): "ben_kia"}
    sai += [f"[Claude] {r['ma_muc']} phía {r['phia']} {r['vai']}: {r['t3_ben_xet']} ≠ {phia[(r['ma_muc'], r['phia'], r['vai'])]}"
            for r in bang if (r["ma_muc"], r["phia"], r["vai"]) in phia and r["t3_ben_xet"] != phia[(r["ma_muc"], r["phia"], r["vai"])]]
    loai = {"MP-KS": "loi_hai", "MP-AJ": "loi_hai", "MP-QZ": "loi_hai", "MP-QM": "loi_hai", "MP-LT": "loi_hai", "MP-PF": "chua_xet",
            "MP-JY": "thanh_su", "MP-MS": "thanh_su", "MP-BY": "chua_xet", "MP-WQ": "chua_xet", "MP-TH": "loi_hai", "MP-QT": "thanh_su",
            "MP-DF": "thanh_su", "MP-GC": "thanh_su", "MP-ZZ": "loi_hai", "MP-GY": "loi_hai", "XY-LY": "chua_xet", "XY-GS": "loi_hai",
            "XY-HN": "chua_xet", "XY-ZT": "thanh_su"}
    sai += [f"[Claude] {r['ma_muc']} {r['vai']}: loại {r['t3_loai_phan']} ≠ {loai[r['ma_muc']]}" for r in bang
            if r["ma_muc"] in loai and r["t3_loai_phan"] != loai[r["ma_muc"]]]
    from kmdg.nhan_cau_bang import TEN_VAI
    ten = {("MP-GC", "开门"): "việc đánh thành của bạn", ("MP-KS", "惊门"): "người phân xử tranh chấp",
           ("MP-BY", "壬"): "dấu hiệu mưa", ("MP-BY", "癸"): "dấu hiệu mưa", ("MP-WQ", "丙"): "dấu hiệu nắng", ("MP-WQ", "丁"): "dấu hiệu nắng",
           ("MP-LT", "白虎"): "đường đi", ("XY-GS", "螣蛇"): "ma quỷ quấy nhiễu",   # hai tên sau Gemini (msg_41c20ad75c59)
           ("XY-GS", "螣蛇 (thầy cúng)"): "thầy cúng"}   # bước 4: tách vai thầy cúng, trả tên (anh Dũng chọn A 16/12/2026)
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    return sai


def test_chot_mp2(bang):
    assert _sai_chot_mp2(bang) == []
    assert not [r for r in bang if r["ma_muc"] in MP2 and r["trang_thai"] != "soat_tay"]   # lô MP-2 soát tay hết (47 dòng)
    assert len([r for r in bang if r["ma_muc"] in MP2]) == 57   # 47 dòng lô MP-2 + vai thầy cúng tách + 9 dòng chỉ ở bảng vai (MP-MS 3, MP-GY 4, XY-HN 1, XY-ZT 1), bước 4
    assert not [r for r in bang if r["trang_thai"] != "soat_tay"]   # Minh Pháp soát tay hết sau lô MP-2 — cả bảng soát tay
    sai = copy.deepcopy(bang)
    doi = [("MP-KS", "惊门", "t3_ben_xet", "ben_kia"),          # ca cố ý sai: người phân xử như vụ tranh chấp (SD-1)
           ("MP-MS", "时干", "t3_ben_xet", "ben_kia"),          # ca cố ý sai: việc mưu tính như bên kia (ta khắc là 「人逆天」)
           ("MP-GC", "开门", "ngoai_le", ""),                    # ca cố ý sai: bỏ NL-9
           ("MP-BY", "天蓬", "t3_loai_phan", "loi_hai"),         # ca cố ý sai: mưa ghi lợi hại
           ("XY-HN", "天乙 (đi gần)", "t2_chu_khach", "sach_khong_dinh"),   # ca cố ý sai: bỏ «người đi về» là khách
           ("MP-LT", "白虎", "t3_ben_xet", "ben_kia")]          # ca cố ý sai: Bạch Hổ như hiểm họa (bản trước Gemini)
    for mm, vai, cot, gt in doi:
        sai[_tim(sai, mm, vai)][cot] = gt
    loi = _sai_chot_mp2(sai)
    assert len(loi) == len(doi) and all(x.startswith("[Claude]") for x in loi), loi
    # câu Xu Yếu (XY-H) được đối với bản chữ từ lô MP-2: ca cố ý sai — chữ không có trong sách phải bị bắt
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "XY-ZT", "六合")]["t3_nguon"] = "XY-H tr.pdf 38 [in 61] 「占走失，則以開馬，死牛，兼之太陰而決」"
    assert any("XY-ZT" in x and "XY-H" in x for x in NL.kiem_cau_trich(sai, NL._van_ban()))
    import kmdg.nhan_cau_bang as NCB
    cu = NCB.TEN_VAI[("MP-BY", "壬")]
    try:
        NCB.TEN_VAI[("MP-BY", "壬")] = "khí nước mưa lớn"          # ca cố ý sai [anh]: tên cũ chia mưa lớn / nhỏ (sách Dương Bàn)
        assert [x for x in _sai_chot_mp2(bang) if x.startswith("[anh] tên")] != []
    finally:
        NCB.TEN_VAI[("MP-BY", "壬")] = cu


def test_kmdg_khong_doc_bang_nguyen_ly():
    """Bảng nguyên lý chưa nối vào lời luận (kế hoạch: chưa đổi cách luận tới bước 4). Anh Dũng chốt lô 6–7 (sách không định chủ khách,
    hôn nhân tách phía) dựa trên điều này: mã engine không được đọc bảng nguyên lý trước khi anh duyệt bước 4."""
    goc = Path(NL.__file__).resolve().parents[1] / "kmdg"
    doc = [p.name for p in goc.rglob("*.py") if re.search(r"nguyen_ly_(vai|soat_tay)", p.read_text(encoding="utf-8"))]
    assert doc == []
    assert re.search(r"nguyen_ly_(vai|soat_tay)", "pd.read_csv('quy-tac/nguyen_ly_vai.csv')")   # ca cố ý sai: mẫu này phải bị bắt


def test_ten_loi_thuong_anh_chot_lo4():
    """Anh Dũng chốt 14/12/2026 phiên 41: đổi tên lời thường Chu Tước 占科举 và cửa Khai 占差遣 (cực tính chưa đổi — bước 4)."""
    from kmdg.nhan_cau_bang import TEN_VAI
    assert TEN_VAI[("DT-KC", "朱雀")] == "quan tiến cử bài" and TEN_VAI[("DT-CY", "官")] == "việc được cử"


def test_loai_cau_phan(bang):
    """NL-2 A (anh Dũng duyệt 11/12/2026): 请客 (4 vai) và Minh Pháp 来人 (2 vai) là câu phán THÀNH SỰ; mục khác định khi soát
    (bước 2, khóa loai_phan trong quy-tac/nguyen_ly_soat_tay.json)."""
    assert NL.kiem_loai_phan(bang) == []
    ts = {(r["ma_muc"], r["vai"]) for r in bang if r["t3_loai_phan"] == "thanh_su"}
    assert {(r["ma_muc"], r["vai"]) for r in bang if r["ma_muc"] in ("DT-QK", "MP-LR")} <= ts
    assert ts == {(r["ma_muc"], r["vai"]) for r in bang if NL.LOAI_PHAN_DUYET.get((r["he"], r["ma_muc"])) == "thanh_su"}
    assert all(r["trang_thai"] == "soat_tay" for r in bang if r["t3_loai_phan"] != "chua_xet")   # chỉ mục đã soát mới có loại
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DT-QK", "主")]["t3_loai_phan"] = "loi_hai"         # ca cố ý sai: mục đã duyệt ghi sai loại
    sai[_tim(sai, "DT-XH", "士子")]["t3_loai_phan"] = "thanh_su"      # máy tự gán loại cho mục chưa duyệt
    loi = NL.kiem_loai_phan(sai)
    assert any("mục đã duyệt" in x for x in loi) and any("không có trong LOAI_PHAN_DUYET" in x for x in loi)
    assert any("NL-2" in x for x in loi)                             # 主 của 请客 gắn NL-2
    # DT-JD bỏ khỏi NL-8: anh Dũng chốt 12/12/2026 sau kiểm toán Gemini lô 2 — 占降调 là lợi hại (thống nhất 占大计)
    # lô 3 (phiên 40): 占求财 lẫn được / không với 「反遭是非」 → thành sự theo NL-8 A
    # lô 4 (phiên 41): 脱货求财 (bán được / nhanh chậm + lãi lỗ), 打抽丰 (như 干谒), 殿试 (đỗ + 「且遭罪戾」) → thành sự theo NL-8 A
    assert {r["ma_muc"] for r in bang if "NL-8" in r["ngoai_le"]} == {"DT-YG", "DT-GY", "DT-MG", "DT-SG", "DT-CY", "DT-TY",
                                                                      "DT-QC", "DT-TQ", "DT-DF", "DT-DS",
                                                                      "DT-YX", "DT-ZC",   # lô 6: tin xa (có tin + lành dữ), đơn kiện (准 + 罪责)
                                                                      "DT-BN", "DT-HN", "DT-NC",   # lô 7: thoát được không / thành không + lành dữ
                                                                      "DT-DM", "DT-QD",   # lô 10: được ngựa / được đất không + tốt xấu
                                                                      "DT-ZL", "DT-ZF",   # lô 11: giặc đến / đi hay không + thắng bại, hại
                                                                      "DB-HN", "DB-GZ", "DB-TY",   # lô DB-1: thành không / được việc / được thôi + tốt xấu
                                                                      "DB-QT", "DB-MM", "DB-DK",   # lô DB-2: được tiền / bán được / vay được + lỗ, thị phi
                                                                      "DB-XR", "DB-XS",   # lô DB-3: về / tìm được không + ở ngoài lành dữ, an nguy
                                                                      "DB-DR",   # lô DB-4: giặc đến / đi không + đại chiến (như 占贼来去 DT-ZL)
                                                                      "MP-TW", "MP-HY", "MP-WS",   # lô MP-1: tìm + an nguy / thành + tốt dở / tin đến + tốt dở
                                                                      "MP-QC", "MP-GM"}   # lô MP-1 sau Gemini: được / không + tốt xấu (như DT-QC)
    assert {r["t3_loai_phan"] for r in bang if r["ma_muc"] in ("DT-QY", "DT-CH", "DT-SL", "DT-MY", "DT-HH", "DT-CZ", "DT-JA", "DT-WA",
                                                               "DT-XW")} == {"loi_hai"}
    assert {r["t3_loai_phan"] for r in bang if r["ma_muc"] in ("DT-GK", "DT-QC")} == {"thanh_su"}
    assert bang[_tim(bang, "DT-YD", "四维")]["t3_loai_phan"] == "chua_xet"        # mục mô tả (tính ngày về)
    # anh Dũng chốt 12/12/2026 phiên 40 (ô tích): đường đi / thuyền xe = phần của người hỏi; nhà = phía mình, người đi xa = bên kia;
    # người hỏi đi xa mưu việc: sách không định chủ khách; hướng dọn đến = nơi chốn
    assert {bang[_tim(bang, "DT-SL", v)]["t3_ben_xet"] for v in ("休", "景", "伤")} == {"ta"}
    assert bang[_tim(bang, "DT-JA", "四维")]["t3_ben_xet"] == "phe_ta"
    assert {r["t3_ben_xet"] for r in bang if r["ma_muc"] in ("DT-GK", "DT-XW", "DT-WA")} == {"ben_kia"}
    assert {r["t2_chu_khach"] for r in bang if r["ma_muc"] == "DT-CH" and r["vai"] in ("日干", "人", "年命")} == {"sach_khong_dinh"}
    assert bang[_tim(bang, "DT-QY", "方")]["t3_ben_xet"] == "khong_xet"
    assert {r["t3_loai_phan"] for r in bang if r["ma_muc"] in ("DT-JD", "DT-DJ")} == {"loi_hai"}
    assert bang[_tim(bang, "DT-ZR", "开")]["t3_ben_xet"] == "ta" and bang[_tim(bang, "DT-CJ", "休")]["t3_ben_xet"] == "trung_gian"
    assert _sai_chot_lo4(bang) == []
    sai4 = copy.deepcopy(bang)
    sai4[_tim(sai4, "DT-WK", "红心")]["t3_ben_xet"] = "ben_kia"       # ca cố ý sai: hồng tâm về bên kia như máy cũ
    sai4[_tim(sai4, "DT-SK", "试子")]["t3_loai_phan"] = "thanh_su"    # ca cố ý sai: kỳ khảo xếp hạng ghi thành sự
    assert len(_sai_chot_lo4(sai4)) == 2
    sai3 = copy.deepcopy(bang)
    sai3[_tim(sai3, "DT-TY", "官")]["t3_loai_phan"] = "loi_hai"       # ca cố ý sai: mục NL-8 ghi lợi hại
    assert any("gắn NL-8" in x for x in NL.kiem_loai_phan(sai3))
    sai[_tim(sai, "DT-XH", "士子")]["t3_loai_phan"] = "tot"
    assert any("không thuộc danh mục" in x for x in NL.kiem_trong(sai))


def _sai_chot_buoc4() -> list:
    """Bước 4 (phiếu bao-cao/buoc-4/PHIEU_DE_XUAT_BUOC_4.md): anh Dũng chọn 16/12/2026 — tranh chấp B (chỉ giữ chiều câu riêng
    「惊门生我定占先」), đường đi B (ta khắc Bạch Hổ: sách không nói), Đằng Xà A (tách vai thầy cúng); tên mục / vai «phái ai đi» Thủy
    Còi quyết theo quyền anh giao (tên mục A, vai cửa Khai B)."""
    from kmdg.nhan_cau_bang import NHAN_CAU, TEN_VAI
    from kmdg import l5_duong_ban_dung_than as DB
    tinh = {"L5M-DT-21:占先": "cat", "L5M-DT-21:克命": "trung", "L5M-DT-21:命生": "trung", "L5M-DT-21:命克": "trung",
            "L5M-DT-21:比和": "trung", "L5M-DT-26:命克": "trung", "L5M-DT-26:生命": "cat", "L5M-DT-26:克命": "hung",
            "L5D-ZB-03": "trung"}   # câu chọn người DB-PQ: mô tả, không tốt / xấu (Codex vòng 1)
    sai = [f"[anh] nhãn {k}: {NHAN_CAU.get(k, ('?',))[0]} ≠ {v}" for k, v in tinh.items() if NHAN_CAU.get(k, ("?",))[0] != v]
    ten = {("XY-GS", "螣蛇"): "ma quỷ quấy nhiễu", ("XY-GS", "螣蛇 (thầy cúng)"): "thầy cúng",
           ("DB-PQ", "官长"): "người chỉ huy", ("DB-PQ", "年命"): "người được xét phái đi"}
    sai += [f"[anh] tên {k}: {TEN_VAI.get(k)} ≠ {t}" for k, t in ten.items() if TEN_VAI.get(k) != t]
    if DB.MUC["DB-PQ"].ten_viet != "Nên phái ai đi (chọn tướng)":
        sai.append(f"[anh] tên mục DB-PQ: {DB.MUC['DB-PQ'].ten_viet}")
    if "年命" in DB.MUC["DB-ZB"].vai or any(c.ma == "L5D-ZB-03" for c in DB.MUC["DB-ZB"].cau):
        sai.append("[anh] câu chọn người L5D-ZB-03 / vai năm sinh còn ở mục kế hoạch tác chiến")
    return sai


def test_chot_buoc4():
    assert _sai_chot_buoc4() == []
    import kmdg.nhan_cau_bang as NCB
    cu, cu_t = NCB.NHAN_CAU["L5M-DT-21:命克"], NCB.TEN_VAI[("XY-GS", "螣蛇 (thầy cúng)")]
    try:
        NCB.NHAN_CAU["L5M-DT-21:命克"] = ("cat",) + cu[1:]          # ca cố ý sai: trả lại nhãn «chế được» (phương án A, anh không chọn)
        NCB.TEN_VAI[("XY-GS", "螣蛇 (thầy cúng)")] = "ma quỷ, thầy cúng"   # ca cố ý sai: tên gộp hai chiều ngược nhau
        loi = _sai_chot_buoc4()
        assert len(loi) == 2 and any("L5M-DT-21:命克" in x for x in loi) and any("thầy cúng" in x for x in loi), loi
    finally:
        NCB.NHAN_CAU["L5M-DT-21:命克"], NCB.TEN_VAI[("XY-GS", "螣蛇 (thầy cúng)")] = cu, cu_t


def test_db_pq_loi_chon_nguoi_khong_ket_luan_tot_xau():
    """Mục «Nên phái ai đi» (DB-PQ): khi câu chọn người áp, lời luận nêu người nên phái và KHÔNG nghiêng tốt / xấu (Codex vòng 1 PR
    b4-loi-luan). Thời điểm 17/12/2026 15:10 năm sinh 甲子: câu L5D-ZB-03 áp (đo khi lập phiếu bước 4). Ca cố ý sai: trả nhãn cat/phu."""
    from kmdg import xuat_json as X
    import kmdg.nhan_cau_bang as NCB

    def ll():
        return X.lap_luan_doan_muc_chuyen_ban_json("2026-12-17T15:10:00+07:00", "DB-PQ", nam_menh="甲子")["luan_doan"]["loi_luan"]
    r = ll()
    assert any(y["ma"] == "L5D-ZB-03" for y in r["vi_sao"]), r["vi_sao"]
    assert r["nghieng"] not in ("tot", "xau") and "phái đi" in " ".join(r["ket_qua"]), r
    cu = NCB.NHAN_CAU["L5D-ZB-03"]
    try:
        NCB.NHAN_CAU["L5D-ZB-03"] = ("cat", "chung", "phu") + cu[3:]   # ca cố ý sai: nhãn cũ cat / phu
        assert ll()["nghieng"] == "tot"
    finally:
        NCB.NHAN_CAU["L5D-ZB-03"] = cu


# Bước 4: vai chỉ ở bảng vai — (hệ, mục, phía, vai) → (tên, trục 2, cột đối chiếu, trục 3, cực tính)
_BANG_VAI_B4 = {
    ("MP", "MP-MS", "-", "天乙"): ("lúc đầu của việc (Thiên ất)", "khong_ap", "khach", "doi_tuong_cau", "mong_dat"),
    ("MP", "MP-MS", "-", "太乙"): ("giữa chừng việc (Thái ất)", "khong_ap", "khong_ap", "doi_tuong_cau", "mong_dat"),
    ("MP", "MP-MS", "-", "地乙"): ("lúc cuối của việc (Địa ất)", "khong_ap", "chu", "doi_tuong_cau", "mong_dat"),
    ("MP", "MP-GY", "-", "时干"): ("thời cuộc, xem kèm (can giờ)", "khong_ap", "khong_ap", "khong_xet", "trung"),
    ("MP", "MP-GY", "-", "天乙"): ("thời cuộc, xem kèm (Thiên ất)", "khong_ap", "khach", "khong_xet", "trung"),
    ("MP", "MP-GY", "-", "太乙"): ("thời cuộc, xem kèm (Thái ất)", "khong_ap", "khong_ap", "khong_xet", "trung"),
    ("MP", "MP-GY", "-", "地乙"): ("thời cuộc, xem kèm (Địa ất)", "khong_ap", "chu", "khong_xet", "trung"),
    ("MP", "XY-HN", "-", "年命 (người đi)"): ("năm sinh người đi", "khach", "khong_ap", "ben_kia", "mong_hop"),
    ("MP", "XY-ZT", "-", "门 (loài vật)"): ("cửa ứng loài vật bị lạc", "khong_ap", "khong_ap", "doi_tuong_cau", "mong_dat"),
    ("DB", "DB-YZ", "-", "死者"): ("người đã mất (địa bàn cung cửa Tử)", "sach_khong_dinh", "chu", "phe_ta", "phe_ta"),   # B4 18/12/2026
    ("DB", "DB-YZ", "-", "生人"): ("người còn sống — con cháu (thiên bàn cung cửa Tử)", "sach_khong_dinh", "khach", "ta", "ta"),
    ("DB", "DB-JS", "主", "日干"): ("bên chủ (can ngày)", "chu", "khong_ap", "ta", "ta"),
    ("DB", "DB-JS", "客", "日干"): ("bên chủ (can ngày)", "chu", "khong_ap", "ben_kia", "doi"),
}
_GC_DB_XS = ("tác giả dùng câu tr.pdf 307 ở cả bàn lập theo giờ hỏi lẫn giờ đi lạc; 实例二 TKCM tr.pdf 311 lập theo giờ đi lạc, "
             "can ngày là người đi lạc (「按走失时间起局，一般以日干为用神」) — Thủy Còi quyết A theo quyền anh Dũng giao 16/12/2026")


def _sai_chot_buoc4_bang_vai(bang, ctv) -> list:
    ten = {(r["he"], r["ma_muc"], r["phia"], r["vai"]): (r["ten_vai"], r["ghi_chu"], r["cuc_tinh"]) for r in ctv}
    dong = {(r["he"], r["ma_muc"], r["phia"], r["vai"]): r for r in bang}
    sai = []
    for k, (t, t2, dc, t3, cuc) in _BANG_VAI_B4.items():
        r = dong.get(k)
        if r is None or k not in ten:
            sai.append(f"{k}: thiếu dòng")
            continue
        co = (ten[k][0], r["t2_chu_khach"], r["dc_theo_ky_hieu"], r["t3_ben_xet"], ten[k][2])
        if co != (t, t2, dc, t3, cuc):
            sai.append(f"{k}: {co} ≠ {(t, t2, dc, t3, cuc)}")
    for v, chu in (("天乙", "初"), ("太乙", "中"), ("地乙", "末")):   # đầu / giữa / cuối theo câu định vai của sách chủ đạo
        n = dong[("MP", "MP-MS", "-", v)]["t1_nguon"]
        if not (n.startswith("MP-LD tr.pdf 7 ") and f"「{v}者" in n and f"主事之{chu}应」" in n):
            sai.append(f"MP-MS {v}: trục 1 không dẫn câu định vai MP-LD tr.pdf 7")
        if "chỉ ở bảng vai (bước 4)" not in ten[k][1] or "Thủy Còi quyết theo quyền anh Dũng giao 16/12/2026" not in r["ghi_chu"]:
            sai.append(f"{k}: thiếu ghi chú bước 4")
    for v in ("日干", "时干"):
        if _GC_DB_XS not in dong[("DB", "DB-XS", "-", v)]["ghi_chu"]:
            sai.append(f"DB-XS {v}: thiếu ghi chú (3e-A)")
    return sai


def test_chot_buoc4_bang_vai(bang, ctv):
    assert _sai_chot_buoc4_bang_vai(bang, ctv) == []
    assert len(_BANG_VAI_B4) == 13
    doi = [("DB-YZ", "死者", "t3_ben_xet", "ta"),                    # ca cố ý sai: người đã mất thành chính người hỏi
           ("MP-GY", "天乙", "t3_ben_xet", "doi_tuong_cau"),         # ca cố ý sai: cung tham chiếu thành thứ cần đạt
           ("DB-YZ", "生人", "dc_theo_ky_hieu", "chu"),              # ca cố ý sai: thiên bàn ghi là chủ
           ("XY-HN", "年命 (người đi)", "t2_chu_khach", "sach_khong_dinh"),   # ca cố ý sai: bỏ «người đi về» là khách
           ("DB-XS", "时干", "ghi_chu", "")]                         # ca cố ý sai: mất ghi chú (3e-A)
    for mm, vai, cot, gt in doi:
        sai = copy.deepcopy(bang)
        sai[_tim(sai, mm, vai)][cot] = gt
        assert _sai_chot_buoc4_bang_vai(sai, ctv), (mm, vai, cot)
    sai = copy.deepcopy(bang)                                       # ca cố ý sai: phía khách mà can ngày (phía chủ) là ta
    next(r for r in sai if (r["ma_muc"], r["phia"], r["vai"]) == ("DB-JS", "客", "日干"))["t3_ben_xet"] = "ta"
    assert len(_sai_chot_buoc4_bang_vai(sai, ctv)) == 1
    ten_sai = copy.deepcopy(ctv)                                    # ca cố ý sai: tên khác
    ten_sai[_tim(ten_sai, "XY-ZT", "门 (loài vật)")]["ten_vai"] = "con vật đi lạc"
    assert len(_sai_chot_buoc4_bang_vai(bang, ten_sai)) == 1
    cuc_sai = copy.deepcopy(ctv)                                    # ca cố ý sai: Tam ất về `trung` (bản trước soát vòng 1)
    cuc_sai[_tim(cuc_sai, "MP-MS", "太乙")]["cuc_tinh"] = "trung"
    assert len(_sai_chot_buoc4_bang_vai(bang, cuc_sai)) == 1
    nguon_sai = copy.deepcopy(bang)                                 # ca cố ý sai: trục 1 chỉ dẫn câu kể 三乙 tr.pdf 12
    nguon_sai[_tim(nguon_sai, "MP-MS", "地乙")]["t1_nguon"] = "MP-LD tr.pdf 12 [in 12] 「谋事以命宫为主，与时干三乙四宫生克详之」"
    assert len(_sai_chot_buoc4_bang_vai(nguon_sai, ctv)) == 1
    # câu Xu Yếu thượng (XY-T) chưa nằm trong TEP_SACH của kiem_cau_trich: đối nguyên văn tại đây
    xyt = NL._chuan((GOC / "van-ban-sach" / "XY-T" / "XY-T.md").read_text(encoding="utf-8"))
    cau = [c for r in bang for cot in NL.NGUON_COT for c in re.findall(r"XY-T tr\.pdf 75 \[in \?\] 「([^」]+)」", r[cot])]
    assert len(set(cau)) == 2 and all(NL._chuan(c) in xyt for c in cau)
    assert NL._chuan("天乙，太乙，地乙，謂之四乙") not in xyt            # ca cố ý sai: câu bịa


def _sai_vai_len_web(vai_bang: dict, ten_web: set, vai_ma: dict) -> list:
    """Vai chỉ ở bảng vai không được có trong ten_vai_loi_thuong.csv, cũng không được là vai của mục ở mã luận."""
    sai = []
    for (he, ma), ds in vai_bang.items():
        for v, _ in ds:
            if (ma, v) in ten_web:
                sai.append(f"{ma} {v}: có trong ten_vai_loi_thuong.csv")
            if v in vai_ma[he][ma][1]:
                sai.append(f"{ma} {v}: là vai của mục ở mã luận")
    return sai


def test_vai_bang_vai_khong_len_web():
    from cong_cu import lap_cuc_tinh_vai as CTV
    ten_web = {(r["ma_muc"], r["vai"]) for r in _doc(GOC / "quy-tac" / "ten_vai_loi_thuong.csv")}
    vai_ma = CTV.viec_cua_he()
    vb = {k: tuple(x for x in ds if (*k, x[0]) not in CTV.CHUYEN_SANG_MA) for k, ds in CTV.VAI_BANG_VAI.items()}   # A2 / A3 sang mã
    assert _sai_vai_len_web(vb, ten_web, vai_ma) == []
    assert _sai_vai_len_web(vb, ten_web | {("DB-YZ", "死者")}, vai_ma) == ["DB-YZ 死者: có trong ten_vai_loi_thuong.csv"]
    gia = dict(vb)   # hai ca cố ý sai dùng cùng tập đã lọc như ca đúng (Codex vòng 1: khi gộp nhánh mã, 4 vai sang mã)
    gia[("MP", "MP-MS")] = gia[("MP", "MP-MS")] + (("时干", "can giờ"),)   # ca cố ý sai: vai đã có ở mã luận (và trên web)
    assert sorted(_sai_vai_len_web(gia, ten_web, vai_ma)) == ["MP-MS 时干: có trong ten_vai_loi_thuong.csv",
                                                              "MP-MS 时干: là vai của mục ở mã luận"]


SAO_DB_KHACH = {("DB-JB", "病"), ("DB-KS", "院"), ("DB-WS", "监考"), ("DB-FD", "访道"), ("DB-FD", "传道"), ("DB-TW", "武士"),
                ("DB-XR", "行人星"), ("DB-SW", "天蓬"), ("DB-SC", "守"), ("DB-SC", "蓬"), ("DB-TS", "英"), ("DB-TS", "辅"),
                ("DB-TS", "蓬"), ("DB-TS", "柱"), ("DB-TS", "心"), ("DB-HS", "天蓬"),
                ("DB-QT", "财星"), ("DB-GC", "庚星")}   # hai sao tra theo vị trí (Codex vòng 1: @生门星, @庚星)


def _sai_cot_sao(bang) -> list:
    """Bước 4 (4): sao không ghi tầng của Dương Bàn = thiên bàn = khách (TKCM tr.pdf 171 「天盘九星随时辰运转，所以天盘为客」), kể cả
    Thiên Cầm mục giữ thành; NL-4 tự sinh ở hai vai đứng yên mà ký hiệu ở thiên bàn: thầy truyền đạo, bên giữ thành."""
    sai = [f"{r['ma_muc']} {r['vai']}: dc {r['dc_theo_ky_hieu']} ≠ khach" for r in bang
           if (r["ma_muc"], r["vai"]) in SAO_DB_KHACH and r["dc_theo_ky_hieu"] != "khach"]
    for mm, v in (("DB-FD", "传道"), ("DB-SC", "守")):
        if not all("NL-4" in r["ngoai_le"] for r in bang if (r["ma_muc"], r["vai"]) == (mm, v)):
            sai.append(f"{mm} {v}: thiếu NL-4")
    return sai


def test_cot_doi_chieu_sao_duong_ban(bang):
    assert _sai_cot_sao(bang) == []
    assert NL._dc("DB", "sao:心/can:乙") == "khong_ap"            # ký hiệu lẫn (sao + can không ghi tầng): giữ không áp
    assert NL._dc("DB", "sao:禽@địa") == "chu" and NL._dc("DB", "地盘sao:芮") == "chu"   # tầng ghi rõ địa bàn: chủ (Codex vòng 1 nhẹ)
    assert NL._dc("DB", "@生门星") == "khach" and NL._dc("DB", "@坤门") == "khong_ap"     # sao tra theo vị trí là khách; cửa không
    sai = copy.deepcopy(bang)
    sai[_tim(sai, "DB-SC", "守")]["dc_theo_ky_hieu"] = "khong_ap"   # ca cố ý sai: Thiên Cầm giữ thành như trước bước 4
    sai[_tim(sai, "DB-SC", "守")]["ngoai_le"] = ""
    assert len(_sai_cot_sao(sai)) == 2
