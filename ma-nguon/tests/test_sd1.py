# -*- coding: utf-8 -*-
"""SD-1 (bao-cao/luot-sd/SD1_BANG_LUAT_VAI.md): bảng cửa / sao / thần tốt xấu ba hệ (kmdg/bang_tot_xau.py, dòng L5-SD / L5D-SD /
L5M-SD), các câu nhóm C Phi Bàn đã mở (「吉神 / 凶神」, 「吉星 / 凶星」, 「凶门」), quy-tac/cuc_tinh_vai.csv, quy-tac/loai_than_du_phong.csv.

Đáp án viết tay theo chữ sách (không lấy từ mã): CQ tr.in 8, 186, 192, 199, 240, 244; TKCM tr.in 85–86, 115–116; MP-LD tr.6. Mỗi phép
kiểm mới có một ca cố ý sai phải bị bắt.
"""
import csv
import io
from collections import Counter

import pytest

from conftest import QUY_TAC, doc_csv

from cong_cu import lap_cuc_tinh_vai as CTV
from cong_cu import lap_loai_than_du_phong as LT
from kmdg import bang_tot_xau as BX
from kmdg.l5_dung_than import MUC
from kmdg.l5_dung_than.kieu import CHT

GOC = QUY_TAC.parent

# ---------------------------------------------------------------- 1. bảng tốt xấu (đáp án theo chữ sách)
DAP_AN = {
    # CQ tr.in 8 「八门若遇休开生」, tr.in 199 「余俱不宜」, tr.in 186 「惊门为凶门」; 景 không xếp (tr.in 186 「景门小喜」)
    ("PB", "mon"): ({"开", "休", "生"}, {"伤", "杜", "死", "惊"}, set()),
    # CQ tr.in 8 「辅禽心星为上吉，冲任小吉…大凶蓬芮…小凶英柱」
    ("PB", "sao"): ({"辅", "禽", "心", "冲", "任"}, {"蓬", "芮", "英", "柱"}, set()),
    # CQ tr.in 192 值符贵神 / 太阴吉神 / 六合百事和谐 / 九天扶助 / 蛇虎有疾 / 玄武各宫俱不宜 / 九地为毒为凶; tr.in 240 白虎凶神;
    # tr.in 244 太常吉神
    ("PB", "than"): ({"符", "阴", "合", "常", "天"}, {"白", "蛇", "元", "地"}, set()),
    # TKCM tr.in 115 「开、休、生为三吉门，死、惊、伤为三凶门，杜门、景门中平」
    ("DB", "mon"): ({"开", "休", "生"}, {"死", "惊", "伤"}, {"杜", "景"}),
    # TKCM tr.in 116 「天心、天任、天禽、天辅为四吉星，天冲次吉；天蓬、天芮、天柱为三凶星；天英中平」
    ("DB", "sao"): ({"心", "任", "禽", "辅", "冲"}, {"蓬", "芮", "柱"}, {"英"}),
    # TKCM tr.in 85 值符 「百恶消散」, 腾蛇 虚诈, 白虎 凶恶刚猛, 玄武 奸谗小盗; tr.in 86 「太阴、六合、九地、九天为四吉神」
    ("DB", "than"): ({"符", "阴", "合", "地", "天"}, {"蛇", "白", "玄"}, set()),
    # MP-LD tr.6 「休生开兮为吉门，伤杜景死惊凶户。惟有中五无吉凶」
    ("MP", "mon"): ({"休", "生", "开"}, {"伤", "杜", "景", "死", "惊"}, set()),
    # MP-LD tr.6 「大凶大否蓬芮宫，次凶次否英柱度。辅禽心星上吉方，天冲天任小吉路」
    ("MP", "sao"): ({"辅", "禽", "心", "冲", "任"}, {"蓬", "芮", "英", "柱"}, set()),
    # MP-LD tr.6 「值符九天吉且怡，太阴六合九地利。勾陈螣蛇为最凶，白虎玄武乃灾祟。朱雀旺…失地…太常…吉凶无应」
    ("MP", "than"): ({"符", "天", "阴", "合", "地"}, {"勾", "蛇", "白", "元"}, set()),
    # MP-LD tr.6 「六仪除戊为五凶，三奇总言吉而宜」
    ("MP", "ky_nghi"): ({"乙", "丙", "丁"}, {"己", "庚", "辛", "壬", "癸"}, set()),
}
KHONG_XEP = {("PB", "than"): {"勾", "朱"}, ("PB", "mon"): {"中", "景"}, ("MP", "ky_nghi"): {"戊"}}
KHONG_UNG = {("MP", "mon"): {"中"}, ("MP", "than"): {"常"}}   # 「无吉凶」, 「吉凶无应」: không phải 「中平」


