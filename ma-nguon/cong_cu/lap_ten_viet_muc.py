# -*- coding: utf-8 -*-
"""Lập bảng đối chiếu tên tiếng Việt + nhóm việc của 123 mục dụng thần với bản dịch (hợp đồng ghép web mục 3 điều 9).

Tên, nhóm, cụm gần trùng, ghi chú phân biệt: kmdg/danh_muc.py (anh Dũng duyệt 09/11/2026, nguồn duy nhất).
Tên theo bản dịch: tìm dòng tiêu đề trong van-ban-sach/CQ/CQ.dich.md có tên Hán của mục (giản thể hoặc phồn thể);
không thấy ở thân bài thì lấy mục lục; quyển 13 không ghi chữ Hán thì khớp tay (TIEU_DE_TAY).
Ghi bao-cao/TEN_VIET_MUC_DE_XUAT_2026-11-09.csv và .md; kiểm đủ 123 mục, không trùng tên, mỗi mục đúng một nhóm.
"""
import csv
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "ma-nguon"))
from kmdg.danh_muc import GAN_TRUNG, NHOM_VIEC, PHAN_BIET, TEN_VIET  # noqa: E402
from kmdg.l5_dung_than import MUC  # noqa: E402

RA = GOC / "bao-cao" / "TEN_VIET_MUC_DE_XUAT_2026-11-09"
PHON = str.maketrans(
    "军贼来胜败谒举乡会远虚实归迁觐见调计贤处访请荐馆应遗谋陆预财贸伙开货脱贷讨债丰岁医难鸟鸣梦长盗词讼审嘱"
    "状轻缓领宠买选产坟涨种谷窑无骡驴车为补恶员书纳临责问亡疋药试托迟马贵",
    "軍賊來勝敗謁舉鄉會遠虛實歸遷覲見調計賢處訪請薦館應遺謀陸預財貿夥開貨脫貸討債豐歲醫難鳥鳴夢長盜詞訟審囑"
    "狀輕緩領寵買選產墳漲種穀窯無騾驢車為補惡員書納臨責問亡疋藥試託遲馬貴")
# chữ có hai dạng phồn thể tùy nghĩa: thử cả hai
PHON_2 = str.maketrans("升干后遗", "陞幹後遣")
# Quyển 13 (tr.pdf 73–75): tiêu đề thân bài trong bản dịch không ghi chữ Hán → khớp tay theo tiêu đề tiếng Việt
TIEU_DE_TAY = {
    "DT-ZM": "Chiêm la, ngựa, lừa, xe, thuyền đi lạc", "DT-NY": "Chiêm trâu bò, dê đi lạc",
    "DT-SF": "Chiêm vật mất có tìm được không", "DT-HW": "Chiêm người nào là kẻ trộm",
    "DT-CF": "Chiêm vật bị trộm giấu ở phương nào", "DT-BH": "Chiêm bắt trộm có bắt được không",
    "DT-YB": "Chiêm ứng binh (đầu quân) có nên ứng không", "DT-DM": "Chiêm ứng binh có được ngựa không",
    "DT-DU": "Chiêm đường đi cát hung", "DT-SU": "Chiêm trọ quán cát hung",
    "DT-YU": "(Xem mưa tạnh)",  # quyển 12 tr.pdf 70: tiêu đề do bản dịch đặt trong ngoặc; mục lục bản dịch "Xem mưa"
    "DT-LQ": "Chiêm có người đến mời có nên đi không", "DT-QD": "Chiêm cầu đất (đất mộ) có được không, cát hay không",
    # Quyển 32 (L5c): sách không có tiêu đề riêng cho 5 chủ đề 「八将会门」 → cả 5 mục khớp tiêu đề thiên thượng của bài phú
    **dict.fromkeys(("DT-TT", "DT-XB", "DT-ZJ", "DT-KJ", "DT-BU"), "Vũ Hầu Huyền Cơ Phú (武侯玄機賦), thượng thiên"),
    # Quyển 33 (L5c lượt 2): 3 mục chung tiêu đề trung thiên (dòng tiêu đề bản dịch viết hoa, không in đậm)
    **dict.fromkeys(("DT-VB", "DT-VC", "DT-VS"), "VŨ HẦU HUYỀN CƠ PHÚ (武侯玄機賦) — TRUNG THIÊN"),
    # Quyển 35 (L5c lượt 4): DT-YQ gồm câu 八门 và 九星 → khớp tiêu đề 八门主事; DT-ZK (tên 九星主事) tìm theo tên
    "DT-YQ": "Bát môn chủ sự (八门主事)",
}
CHUNG_TIEU_DE = {"L5c-32", "L5c-33"}  # đợt có nhiều mục chung một tiêu đề trong bản dịch

