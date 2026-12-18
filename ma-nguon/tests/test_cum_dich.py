# -*- coding: utf-8 -*-
"""DX2: cụm dịch có 1 trang đệm; bản dịch bù câu vắt cụm đã chèn đủ (rà soát 08/11/2026, P2)."""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]


def _nap(ten, tep):
    spec = importlib.util.spec_from_file_location(ten, tep)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


api = _nap("doc_sach_api", GOC / "cong-cu-ai" / "doc_sach_api.py")
bu = _nap("dich_bu_cau_vat_cum", GOC / "ma-nguon" / "cong_cu" / "dich_bu_cau_vat_cum.py")


@pytest.mark.parametrize("ma", api.SACH_DICH)
def test_cum_dich_co_trang_dem(ma):
    khong = api.viec_trich([ma], api.TRANG_MOI_CUM_DICH, 0)
    co = api.viec_trich([ma], api.TRANG_MOI_CUM_DICH, api.TRANG_DEM_DICH)
    assert api.TRANG_DEM_DICH == 1
    # id cụm không đổi (việc cũ trong viec.jsonl vẫn khớp), và trùng với các cụm đã gửi dịch
    assert [v["id"] for v in co] == [v["id"] for v in khong]
    da_gui = [json.loads(l)["id"] for l in (api.KQ / "dich" / "viec.jsonl").read_text(encoding="utf-8").splitlines()
              if l.strip() and json.loads(l)["ma"] == ma]
    assert sorted(v["id"] for v in co) == sorted(da_gui)
    for i, (a, b) in enumerate(zip(co, khong)):
        assert a["van_ban"].startswith(b["van_ban"])
        if i + 1 < len(co):
            dem = a["van_ban"][len(b["van_ban"]):]
            assert dem.startswith("\n" + api.DAU_TRANG_DEM + "\n")
            dau_sau = re.split(r"\n(?=<!-- )", khong[i + 1]["van_ban"])[0]
            assert dem.endswith(dau_sau)  # trang đệm = đúng trang đầu cụm sau
            assert len(a["trang"]) == len(re.findall(r"^<!-- .*trang-pdf \d+", b["van_ban"], flags=re.M))
        else:
            assert a == b  # cụm cuối không có trang đệm


def test_trich_nhap_khong_doi():
    """Cụm trích nháp (10 trang) giữ nguyên cách cũ, không đệm."""
    assert all("trang" not in v and api.DAU_TRANG_DEM not in v["van_ban"] for v in api.viec_trich(["CQ"]))


def test_ghep_bo_trang_dem(tmp_path, monkeypatch):
    thu = tmp_path / "ket-qua" / "dich"
    thu.mkdir(parents=True)
    (tmp_path / "vb" / "X").mkdir(parents=True)
    (thu / "viec.jsonl").write_text(json.dumps({"id": "X_c0001", "ma": "X", "trang": [1, 2]}) + "\n", encoding="utf-8")
    trang = [{"trang_pdf": p, "trang_in": "?", "ban_dich": f"dịch {p}", "ghi_chu": ""} for p in (1, 2, 3)]
    (thu / "xong.jsonl").write_text(json.dumps({"id": "X_c0001", "ket_qua": {"trang": trang}}) + "\n", encoding="utf-8")
    monkeypatch.setattr(api, "KQ", tmp_path / "ket-qua")
    monkeypatch.setattr(api, "VB", tmp_path / "vb")
    api.ghep("dich")
    t = (tmp_path / "vb" / "X" / "X.dich.md").read_text(encoding="utf-8")
    assert "trang-pdf 2" in t and "trang-pdf 3" not in t


def test_dich_bu_du_va_dung_cho():
    r = subprocess.run([sys.executable, str(GOC / "ma-nguon" / "cong_cu" / "dich_bu_cau_vat_cum.py"), "kiem"],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr


def test_go_khoi_cu_chay_lai_khong_trung():
    t = "<!-- A | trang-pdf 1 -->\nx\n\n" + bu.TIEN_TO_KHOI + ", tr.pdf 1→2):** 「甲」 — a\n\n<!-- A | trang-pdf 2 -->\ny\n"
    assert bu.TIEN_TO_KHOI not in bu.go_khoi_cu(t)
    assert bu.go_khoi_cu(t) == "<!-- A | trang-pdf 1 -->\nx\n\n<!-- A | trang-pdf 2 -->\ny\n"


def test_k10_cq_52_53_du_cau():
    d = (GOC / "van-ban-sach" / "CQ" / "CQ.dich.md").read_text(encoding="utf-8")
    i = d.index("<!-- CQ | trang-pdf 53 |")
    assert "得凶格者凶" in d[i - 900:i] and "cách hung" in d[i - 900:i]
