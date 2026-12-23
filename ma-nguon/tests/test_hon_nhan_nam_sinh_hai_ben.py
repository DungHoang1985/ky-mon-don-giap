# -*- coding: utf-8 -*-
"""Bước 4 điểm (3a) — hôn nhân: năm sinh bên nam / bên nữ và phía người hỏi (Thủy Còi quyết 16/12/2026 theo quyền anh Dũng giao,
bao-cao/buoc-4/PHIEU_DE_XUAT_BUOC_4.md mục «Quyết»). Dương Bàn DB-HN (TKCM tr.pdf 198), Minh Pháp MP-HY (MP-LD tr.pdf 11).

Tiêu chí:
1. Không nhập tham số mới: đầu ra JSON hai mục y như `main` (mã băm chụp từ main 1112903 ở 4 thời điểm mẫu).
2. Đủ hai năm sinh: có dòng cho từng bên + quan hệ hai cung (DB: mô tả, đúng một câu áp; MP: cửa Hưu với từng năm sinh).
3. Một năm sinh: chỉ xét bên đó + lời «chưa có năm sinh bên kia».
4. vai_ta 男家 / 女家 chỉ đổi chữ «bên bạn / bên kia», không đổi cách xét.
5. Đầu vào sai → ValueError.
6. Ví dụ tác giả TKCM (实例二, 四, 六): máy đặt cung năm sinh hai bên và quan hệ như sách tả.
Mỗi phép kiểm có ca cố ý sai phải trượt.
"""
import hashlib
import json
import re

import pytest
from conftest import DU_LIEU, doc_csv

from kmdg import l5_duong_ban_dung_than as D
from kmdg import xuat_json as X
from kmdg.hon_nhan_hai_ben import doi_loi
from kmdg.l2_chuyen_ban import lap_ban
from kmdg.l5_duong_ban_yeu_to import NguCanhDB

T = "2026-12-17T15:10:00+07:00"
CAU_HAI = [f"L5D-HN-{i:02d}" for i in range(9, 14)]
VD = {r["ma"]: r for r in doc_csv("TKCM_ban_vi_du.csv", DU_LIEU)}


def _bam(x) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def _bam_cu(r) -> str:
    """Băm phần đã có trước 23/12/2026 (không kể khối `tra_loi`)."""
    r["luan_doan"]["loi_luan"].pop("tra_loi")
    r["luan_doan"]["loi_luan"].pop("nhin_ngay")
    return _bam(r)


def db(**kw):
    return X.lap_luan_doan_muc_chuyen_ban_json(T, "DB-HN", **kw)


def mp(**kw):
    return X.lap_luan_doan_muc_minh_phap_json(T, "MP-HY", **kw)