# Ghi chú đối chiếu bản dịch (chỉ cho bảng duyệt). Tên, nhóm, cụm gần trùng, phân biệt: kmdg/danh_muc.py (đã duyệt).
GHI_CHU = {
    'DT-BE': 'mục chung về bệnh',
    'DT-KC': 'mục chung về thi cử',
    'DT-SW': 'mục chung về mất đồ',
    'DT-CY': 'sách in 差遗, bản dịch hiểu là 差遣',
    'DT-CS': 'mục chung về kiện tụng',
    'DT-XQ': '后 = 後 (sau khi), theo thân bài bản dịch dòng 1898; mục lục bản dịch dòng 210 lại dịch "tuyển hậu" (后 = hoàng hậu) — cần anh chốt',
    'DT-YU': 'mục chung về mưa (quyển 12); tiêu đề "(Xem mưa tạnh)" do bản dịch tự đặt, mục lục ghi "Xem mưa"',
    'DT-BT': 'trùng việc với DT-BW 占捕亡; thêm đuôi để tên không trùng',
    'DT-ZM': '疋: bản dịch cho là chữ thừa hoặc lượng từ',
    'DT-HW': 'gần trùng DT-HD 占何人盗',
    'DT-BH': 'sách in 补, bản dịch hiểu là 捕',
    'DT-QD': '"đất mộ" là cách hiểu của bản dịch',
    **dict.fromkeys(('DT-TT', 'DT-XB', 'DT-ZJ', 'DT-KJ', 'DT-BU'),
                    'quyển 32: 64 đoạn 「X会Y门」, mỗi đoạn lời theo 5 chủ đề; tên mục do Claude đặt (L5c lượt 1a 09/11/2026)'),
    **dict.fromkeys(('DT-VB', 'DT-VC', 'DT-VS'),
                    'quyển 33: phú binh pháp chia 3 mục (本宫 / cách / 三胜); tên mục do Claude đặt (L5c lượt 2 09/11/2026)'),
    'DT-YQ': 'câu 「右八门最怕迫制…」 tr.pdf 214 và 「右九星有气而合奇门…」 tr.pdf 215; tên mục do Claude đặt (L5c lượt 4 09/11/2026)',
    'DT-ZK': 'câu 「凡征战…利为主 / 客」 của 9 sao tr.pdf 214–215; tên mục do Claude đặt (L5c lượt 4 09/11/2026)',
}


def tim_ban_dich(dong: list, ten: str, ma: str = "") -> tuple:
    """(số dòng, tiêu đề) đầu tiên có tên Hán (giản/phồn) ở thân bài; không có thì ở mục lục (dòng < 260)."""
    if ma in TIEU_DE_TAY:
        s = f"**{TIEU_DE_TAY[ma]}**"
        return next(((i, s) for i, d in enumerate(dong, 1) if i >= 260 and d.strip() in (s, TIEU_DE_TAY[ma])), (None, ""))
    loi = ten.removeprefix("又")
    goc = {loi, loi.removeprefix("占"), loi.replace("病吉凶", "病吉[凶]")}
    khoa = goc | {k.translate(PHON) for k in goc} | {k.translate(PHON).translate(PHON_2) for k in goc}
    khoa |= {k.translate(PHON_2).translate(PHON) for k in goc}
    than, muc_luc = None, None
    for i, d in enumerate(dong, 1):
        s = d.strip()
        if not s or s.startswith(">") or len(s) > 200:
            continue
        if not any(re.search(rf"[(（]{re.escape(k)}\s*(?:[)）]|–|-)", s) for k in khoa):
            continue
        if i < 260:
            muc_luc = muc_luc or (i, s)
        elif re.match(r"^(\*\*|#+ |CHIÊM|XEM|Chiêm|Xem|Lại)", s):
            than = than or (i, s)
    return than or muc_luc or (None, "")


def kiem() -> list:
    """Lỗi của danh_muc so với MUC: mã lệch, tên trùng, mục thiếu/thừa/ở hai nhóm, cụm gần trùng thiếu ghi chú."""
    loi = []
    if set(TEN_VIET) != set(MUC):
        loi.append(f"mã lệch MUC: thiếu {set(MUC) - set(TEN_VIET)}, thừa {set(TEN_VIET) - set(MUC)}")
    ten = list(TEN_VIET.values())
    if len(set(ten)) != len(ten):
        loi.append(f"tên trùng: {sorted({t for t in ten if ten.count(t) > 1})}")
    ds = [m for v in NHOM_VIEC.values() for m in v]
    if sorted(ds) != sorted(MUC):
        loi.append("nhóm: mục thiếu, thừa hoặc ở hai nhóm")
    trong_cum = [m for c in GAN_TRUNG for m in c]
    if len(set(trong_cum)) != len(trong_cum) or set(trong_cum) != set(PHAN_BIET) or not set(PHAN_BIET) <= set(MUC):
        loi.append("cụm gần trùng: mục ở hai cụm, hoặc PHAN_BIET không đúng các mục trong cụm")
    return loi


