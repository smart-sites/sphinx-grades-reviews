import pytest

from test_extension import LOADER_URL, build

pytest.importorskip("myst_parser")


def test_myst_markdown(tmp_path):
    result = build(
        tmp_path,
        'extensions.append("myst_parser")\n',
        {"index.md": "# Home\n\n```{grades-reviews} abc123\n```\n\n```{grades-reviews}\n:type: grid\n:key: gk_pub_x\n```\n"},
    )
    assert result.returncode == 0, result.stderr

    home = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
    assert 'data-grades-widget="saved" data-widget-id="abc123"' in home
    assert 'data-grades-widget="grid" data-key="gk_pub_x"' in home
    assert home.count(LOADER_URL) == 1
