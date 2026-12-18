"""AGENTS.md (cho Codex, agy) phải là bản chép của CLAUDE.md, giữ 2 dòng đầu riêng (15/12/2026, quy trình nhiều AI).

Sửa CLAUDE.md trước rồi chép lại; hai tệp lệch thì Codex / agy đọc quy tắc cũ.
Mỗi phép có ca cố ý sai phải trượt (CLAUDE.md chung "Kiểm chứng trước khi báo").
"""
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
SO_DONG_DAU_RIENG = 2


def loi_agents(agents: str, claude: str) -> list[str]:
    dong_a = agents.splitlines()
    if not dong_a or not dong_a[0].startswith("<!--"):
        return ["AGENTS.md thiếu dòng chú thích đầu (bản chép của CLAUDE.md)"]
    if dong_a[SO_DONG_DAU_RIENG:] != claude.splitlines():
        return ["AGENTS.md lệch CLAUDE.md từ dòng 3: chép lại nguyên văn CLAUDE.md"]
    return []


def test_agents_khop_claude():
    a, c = GOC / "AGENTS.md", GOC / "CLAUDE.md"
    if not (a.exists() and c.exists()):
        pytest.skip("không có AGENTS.md / CLAUDE.md (bản chép tạm)")
    assert loi_agents(a.read_text(encoding="utf-8"), c.read_text(encoding="utf-8")) == []


def test_ca_co_y_sai_bi_bat():
    claude = "# A\n- quy tắc 1\n"
    dung = "<!-- chép -->\n\n" + claude
    assert loi_agents(dung, claude) == []
    assert loi_agents("<!-- chép -->\n\n# A\n- quy tắc cũ\n", claude)  # lệch nội dung
    assert loi_agents("<!-- chép -->\n\n# A\n", claude)  # thiếu dòng
    assert loi_agents("# A\n- quy tắc 1\n", claude)  # mất dòng chú thích đầu