# ---------- 1. không nhập: y như main ----------
# Chụp từ main 1112903 (trước bước 4 (3a)) bằng chính hai hàm JSON, không tham số mới. Đổi luận đoán hai mục này vì lý do khác
# thì chụp lại và ghi lý do ở commit.
# 17/12/2026 chụp lại sau SD-4 (lượt «lời dễ hiểu»): chỉ đổi lời; phần ngoài lời của 8 ca giống hệt main 770481f
# (cong_cu/sd4_khung.bo_loi, test_sd4_loi_de_hieu.test_khung_ngoai_loi_khong_doi).
# 17/12/2026 tối chụp lại 4 băm MP: chỉ lời đổi — câu ứng kỳ theo can ghi thêm ngày dương lịch gần nhất (anh Dũng chốt SD-4 câu 3 A);
# khung ngoài lời vẫn khớp KHUNG_MAIN_770481F.
# 17/12/2026 tối chụp lại 4 băm DB (cả băm đủ và khung): anh Dũng chốt E-e câu 1 A — L5D-HN-01 đòi 吉门吉格 ở CẢ cung 乙 và
# cung 庚; ở 4 thời điểm này điều kiện đó thành «thiếu» (câu vẫn không áp). Khung DB vì vậy không còn là bản main 770481f.
# 17/12/2026 khuya chụp lại 8 băm: SD-4 sau đọc thử (Thủy Còi duyệt A–D) — chỉ trình bày: vi_sao thêm lop_hien / ten_cach, tên cách
# rời lời, câu hướng dẫn khi sách không kết luận, câu ứng kỳ MP không kể ngày khi chưa kết luận; khung ngoài lời (KHUNG_MAIN_770481F,
# sd4_khung 2.316 ca) không đổi.
# 18/12 B1: bốn bản DB đổi cách ghi vị trí @N trong trường Việt, khung cũ vẫn đối chiếu qua sd4_khung.
# 18/12 B2(i): MP 17/12/2026 15:10 (nghieng=chua_ro) không còn phát dòng L5M-DT-46 ở Chuyên sâu.
# 23/12/2026 chụp lại 4 băm (DB ×3, MP 17/12/2026): bỏ câu dặn «hỏi lại vào một giờ khác» (anh Dũng chốt). Khối mới `tra_loi` bỏ ra
# trước khi băm (test_tra_loi.py kiểm riêng); bỏ hai thứ ấy thì 8 / 8 ca khớp bản 01b9c0b.
BAM_MAIN = {
    ("DB", "2025-07-21T22:30:00+07:00"): "47c1f2a942a935ac", ("DB", "2026-03-05T08:00:00+07:00"): "a4afe77d6af8924b",
    ("DB", "2026-11-13T09:30:00+07:00"): "583bc47bc8fdf08c", ("DB", "2026-12-17T15:10:00+07:00"): "da21241f19666eda",
    ("MP", "2025-07-21T22:30:00+07:00"): "079f3d5127100224", ("MP", "2026-03-05T08:00:00+07:00"): "f513d7f1448a34d0",
    ("MP", "2026-11-13T09:30:00+07:00"): "59cb355509f29f0c", ("MP", "2026-12-17T15:10:00+07:00"): "e81f521c4b37864f",
}


def _ra(he, t, **kw):
    return (X.lap_luan_doan_muc_chuyen_ban_json(t, "DB-HN", **kw) if he == "DB"
            else X.lap_luan_doan_muc_minh_phap_json(t, "MP-HY", **kw))


# SD-4 (17/12/2026): md5 khung ngoài lời (cong_cu/sd4_khung.bo_loi — che lời, giữ kiểu, nguồn, bảng phương) chụp từ main 770481f
# trước SD-4: phần ngoài lời của 8 ca không đổi qua SD-4 (Codex vòng 1, tiêu chí 4).
KHUNG_MAIN_770481F = {
    # 22/12/2026 (bỏ ngoặc lặp «Sinh môn (Sinh môn)»): chụp lại băm khung và băm main của DB, MP; tắt bước bỏ ngoặc thì
    # khớp đúng mọi băm cũ, nên chỉ chữ trong ngoặc lặp đổi.
    # 18/12/2026 (điều phối Claude, hậu kiểm B1 / B2(i)): chụp lại 5 băm — 4 DB (B1: khóa *_viet mới / đổi cách ghi vị trí),
    # 1 MP chua_ro (B2(i): bỏ dòng L5M-DT-46). Đã so độc lập main ↔ nhánh: chỉ đổi có chủ đích, nghiêng không đổi
    # (bao-cao/luot-sd4/kiem_khung_18_12/). Băm cũ: DB 1a847635670c, 9f10cb2d43c4, 5e41822462a9, f7f6bf02d1ad; MP 0eefff2b14b2.
    ("DB", "2025-07-21T22:30:00+07:00"): "95ea18ab9424",
    ("DB", "2026-03-05T08:00:00+07:00"): "37ead26b6e07",
    ("DB", "2026-11-13T09:30:00+07:00"): "9754a91aa3ba",
    ("DB", "2026-12-17T15:10:00+07:00"): "e6ebca9fbf6b",
    ("MP", "2025-07-21T22:30:00+07:00"): "fd6aa3b45313",
    ("MP", "2026-03-05T08:00:00+07:00"): "445f7977a9f5",
    ("MP", "2026-11-13T09:30:00+07:00"): "9957185d1fe7",
    ("MP", "2026-12-17T15:10:00+07:00"): "637ffe47be61",
}