def lech_bang(bang: dict) -> list:
    """Chỗ bảng (dạng BX.BANG) lệch đáp án chữ sách."""
    ra = []
    for k, (cat, hung, trung) in DAP_AN.items():
        b = bang[k]
        for ten, tap, xl in (("cát", cat, BX.CAT), ("hung", hung, BX.HUNG), ("trung", trung, BX.TRUNG)):
            co = {c for c, v in b.items() if v[0] == xl}
            if co != tap:
                ra.append((k, ten, sorted(co ^ tap)))
        for c in KHONG_XEP.get(k, ()):
            if c in b:
                ra.append((k, "không xếp", c))
        if {c for c, v in b.items() if v[0] == BX.KHONG_UNG} != KHONG_UNG.get(k, set()):
            ra.append((k, "không ứng", ""))
    return ra


def test_bang_tot_xau_dung_sach():
    assert lech_bang(BX.BANG) == []
    assert BX.xep("MP", "than", "朱") == BX.THEO_VUONG and BX.xep("PB", "than", "勾") is None
    assert all(v[2] > 0 for b in BX.BANG.values() for v in b.values())  # mỗi ô có trang in


def test_lech_bang_bat_duoc_sai():
    """Ca cố ý sai: đổi 白虎 sang cát, thêm 九天 vào hung (Phi Bàn) thì phải bị bắt."""
    gia = {k: dict(v) for k, v in BX.BANG.items()}
    gia[("PB", "than")]["白"] = (BX.CAT, "giả", 1)
    gia[("PB", "than")]["勾"] = (BX.HUNG, "giả", 1)
    loi = lech_bang(gia)
    assert any(k == ("PB", "than") and t == "cát" for k, t, *_ in loi)
    assert any(k == ("PB", "than") and t == "không xếp" for k, t, *_ in loi)


def test_bang_duong_ban_khop_tap_dang_chay():
    """Bảng Dương Bàn mới không đổi đầu ra: trùng các tập đang chạy ở mô-đun Dương Bàn."""
    from kmdg.co_so import CAT_MON
    from kmdg.l5_duong_ban_dung_than import CAT_THAN, CAT_TINH, HUNG_MON, HUNG_TINH
    from kmdg.l5_duong_ban_muc_4b import HUNG_THAN
    assert BX.tap("DB", "mon", "cat") == CAT_MON and BX.tap("DB", "mon", "hung") == HUNG_MON
    assert BX.tap("DB", "sao", "cat") == CAT_TINH and BX.tap("DB", "sao", "hung") == HUNG_TINH
    assert BX.tap("DB", "than", "cat") == CAT_THAN and BX.tap("DB", "than", "hung") == HUNG_THAN


def test_dong_sd_trong_bang_quy_tac():
    bang = {r["ma"]: r for r in doc_csv("quy_tac_L5.csv", QUY_TAC)}
    phai = {"PB": "Phi Bàn", "DB": "Dương Bàn", "MP": "Minh Pháp"}
    sach = {"PB": "CQ", "DB": "TKCM", "MP": "MP-LD"}
    sd = {m for m in bang if "-SD-" in m}
    assert sd == {d.ma for d in BX.DONG_SD}
    for d in BX.DONG_SD:
        r = bang[d.ma]
        assert (r["phai"], r["sach"], r["noi_dung"]) == (phai[d.he], sach[d.he], d.noi_dung), d.ma
        assert "đã đối chiếu ảnh" in r["trang_thai"] and BX.NGAY_ANH_SD in r["trang_thai"], d.ma
        assert d.ma.startswith({"PB": "L5-SD-", "DB": "L5D-SD-", "MP": "L5M-SD-"}[d.he])