def lap_bang(dong: list) -> tuple:
    """(hàng bảng, lỗi): mỗi mục kèm tiêu đề trong bản dịch."""
    nhom_cua = {m: n for n, ds in NHOM_VIEC.items() for m in ds}
    loi, hang = kiem(), []
    for ma in (m for ds in NHOM_VIEC.values() for m in ds):
        m = MUC[ma]
        so, bd = tim_ban_dich(dong, m.ten, m.ma)
        if not bd:
            loi.append(f"{m.ma}: không thấy tên trong bản dịch")
        bd = re.sub(r"^\*\*|\*\*$|^#+ ", "", bd).strip()
        hang.append({"ma": m.ma, "ten_han": m.ten, "dot": m.dot, "tr_pdf": m.trang, "ten_ban_dich": bd,
                     "dong_ban_dich": so or "", "ten_viet": TEN_VIET[m.ma], "nhom_viec": nhom_cua[m.ma],
                     "phan_biet": PHAN_BIET.get(m.ma, ""), "ghi_chu": GHI_CHU.get(m.ma, "")})
    return hang, loi


def main():
    dong = (GOC / "van-ban-sach" / "CQ" / "CQ.dich.md").read_text(encoding="utf-8").splitlines()
    hang, loi = lap_bang(dong)
    with open(RA.with_suffix(".csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hang[0]))
        w.writeheader()
        w.writerows(hang)
    md = [f"# Tên tiếng Việt và nhóm việc cho {len(MUC)} mục dụng thần (anh Dũng duyệt 09/11/2026; 5 mục quyển 32 thêm ở L5c "
          "lượt 1a, 3 mục quyển 33 ở lượt 2, chưa duyệt tên)", "",
          "Sinh bởi `ma-nguon/cong_cu/lap_ten_viet_muc.py` từ `ma-nguon/kmdg/danh_muc.py` (nguồn duy nhất). Dùng cho thẻ "
          "chọn việc trên web (GHEP_WEB_TRACH_NHAT.md mục 3 điều 9), qua `xuat_json.muc_json()`.", "",
          "Cách đặt tên: ngắn, lời thường, bám bản dịch `van-ban-sach/CQ/CQ.dich.md`; bỏ chữ \"Xem/Chiêm\" đầu tên vì "
          "giao diện đã có bước \"Việc cần xem\". Cột \"Theo bản dịch\" ghi tiêu đề trong bản dịch (số dòng) để đối chiếu. "
          "Anh chốt: DT-XQ theo thân bài (后 = 後); 16 nhóm; mục gần trùng giữ đủ thẻ, xếp cạnh nhau, có ghi chú phân biệt.",
          "", "## Nhóm việc", ""]
    for n, ds in NHOM_VIEC.items():
        md.append(f"- **{n}** ({len(ds)}): " + ", ".join(TEN_VIET[m] for m in ds))
    md += ["", "## Mục gần trùng việc: giữ đủ thẻ, xếp cạnh nhau, hiện ghi chú phân biệt", ""]
    for cum in GAN_TRUNG:
        md.append("- " + " · ".join(f"{m} {MUC[m].ten} ({MUC[m].dot}) \"{TEN_VIET[m]}\"" for m in cum))
        md += [f"  - {m}: {PHAN_BIET[m]}" for m in cum]
    md += ["", f"## Bảng đủ {len(MUC)} mục", "", "| Mã | Tên Hán | Đợt | tr.pdf | Theo bản dịch (dòng) | Tên tiếng Việt | Nhóm | Ghi chú |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for h in hang:
        md.append(f"| {h['ma']} | {h['ten_han']} | {h['dot']} | {h['tr_pdf']} | {h['ten_ban_dich']} ({h['dong_ban_dich']}) "
                  f"| **{h['ten_viet']}** | {h['nhom_viec']} | {h['ghi_chu']} |")
    RA.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(hang)} mục, {len(NHOM_VIEC)} nhóm -> {RA}.csv / .md")
    for l in loi:
        print("LỖI:", l)
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
