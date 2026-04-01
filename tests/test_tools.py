from pathlib import Path

from tools import save_to_txt


def test_save_to_txt_appends_to_file(tmp_path: Path):
    target = tmp_path / "out.txt"
    msg = save_to_txt("hello", filename=str(target))
    assert "Data successfully saved" in msg
    content = target.read_text(encoding="utf-8")
    assert "hello" in content