# ---------------------------------------------------------------- 2. câu nhóm C đã mở
MO = ("BE-03 BJ-09 YS-07 DJ-01 DJ-03 XR-01 XR-02 RL-02 FY-02 CH-04 QM-05 QM-06 QC-07 MY-03 MY-05 HH-04 KD-04 TQ-05 TS-07 "
      "SK-04 SK-05 DS-05 MM-02 CM-02 HN-09 MF-04 LY-02 SU-04").split()
CON_KET = ("FM-07", "FM-08")   # 吉干 凶干, cung không rõ: vẫn ChuaHoTro (ZR-02 mở 18/12/2026, A2 anh Dũng chốt A; 月建 = chi tháng, Thủy Còi quyết 18/12/2026)
CAU = {c.ma: c for m in MUC.values() for c in m.cau}


def test_cau_nhom_c_da_mo():
    for ma in MO:
        c = CAU["DT-" + ma]
        assert not any(d[0] == CHT for d in c.dk), ma
        assert "SD-1" in c.ghi_chu, ma
    for ma in CON_KET:
        assert any(d[0] == CHT for d in CAU["DT-" + ma].dk), ma
    # không còn câu nào ghi 「CQ không định nghĩa」 吉神 / 凶神 / 吉星 / 凶星 / 凶门 mà vẫn ChuaHoTro chỉ vì lý do đó
    for c in CAU.values():
        for d in c.dk:
            if d[0] == CHT:
                assert not any(f"「{t}」: CQ không định nghĩa" in d[1] for t in ("凶神", "吉神", "凶星", "吉星", "凶门")), c.ma


# đáp án trực tiếp từ bàn (tập viết tay, không qua bang_tot_xau)
SAO_CAT, SAO_HUNG = set("辅禽心冲任"), set("蓬芮英柱")
THAN_HUNG, THAN_KHONG_XEP = set("白蛇元地"), set("勾朱")
MON_HUNG, MON_KHONG_XEP = set("伤杜死惊"), {"景", "中", ""}


def _ket_qua(nc, ma):
    from kmdg.l5_dung_than import vai_cua, xet_cau
    m = MUC[ma.rsplit("-", 1)[0]]
    return xet_cau(nc, CAU[ma], vai_cua(m))[0]


def lech_cau(ban_mau) -> list:
    """So kết quả máy của DT-XR-01/02, DT-HN-09, DT-MM-02 với đáp án tính thẳng từ bàn. → [(bàn, câu, máy, đáp án)]."""
    from cong_cu import quet_1080 as Q
    ra = []
    for i, _k, b, tru, l3, l4 in Q.duyet(so_bo_tru=1, ban=ban_mau):
        nc = Q.ngu_canh(b, tru, l3, l4, MUC["DT-XR"], frozenset(), None)
        p_khai = next(p for p in range(1, 10) if b[p].mon == "开")
        s = b[p_khai].thien_sao
        for ma, tap in (("DT-XR-01", SAO_CAT), ("DT-XR-02", SAO_HUNG)):
            da = "ap" if s in tap else "khong_ap"
            if _ket_qua(nc, ma) != da:
                ra.append((i, ma, _ket_qua(nc, ma), da))
        # HN-09: thần ở cung 庚 (thiên bàn)
        vt = nc.vi_tri("can:庚")
        th = {b[v.cung].thien_than for v in vt}
        da = "ap" if th & THAN_HUNG else ("chua_xet" if th & THAN_KHONG_XEP else "khong_ap")
        if _ket_qua(nc, "DT-HN-09") != da:
            ra.append((i, "DT-HN-09", _ket_qua(nc, "DT-HN-09"), da))
        # MM-02: cung 螣蛇 có cửa xấu và cách hung
        ps = [p for p in range(1, 10) if b[p].thien_than == "蛇"]
        if ps:
            p = ps[0]
            co_hung = any(c.loai == "hung" for c in l4[p])
            mon = b[p].mon
            da = "khong_ap" if not co_hung or mon not in MON_HUNG | MON_KHONG_XEP else (
                "chua_xet" if mon in MON_KHONG_XEP else "ap")
            if _ket_qua(nc, "DT-MM-02") != da:
                ra.append((i, "DT-MM-02", _ket_qua(nc, "DT-MM-02"), da))
    return ra


MAU = list(range(0, 1080, 7))   # bước 7 nguyên tố cùng nhau với 60 (bài học L4a)


def test_cau_nhom_c_khop_dap_an_tu_ban():
    assert lech_cau(MAU) == []