@pytest.mark.parametrize("he,t", sorted(KHUNG_MAIN_770481F))
def test_khung_ngoai_loi_y_nhu_main_truoc_sd4(he, t):
    import hashlib as H
    from cong_cu.sd4_khung import bo_loi
    k = H.md5(json.dumps(bo_loi(_ra(he, t)), ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
    assert k == KHUNG_MAIN_770481F[(he, t)]


@pytest.mark.parametrize("he,t", sorted(BAM_MAIN))
def test_khong_nhap_y_nhu_main(he, t):
    assert _bam_cu(_ra(he, t)) == BAM_MAIN[(he, t)]
    # truyền None tường minh cũng y như vậy
    assert _bam_cu(_ra(he, t, nam_sinh_nam=None, nam_sinh_nu=None)) == BAM_MAIN[(he, t)]


def test_khong_nhap_ca_co_y_sai_phai_truot():
    """Ca cố ý sai: nhập một năm sinh thì băm phải khác bản main."""
    assert _bam(db(nam_sinh_nam="甲辰")) != BAM_MAIN[("DB", T)]
    assert _bam(mp(nam_sinh_nu="庚戌")) != BAM_MAIN[("MP", T)]


def _dau_vet(r) -> list:
    """Dấu vết phần mới trong một đầu ra JSON (rỗng = không có)."""
    s = json.dumps(r["muc"], ensure_ascii=False)
    loi = [m for m in ("L5D-HN-09", "L5D-HN-1", "男命", "女命", "\"hai_ben\"") if m in s]
    s2 = json.dumps(r["luan_doan"].get("loi_luan"), ensure_ascii=False)
    loi += [m for m in ("năm sinh bên", "bên bạn", "phía bạn", "Theo năm sinh") if m in s2]
    return loi


def test_khong_nhap_khong_co_dau_vet_phan_moi():
    assert _dau_vet(db()) == [] and _dau_vet(mp()) == []
    assert _dau_vet(db(nam_menh="甲辰")) == [] and _dau_vet(mp(nien_menh="甲辰")) == []
    assert _dau_vet(db(nam_sinh_nam="甲辰", nam_sinh_nu="庚戌")) != []      # ca cố ý sai
    assert _dau_vet(mp(nam_sinh_nam="甲辰", nam_sinh_nu="庚戌")) != []


# ---------- 2. đủ hai năm sinh ----------
def loi_db_hai_ben(r) -> list:
    """Lỗi của đầu ra DB-HN có đủ hai năm sinh: thiếu dòng cung từng bên, thiếu câu so hai cung, số câu áp khác 1."""
    m, loi = r["muc"], []
    xem = {x["ma"]: x for x in m["xem"]}
    for ma, ben in (("L5D-HN-14", "男命"), ("L5D-HN-15", "女命")):
        if ma not in xem or not xem[ma]["noi_dung"] or not xem[ma]["noi_dung"][0].startswith(ben):
            loi.append(f"thiếu dòng cung năm sinh {ben}")
        if ben not in m["vai"] or not m["vi_tri"].get(ben):
            loi.append(f"thiếu vị trí {ben}")
    cau = {c["ma"]: c for c in m["cau"]}
    if not set(CAU_HAI) <= set(cau):
        loi.append("thiếu câu so hai cung")
    ap = [ma for ma in CAU_HAI if cau.get(ma, {}).get("trang_thai") == "ap"]
    if len(ap) != 1:   # 生 / 被生 / 克 / 被克 / 比和 loại trừ nhau, cùng cung tính 比和: đúng một câu áp
        loi.append(f"số câu so hai cung áp = {len(ap)}")
    return loi


@pytest.mark.parametrize("nam,nu", [("甲辰", "庚戌"), ("辛卯", "壬辰"), ("戊子", "丁亥"), ("庚午", "庚午")])
def test_db_du_hai_nam_sinh(nam, nu):
    r = db(nam_sinh_nam=nam, nam_sinh_nu=nu)
    assert loi_db_hai_ben(r) == []
    ap = next(c for c in r["muc"]["cau"] if c["ma"] in CAU_HAI and c["trang_thai"] == "ap")
    ll = r["luan_doan"]["loi_luan"]
    assert any(y["ma"] == ap["ma"] for y in ll["vi_sao"])            # lời mô tả quan hệ ở phần Vì sao
    assert ll["nghieng"] == db()["luan_doan"]["loi_luan"]["nghieng"]   # nhãn trung: không đổi nghiêng tốt / xấu
    assert not any("chưa so" in s for s in r["muc"]["canh_bao"])


def test_db_du_hai_ben_ca_co_y_sai_phai_truot():
    r = db(nam_sinh_nam="甲辰", nam_sinh_nu="庚戌")
    sai = json.loads(json.dumps(r))
    sai["muc"]["xem"] = [x for x in sai["muc"]["xem"] if x["ma"] != "L5D-HN-15"]
    assert "thiếu dòng cung năm sinh 女命" in loi_db_hai_ben(sai)
    sai = json.loads(json.dumps(r))
    for c in sai["muc"]["cau"]:
        if c["ma"] in CAU_HAI:
            c["trang_thai"] = "ap"
    assert "số câu so hai cung áp = 5" in loi_db_hai_ben(sai)
    assert "thiếu câu so hai cung" in loi_db_hai_ben(db(nam_sinh_nam="甲辰"))


NHAN_QH = {"生": "生", "克": "克", "被生": "泄", "被克": "受制"}   # quan hệ cung cửa Hưu → cung năm sinh: nhãn câu; 比和 / 同宫: không câu


def loi_mp_hai_ben(r, ben: tuple) -> list:
    """Lỗi của đầu ra MP-HY: đúng các bên đã nhập có dòng hai_ben; mỗi bên có đúng câu cửa Hưu theo quan hệ hai cung (sinh / khắc /
    rút khí / bị khắc → một câu đúng nhãn; cùng hành khác cung hoặc cùng cung → không câu, như nhà trai / nhà gái); bên chưa nhập
    không có câu nào."""
    from kmdg.l5_minh_phap import qh_cung
    m, loi = r["muc"], []
    hb = {v["vai"]: v for v in m.get("hai_ben", [])}
    huu = next(v["cung"] for v in m["dung"] if v["vai"] == "休门")
    if set(hb) != set(ben):
        loi.append(f"hai_ben {sorted(hb)} ≠ {sorted(ben)}")
    for b in ("男命", "女命"):
        cau = sorted(c["cau"] for c in m["cau"] if c["cau"].startswith("L5M-DT-13:") and c["cau"].endswith(b))
        if b not in hb:
            if cau:
                loi.append(f"{b}: chưa nhập mà có câu {cau}")
            continue
        if hb[b]["cung"] is None:
            loi.append(f"{b}: không có cung")
            continue
        nh = NHAN_QH.get(qh_cung(huu, hb[b]["cung"]))
        can = [f"L5M-DT-13:{nh}{b}"] if nh else []
        if cau != can:
            loi.append(f"{b}: câu {cau} ≠ {can} (cửa Hưu cung {huu}, năm sinh cung {hb[b]['cung']})")
    return loi


@pytest.mark.parametrize("nam,nu", [("甲辰", "庚戌"), ("辛卯", "壬辰"), ("戊子", "丁亥")])
def test_mp_du_hai_nam_sinh(nam, nu):
    r = mp(nam_sinh_nam=nam, nam_sinh_nu=nu)
    assert loi_mp_hai_ben(r, ("男命", "女命")) == []
    assert not any("chưa so" in s for s in r["muc"]["canh_bao"])
    # câu cũ (nhà trai / nhà gái / mối) giữ nguyên
    cu = [c for c in mp()["muc"]["cau"]]
    assert [c for c in r["muc"]["cau"] if not re.search("[男女]命$", c["cau"])] == cu


def test_mp_hai_ben_ca_co_y_sai_phai_truot():
    r = mp(nam_sinh_nam="甲辰", nam_sinh_nu="庚戌")
    co = [c for c in r["muc"]["cau"] if re.search("[男女]命$", c["cau"])]
    assert co   # mẫu có ít nhất một câu năm sinh để làm ca sai
    sai = json.loads(json.dumps(r))                   # xóa câu năm sinh
    sai["muc"]["cau"] = [c for c in sai["muc"]["cau"] if not re.search("[男女]命$", c["cau"])]
    assert loi_mp_hai_ben(sai, ("男命", "女命"))
    sai = json.loads(json.dumps(r))                   # đảo nhãn 生 ↔ 克 (phép đếm cũ không bắt)
    dao = {"生": "克", "克": "生", "泄": "受制", "受制": "泄"}
    for c in sai["muc"]["cau"]:
        mt = re.fullmatch("L5M-DT-13:(生|克|泄|受制)([男女]命)", c["cau"])
        if mt:
            c["cau"] = f"L5M-DT-13:{dao[mt.group(1)]}{mt.group(2)}"
    assert loi_mp_hai_ben(sai, ("男命", "女命"))
    sai = json.loads(json.dumps(mp(nam_sinh_nam="甲辰")))   # câu thừa của bên chưa nhập (bên nữ vắng ở hai_ben)
    sai["muc"]["cau"].append(dict(co[0], cau="L5M-DT-13:生女命"))
    assert any("女命: chưa nhập mà có câu" in x for x in loi_mp_hai_ben(sai, ("男命",)))
    assert loi_mp_hai_ben(mp(), ("男命",))            # không nhập mà đòi có bên nam → phải báo lỗi


def _tim_mp(dieu_kien):
    """(thời điểm, năm sinh, đầu ra) đầu tiên mà cung năm sinh bên nam thỏa dieu_kien(cung Hưu, cung năm sinh)."""
    from kmdg.co_so import LUC_THAP
    for t in sorted({t for _, t in BAM_MAIN}):
        huu = next(v["cung"] for v in X.lap_luan_doan_muc_minh_phap_json(t, "MP-HY")["muc"]["dung"] if v["vai"] == "休门")
        for cc in LUC_THAP:
            r = X.lap_luan_doan_muc_minh_phap_json(t, "MP-HY", nam_sinh_nam=cc)
            if dieu_kien(huu, r["muc"]["hai_ben"][0]["cung"]):
                return t, cc, r
    return None


def test_mp_khac_cung_cung_hanh_khong_gan_sinh_khac():
    """Codex vòng 1 VỪA 2: năm sinh khác cung cửa Hưu nhưng cùng hành (比和) — vẫn có vị trí, không có câu sinh khắc, không cảnh
    báo «cùng cung»."""
    from kmdg.co_so import HANH_CUNG
    x = _tim_mp(lambda h, p: p != h and HANH_CUNG[p] == HANH_CUNG[h])
    assert x is not None
    _, _, r = x
    assert r["muc"]["hai_ben"][0]["cung"] is not None
    assert not [c for c in r["muc"]["cau"] if c["cau"].endswith("男命")]
    assert not any("cùng cung cửa Hưu" in s for s in r["muc"]["canh_bao"])
    assert loi_mp_hai_ben(r, ("男命",)) == []
    sai = json.loads(json.dumps(r))                   # ca cố ý sai: gán một câu sinh cho cặp cùng hành → phép kiểm phải bắt
    sai["muc"]["cau"].append(dict(sai["muc"]["cau"][0], cau="L5M-DT-13:生男命"))
    assert loi_mp_hai_ben(sai, ("男命",))


def test_mp_nhan_bon_chieu_nhu_nha_trai_gai():
    """Bộ nhãn 男命 / 女命 cùng bốn chiều và cùng mức (chắc / chưa chắc, chính / phụ) như 男家 / 女家."""
    from kmdg.l5_minh_phap_dung_than import CAU
    from kmdg.nhan_cau_bang import CHUA_CHAC, NHAN_CAU
    for moi, cu in (("男命", "男家"), ("女命", "女家")):
        for k in ("生", "克", "泄", "受制"):
            a, b = f"L5M-DT-13:{k}{moi}", f"L5M-DT-13:{k}{cu}"
            assert f"{k}{moi}" in CAU["L5M-DT-13"]
            assert NHAN_CAU[a][:3] == NHAN_CAU[b][:3] and (a in CHUA_CHAC) == (b in CHUA_CHAC), a


# ---------- 3. một năm sinh ----------
MOT = [({"nam_sinh_nam": "甲辰"}, "男命", "bên nữ"), ({"nam_sinh_nu": "庚戌"}, "女命", "bên nam")]


def loi_mot_nam(he: str, r, co: str, thieu: str) -> list:
    """Lỗi của đầu ra chỉ có năm sinh một bên (co): DB không có câu so hai cung, chỉ dòng xem của bên co; MP đúng hai_ben / câu của
    bên co, không câu của bên kia; cả hai có lời «chưa có năm sinh {thieu}» ở canh_bao và vi_sao."""
    m, loi = r["muc"], []
    if he == "DB":
        if set(CAU_HAI) & {c["ma"] for c in m["cau"]}:
            loi.append("có câu so hai cung")
        xem = {x["ma"] for x in m["xem"]} & {"L5D-HN-14", "L5D-HN-15"}
        if xem != {"L5D-HN-14" if co == "男命" else "L5D-HN-15"}:
            loi.append(f"dòng xem {sorted(xem)}")
    else:
        loi += loi_mp_hai_ben(r, (co,))
    if not any(f"chưa có năm sinh {thieu} nên chưa so hai bên" in s for s in m["canh_bao"]):
        loi.append("canh_bao thiếu lời chưa có năm sinh bên kia")
    if not any(f"Chưa có năm sinh {thieu} nên chưa so" in y["loi"] for y in r["luan_doan"]["loi_luan"]["vi_sao"]):
        loi.append("vi_sao thiếu lời chưa có năm sinh bên kia")
    return loi


@pytest.mark.parametrize("kw,co,thieu", MOT)
def test_mot_nam_sinh(kw, co, thieu):
    assert loi_mot_nam("DB", db(**kw), co, thieu) == []
    assert loi_mot_nam("MP", mp(**kw), co, thieu) == []


@pytest.mark.parametrize("he,ham", [("DB", db), ("MP", mp)])
def test_mot_nam_sinh_ca_co_y_sai_phai_truot(he, ham):
    kw, co, thieu = MOT[0]
    r = ham(**kw)
    sai = json.loads(json.dumps(r))                   # xóa cảnh báo «chưa có năm sinh bên kia»
    sai["muc"]["canh_bao"] = [s for s in sai["muc"]["canh_bao"] if "chưa so hai bên" not in s]
    assert "canh_bao thiếu lời chưa có năm sinh bên kia" in loi_mot_nam(he, sai, co, thieu)
    sai = json.loads(json.dumps(r))                   # xóa lời ở phần Vì sao
    sai["luan_doan"]["loi_luan"]["vi_sao"] = [y for y in sai["luan_doan"]["loi_luan"]["vi_sao"] if "chưa so" not in y["loi"]]
    assert "vi_sao thiếu lời chưa có năm sinh bên kia" in loi_mot_nam(he, sai, co, thieu)
    assert loi_mot_nam(he, ham(nam_sinh_nam="甲辰", nam_sinh_nu="庚戌"), co, thieu)   # đủ hai bên thì không phải ca một bên


# ---------- 4. vai_ta 男家 / 女家: chỉ đổi chữ ----------
def _bo_phia(s: str) -> str:
    """Trả chữ «phía bạn (x)» / «bên kia (x)» về x (đảo doi_loi)."""
    return re.sub(r"(?:[Pp]hía bạn|[Bb]ên kia) \(((?:nhà|bên) (?:trai|gái|nam|nữ))\)",
                  lambda mt: mt.group(1)[0].upper() + mt.group(1)[1:] if mt.group(0)[0].isupper() else mt.group(1), s)


def loi_phia(goc, moi, phia: str) -> list:
    """Lỗi khi so đầu ra có phía (moi) với không phía (goc): muc / ban / nghiêng phải giữ; bỏ chữ phía thì loi_luan y như goc;
    «phía bạn» chỉ gắn bên của người hỏi, «bên kia» chỉ gắn bên còn lại; không lặp «phía phía»."""
    loi = []
    if goc["muc"] != moi["muc"] or goc["ban"] != moi["ban"]:
        loi.append("luận đoán đổi")
    lg, lm = goc["luan_doan"]["loi_luan"], moi["luan_doan"]["loi_luan"]
    if (lg["nghieng"], lg["tam_thoi"]) != (lm["nghieng"], lm["tam_thoi"]):
        loi.append("nghiêng đổi")
    if json.loads(_bo_phia(json.dumps(lm, ensure_ascii=False))) != lg:
        loi.append("bỏ chữ phía vẫn khác")
    s = json.dumps(lm, ensure_ascii=False).lower()
    ta, kia = (("nhà trai", "bên nam"), ("nhà gái", "bên nữ")) if phia == "男家" else (("nhà gái", "bên nữ"), ("nhà trai", "bên nam"))
    if not any(f"phía bạn ({x})" in s for x in ta) or any(f"phía bạn ({x})" in s for x in kia) \
            or any(f"bên kia ({x})" in s for x in ta):
        loi.append("gán phía sai")
    if "phía phía" in s or "phía bên kia (" in s:
        loi.append("lặp chữ phía")
    return loi


@pytest.mark.parametrize("ham", [db, mp])
@pytest.mark.parametrize("phia", ["男家", "女家"])
def test_vai_ta_chi_doi_chu(ham, phia):
    kw = {"nam_sinh_nam": "甲辰", "nam_sinh_nu": "庚戌"}
    assert loi_phia(ham(**kw), ham(vai_ta=phia, **kw), phia) == []


@pytest.mark.parametrize("ham", [db, mp])
def test_vai_ta_ca_gan_nguoc_phai_truot(ham):
    """Ca cố ý sai: đầu ra của phía nhà gái đem so như phía nhà trai (gán ngược «phía bạn») → phải báo «gán phía sai»."""
    kw = {"nam_sinh_nam": "甲辰", "nam_sinh_nu": "庚戌"}
    assert "gán phía sai" in loi_phia(ham(**kw), ham(vai_ta="女家", **kw), "男家")


def test_vai_ta_ca_co_y_sai_phai_truot():
    assert doi_loi("Nhà trai gặp điềm vui", "男家") == "Phía bạn (nhà trai) gặp điềm vui"
    assert doi_loi("Nhà trai gặp điềm vui", "女家") == "Bên kia (nhà trai) gặp điềm vui"
    assert doi_loi("cung năm sinh bên nữ", "女家") == "cung năm sinh phía bạn (bên nữ)"
    assert doi_loi("Nhà trai gặp điềm vui", "主") == "Nhà trai gặp điềm vui"       # 主 / 客: không đổi chữ
    # Codex vòng 1 NHẸ 2: «phía nhà trai» đi cả cụm, không ra «phía phía bạn (…)»; thử cả hai phía
    s = "Người mai mối nghiêng về phía nhà trai"
    assert doi_loi(s, "男家") == "Người mai mối nghiêng về phía bạn (nhà trai)"
    assert doi_loi(s, "女家") == "Người mai mối nghiêng về bên kia (nhà trai)"
    assert doi_loi("Người mai mối nghiêng về phía nhà gái", "女家") == "Người mai mối nghiêng về phía bạn (nhà gái)"
    kw = {"nam_sinh_nam": "甲辰", "nam_sinh_nu": "庚戌"}
    moi = db(vai_ta="男家", **kw)
    moi["luan_doan"]["loi_luan"]["vi_sao"].append({"loai": "sach", "loi": "Nghiêng về phía phía bạn (nhà trai)"})
    assert "lặp chữ phía" in loi_phia(db(**kw), moi, "男家")   # ca cố ý sai: chữ lặp phải bị bắt
    sai = "Phía bạn (nhà trai) gặp điềm vui; bên kia (nhà gái) khó"
    assert _bo_phia(sai) == "Nhà trai gặp điềm vui; nhà gái khó" != sai


# ---------- 5. đầu vào sai ----------
@pytest.mark.parametrize("ham", [db, mp])
@pytest.mark.parametrize("kw", [{"vai_ta": []}, {"vai_ta": {}}, {"vai_ta": ["男家"]}, {"vai_ta": 1},
                                {"nam_sinh_nam": "甲丑"}, {"nam_sinh_nu": "abc"}, {"nam_sinh_nu": 1984}, {"nam_sinh_nam": "甲"},
                                {"vai_ta": "男"}, {"vai_ta": "nhà trai"}])
def test_dau_vao_sai_bao_value_error(ham, kw):
    with pytest.raises(ValueError, match=next(iter(kw))):   # lời báo có tên tham số
        ham(**kw)


def test_dau_vao_sai_muc_khac():
    with pytest.raises(ValueError, match="chỉ dùng cho mục hôn nhân"):
        X.lap_luan_doan_muc_chuyen_ban_json(T, "DB-JB", nam_sinh_nam="甲辰")
    with pytest.raises(ValueError, match="chỉ dùng cho mục hôn nhân"):
        X.lap_luan_doan_muc_minh_phap_json(T, "MP-QC", nam_sinh_nu="庚戌")
    with pytest.raises(ValueError):
        X.lap_luan_doan_muc_minh_phap_json(T, "MP-QC", vai_ta="男家")
    with pytest.raises(ValueError):
        NguCanhDB(lap_ban("阳", 1, "甲子"), nam_sinh_nu="庚子x")
    # ca cố ý sai: giá trị đúng thì không báo lỗi
    db(nam_sinh_nam="甲辰", vai_ta="女家")
    NguCanhDB(lap_ban("阳", 1, "甲子"), nam_sinh_nu="庚子")


def test_danh_muc_co_co_hon_nhan():
    db_m = {m["ma"]: m for m in X.muc_chuyen_ban_json()}
    mp_m = {m["ma"]: m for m in X.muc_minh_phap_json()}
    assert db_m["DB-HN"]["can_nhap_nam_sinh_hai_ben"] and mp_m["MP-HY"]["can_nhap_nam_sinh_hai_ben"]
    assert db_m["DB-HN"]["vai_ta_phia"] == {"男家": "nhà trai", "女家": "nhà gái"}
    assert [k for k, m in {**db_m, **mp_m}.items() if "can_nhap_nam_sinh_hai_ben" in m] == ["DB-HN", "MP-HY"]


# ---------- 6. ví dụ tác giả TKCM ----------
# (mã bàn, năm sinh nam, năm sinh nữ, cung nam, cung nữ, câu áp, chữ sách)
VI_DU = [
    ("TKCM-011", "甲辰", "庚戌", 4, 9, "L5D-HN-09", "实例二 tr.pdf 201 「男命甲辰壬在4宫，生女命庚9宫」"),
    ("TKCM-013", "壬辰", "辛卯", 2, 3, "L5D-HN-12", "实例四 tr.pdf 205 「赵小姐年命辛在3宫，直克丈夫年命壬所在的坤2宫」"),
    ("TKCM-015", "戊子", "丁亥", 2, 8, "L5D-HN-13", "实例六 tr.pdf 209 「戊子，在坤2宫…丁亥，在艮8宫…均属土，又有比和之意」"),
]


def _nc_vd(ma, nam, nu):
    r = VD[ma]
    return NguCanhDB(lap_ban(r["don"], int(r["cuc"]), r["gio"]), r["nam"], r["thang"], r["ngay"], nam_sinh_nam=nam, nam_sinh_nu=nu)


@pytest.mark.parametrize("ma,nam,nu,cn,cnu,ap,sach", VI_DU)
def test_vi_du_tac_gia(ma, nam, nu, cn, cnu, ap, sach):
    ld = D.luan_doan_muc(_nc_vd(ma, nam, nu), "DB-HN")
    assert {v.cung for v in ld.vi_tri["男命"]} == {cn} and {v.cung for v in ld.vi_tri["女命"]} == {cnu}, sach
    assert [c.ma for c in ld.cau if c.ma in CAU_HAI and c.trang_thai == "ap"] == [ap], sach


def test_vi_du_tac_gia_ca_co_y_sai_phai_truot():
    """Đảo năm sinh hai bên ở 实例二 thì chiều sinh đảo theo: câu áp phải là HN-10, không phải HN-09."""
    ld = D.luan_doan_muc(_nc_vd("TKCM-011", "庚戌", "甲辰"), "DB-HN")
    assert [c.ma for c in ld.cau if c.ma in CAU_HAI and c.trang_thai == "ap"] == ["L5D-HN-10"]


def test_mp_nam_sinh_cung_cung_cua_huu_co_canh_bao():
    """Năm sinh rơi đúng cung cửa Hưu: không có câu (như nhà trai / nhà gái), nhưng phải có cảnh báo nói vì sao."""
    from kmdg.co_so import LUC_THAP
    huu = next(v["cung"] for v in mp()["muc"]["dung"] if v["vai"] == "休门")
    trung = khac = None
    for cc in LUC_THAP:
        r = mp(nam_sinh_nam=cc)
        p = r["muc"]["hai_ben"][0]["cung"]
        if p == huu and trung is None:
            trung = r
        elif p != huu and khac is None:
            khac = r
    assert trung is not None and khac is not None
    assert not [c for c in trung["muc"]["cau"] if c["cau"].endswith("男命")]
    assert any("cùng cung cửa Hưu" in s for s in trung["muc"]["canh_bao"])
    assert not any("cùng cung cửa Hưu" in s for s in khac["muc"]["canh_bao"])   # ca cố ý sai: khác cung thì không cảnh báo
