# -*- coding: utf-8 -*-
"""cong_cu/quet_1080.py — hàm quét 1.080 bàn dùng chung + lưu kết quả quét theo mã băm (audit V5 a, Đợt 2 13/11/2026)."""
from cong_cu import quet_1080 as Q
from kmdg.l5_dung_than import MUC, xet_cau


def test_luu_doc_lai_va_doi_khi_ma_doi(tmp_path, monkeypatch):
    monkeypatch.setattr(Q, "THU_MUC_LUU", tmp_path)
    monkeypatch.delenv("KMDG_LUU_QUET", raising=False)
    phu = tmp_path / "ben_dung.py"
    phu.write_text("x = 1\n", encoding="utf-8")
    dem = []

    def ham():
        dem.append(1)
        return {"so": len(dem)}

    assert Q.luu("thu", ham, (phu,)) == {"so": 1}
    assert Q.luu("thu", ham, (phu,)) == {"so": 1} and len(dem) == 1         # lần 2 đọc lại, không tính
    phu.write_text("x = 2\n", encoding="utf-8")                              # mã bên dùng đổi → băm đổi → tính lại
    assert Q.luu("thu", ham, (phu,)) == {"so": 2}
    assert len(list(tmp_path.glob("thu-*.pickle"))) == 1                     # bản cũ cùng tên bị xóa
    monkeypatch.setenv("KMDG_LUU_QUET", "0")                                 # tắt lưu: luôn tính lại, không ghi
    assert Q.luu("thu", ham, (phu,)) == {"so": 3}
    monkeypatch.delenv("KMDG_LUU_QUET")
    Q.tep_luu("thu", (phu,)).write_bytes(b"hong")                            # tệp hỏng: tính lại
    assert Q.luu("thu", ham, (phu,)) == {"so": 4}


def test_bam_theo_kmdg(tmp_path, monkeypatch):
    """Băm gồm mọi tệp .py của kmdg: đổi một byte của một tệp kmdg (bản chép) là đổi băm."""
    import shutil
    goc = tmp_path / "ma-nguon"
    shutil.copytree(Q.MA_NGUON / "kmdg", goc / "kmdg", ignore=shutil.ignore_patterns("__pycache__"))
    monkeypatch.setattr(Q, "MA_NGUON", goc)
    b1 = Q._bam("x", ())
    p = goc / "kmdg" / "co_so.py"
    p.write_bytes(p.read_bytes() + b"\n")
    assert Q._bam("x", ()) != b1


def test_tru_huong_viec():
    assert len(Q.TAT_CA_BAN) == Q.TONG_BAN == 1080
    assert Q.tru_cua(0) == ("甲子", "丙寅", "己巳", "丁卯") and Q.tru_cua(0, 0) == Q.tru_cua(0)
    assert {Q.huong_cua(i) for i in range(9)} == set(range(1, 10))
    m = MUC["DT-NB"]
    assert len(Q.bo_viec(m)) == 2 * (1 + len(m.vai_theo_viec)) and Q.CO_VIEC in Q.bo_viec(m)


def test_tap_ap_khop_xet_cau_tung_to_hop():
    """tap_ap trên vài bàn = tập câu áp tính thẳng bằng xet_cau cho đúng các tổ hợp đó (mục cần hướng và không cần)."""
    from kmdg.l5_dung_than import vai_cua
    ban = [0, 541, 1079]
    tap = Q.tap_ap(["DT-JE", "DT-BD"], so_bo_tru=2, ban=ban)
    for mm in ("DT-JE", "DT-BD"):
        m = MUC[mm]
        assert set(tap[mm]) == set(ban)
        for i, _k, b, tru, l3, l4 in Q.duyet(2, ban):
            for s in Q.bo_viec(m):
                for h in (range(1, 10) if Q.can_huong(m) else (None,)):
                    nc = Q.ngu_canh(b, tru, l3, l4, m, s, h)
                    t = tuple(c.ma for c in m.cau if xet_cau(nc, c, vai_cua(m, s))[0] == "ap")
                    assert t in tap[mm][i]


# ---------- nhãn slow ----------
GOC_QUET = {"duyet_1080", "ket_qua_day_du", "ket_qua", "ket_qua_sau_uu_tien", "quet"}
GOI_THUOC_TINH = {"ket_qua_day_du"}       # DC.ket_qua_day_du(); DC.quet (quét một phần, khoảng 1 giây) không tính
BO_QUA_TEP = {"test_quet_1080.py", "test_xuat_json.py"}   # xuat_json: `ket_qua` là fixture lập bàn, không phải lượt quét


def _test_goi_luot_quet(p):
    """Tên test (hàm cấp tệp) gọi lượt quét 1.080 bàn, trực tiếp hoặc qua hàm phụ / fixture cùng tệp, và có nhãn slow chưa."""
    import ast
    t = ast.parse(p.read_text(encoding="utf-8"))
    ham = {f.name: f for f in t.body if isinstance(f, ast.FunctionDef)}

    def goi(f):
        ra = {a.arg for a in f.args.args}
        for n in ast.walk(f):
            if isinstance(n, ast.Call):
                if isinstance(n.func, ast.Name):
                    ra.add(n.func.id)
                elif isinstance(n.func, ast.Attribute) and n.func.attr in GOI_THUOC_TINH:
                    ra.add(n.func.attr)
        return ra

    cham, doi = set(), True
    while doi:
        doi = False
        for ten, f in ham.items():
            if ten not in cham and goi(f) & (GOC_QUET | cham):
                cham.add(ten)
                doi = True
    return {x: any(ast.unparse(d).startswith("pytest.mark.slow") for d in ham[x].decorator_list)
            for x in cham if x.startswith("test_")}


def test_test_dung_luot_quet_deu_co_nhan_slow():
    """Test dùng lượt quét 1.080 bàn phải mang @pytest.mark.slow (lớp nhanh -m "not slow" không được kéo lượt quét vào:
    sửa kmdg là bản lưu mất, lượt quét tính lại khoảng 6 phút)."""
    from pathlib import Path
    thieu, tong = [], 0
    for p in sorted(Path(__file__).parent.glob("test_*.py")):
        if p.name in BO_QUA_TEP:
            continue
        for ten, co in _test_goi_luot_quet(p).items():
            tong += 1
            if not co:
                thieu.append(f"{p.name}::{ten}")
    assert not thieu, thieu
    assert tong >= 66