def test_lech_cau_bat_duoc_sai(monkeypatch):
    """Ca cố ý sai: xếp 天英 thành sao cát (trái tr.in 8 「小凶英柱」) thì so đáp án phải lệch."""
    monkeypatch.setitem(BX.SAO_PB, "英", (BX.CAT, "giả", 8))
    assert any(ma.startswith("DT-XR") for _, ma, *_ in lech_cau(MAU[:60]))


# ---------------------------------------------------------------- 3. cuc_tinh_vai.csv
def _doc(tep):
    return list(csv.DictReader(io.StringIO((GOC / "quy-tac" / tep).read_text(encoding="utf-8"))))


def lech_cuc_tinh(ds: list) -> list:
    """Kiểm bảng cực tính: đủ mọi (hệ, việc, vai) của mã cho mỗi phía, giá trị trong miền, kiểu việc một giá trị mỗi việc,
    việc đối kháng chọn phía có ≥ 2 phía và vai phía đổi ta ↔ doi, ghi chú MP-tr8 ở việc cầu của Minh Pháp."""
    loi = []
    viec = CTV.viec_cua_he()
    co = {}
    for d in ds:
        if d["cuc_tinh"] not in CTV.CUC or d["kieu_viec"] not in CTV.KIEU or d["nhay_cam"] not in ("0", "1"):
            loi.append(("miền", d["he"], d["ma_muc"], d["vai"]))
        co.setdefault((d["he"], d["ma_muc"]), {}).setdefault(d["phia"], {})[d["vai"]] = d["cuc_tinh"]
        if d["vai"] != "-" and not d["ten_vai"]:
            loi.append(("tên vai", d["he"], d["ma_muc"], d["vai"]))
    for he, ds_viec in viec.items():
        for ma, (_, vai, _) in ds_viec.items():
            if (he, ma) not in co:
                loi.append(("thiếu việc", he, ma))
                continue
            for phia, gan in co[(he, ma)].items():
                mong = set(vai) | {v for v, _ in CTV.VAI_BANG_VAI.get((he, ma), ())}   # + vai chỉ ở bảng vai (bước 4)
                if set(gan) != mong:
                    loi.append(("thiếu / thừa vai", he, ma, phia, sorted(mong ^ set(gan))))
    kieu = Counter((d["he"], d["ma_muc"], d["kieu_viec"]) for d in ds)
    for (he, ma), n in Counter((h, m) for h, m, _ in kieu).items():
        if n != 1:
            loi.append(("kiểu việc", he, ma))
    for (he, ma), theo_phia in co.items():
        if len(theo_phia) > 1:
            # mỗi phía: vai trùng tên phía là ta
            for phia, g in theo_phia.items():
                if phia in g and g[phia] != "ta":
                    loi.append(("phía không là ta", he, ma, phia))
    for d in ds:
        if (d["he"], d["ma_muc"]) in {("MP", "MP-QC"), ("MP", "MP-TZ"), ("MP", "MP-JY")} and "MP-tr8" not in d["ghi_chu"]:
            loi.append(("thiếu MP-tr8", d["ma_muc"], d["vai"]))
        if d["kieu_viec"] == "benh" and d["nhay_cam"] != "1":
            loi.append(("bệnh không nhạy cảm", d["he"], d["ma_muc"]))
    return loi


def test_cuc_tinh_vai_sinh_lai_duoc():
    assert (GOC / "quy-tac" / "cuc_tinh_vai.csv").read_bytes() == CTV.noi_dung()


def test_cuc_tinh_vai_du_va_dung_mien():
    ds = _doc("cuc_tinh_vai.csv")
    assert lech_cuc_tinh(ds) == []
    assert len({(d["he"], d["ma_muc"]) for d in ds}) == 206   # 133 Phi Bàn + 38 Dương Bàn (bước 4 thêm DB-PQ) + 35 Minh Pháp


def test_cuc_tinh_vai_doi_khang_dao_phia():
    """Việc đối kháng người dùng chọn phía: hai phía, và vai phía này là ta thì ở phía kia là doi hoặc đối tác (mong_hop)."""
    ds = _doc("cuc_tinh_vai.csv")
    nhom = {}
    for d in ds:
        if d["phia"] != "-":
            nhom.setdefault((d["he"], d["ma_muc"]), {}).setdefault(d["phia"], {})[d["vai"]] = d["cuc_tinh"]
    assert {"DT-CS", "DT-SB", "DB-GS", "DB-TJ", "DB-JS", "MP-TT"} <= {m for _, m in nhom}
    for (he, ma), pa in nhom.items():
        assert len(pa) >= 2, ma
        if ma in ("DT-VC", "DT-ZK", "DB-FC"):
            continue   # vai không đổi theo phía (ghi chú)
        a, b = list(pa)
        assert pa[a][a] == "ta" and pa[b][b] == "ta", ma
        assert pa[a][b] in ("doi", "mong_hop") and pa[b][a] in ("doi", "mong_hop"), ma


def test_lech_cuc_tinh_bat_duoc_sai():
    """Ca cố ý sai: bỏ một vai, đổi cực tính ngoài miền, xóa ghi chú MP-tr8 → đều bị bắt."""
    ds = _doc("cuc_tinh_vai.csv")
    gia = [dict(d) for d in ds if not (d["ma_muc"] == "DT-JY" and d["vai"] == "经纪")]
    gia[0]["cuc_tinh"] = "tot"
    for d in gia:
        if d["ma_muc"] == "MP-QC":
            d["ghi_chu"] = ""
    loai = {x[0] for x in lech_cuc_tinh(gia)}
    assert {"thiếu / thừa vai", "miền", "thiếu MP-tr8"} <= loai


# ---------------------------------------------------------------- 4. loai_than_du_phong.csv
def lech_loai_than(ds: list) -> list:
    loi = []
    dem = Counter((d["he"], d["loai"]) for d in ds)
    can = {("DB", "quai"): 8, ("DB", "can"): 10, ("DB", "chi"): 12, ("DB", "mon"): 8, ("DB", "sao"): 9, ("DB", "than"): 8,
           ("MP", "sao"): 9, ("MP", "than"): 11, ("MP", "mon"): 9, ("PB", "quai"): 8, ("PB", "sao"): 9, ("PB", "than"): 8,
           ("PB", "can"): 10, ("PB", "chi"): 12, ("PB", "mon_chu_su"): 8, ("PB", "sao_chu_su"): 9}
    for k, n in can.items():
        if dem[k] != n:
            loi.append(("số dòng", k, dem[k], n))
    ma_l5 = {r["ma"] for r in doc_csv("quy_tac_L5.csv", QUY_TAC)}
    for d in ds:
        if d["he"] == "PB" and d["ma_nguon"] not in ma_l5:
            loi.append(("mã nguồn", d["ma_nguon"]))
        if d["he"] == "DB":
            moc = {"quai": "卦", "mon": d["yeu_to"] + "门", "sao": "天" + d["yeu_to"] + "星"}.get(d["loai"])
            if moc and moc not in d["doan_sach"][:12] and not (d["loai"] == "quai" and "卦" in d["doan_sach"][:6]):
                loi.append(("đoạn sai yếu tố", d["loai"], d["yeu_to"]))
            if not d["doan_sach"] or int(d["trang_in"]) not in range(98, 122):
                loi.append(("trang", d["loai"], d["yeu_to"]))
    return loi


def test_loai_than_du_phong():
    assert (GOC / "quy-tac" / "loai_than_du_phong.csv").read_bytes() == LT.noi_dung()
    assert lech_loai_than(_doc("loai_than_du_phong.csv")) == []


def test_lech_loai_than_bat_duoc_sai():
    """Ca cố ý sai: gán đoạn sách của 开门 cho 休门, xóa một dòng sao Dương Bàn, mã nguồn Phi Bàn không có → bị bắt."""
    ds = [dict(d) for d in _doc("loai_than_du_phong.csv")]
    khai = next(d for d in ds if d["he"] == "DB" and d["loai"] == "mon" and d["yeu_to"] == "开")
    next(d for d in ds if d["he"] == "DB" and d["loai"] == "mon" and d["yeu_to"] == "休")["doan_sach"] = khai["doan_sach"]
    ds.remove(next(d for d in ds if d["he"] == "DB" and d["loai"] == "sao"))
    next(d for d in ds if d["he"] == "PB")["ma_nguon"] = "L5-LT-99"
    loai = {x[0] for x in lech_loai_than(ds)}
    assert {"đoạn sai yếu tố", "số dòng", "mã nguồn"} <= loai
