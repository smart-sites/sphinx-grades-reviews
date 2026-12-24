import subprocess
import sys
from pathlib import Path

import pytest

from sphinx_grades_reviews import LOADER_URL, render_widget
from sphinx_grades_reviews.widget import WidgetError, widget_attributes


def test_saved_widget():
    assert render_widget({"widget": "abc123"}) == (
        '<div class="grades-widget" data-grades-widget="saved" data-widget-id="abc123"></div>'
    )


def test_escapes_values():
    assert 'data-accent="&quot;&gt;&lt;script&gt;"' in render_widget({"widget": "w1", "accent": '"><script>'})


@pytest.mark.parametrize("options", [{}, {"widget": "a b"}, {"widget": "w1", "type": "Carousel!"}])
def test_invalid_widgets_raise(options):
    with pytest.raises(WidgetError):
        widget_attributes(options)


def build(tmp_path: Path, conf: str, pages: dict, builder: str = "html") -> subprocess.CompletedProcess:
    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        'project = "Test"\nextensions = ["sphinx_grades_reviews"]\nhtml_theme = "basic"\n' + conf, encoding="utf-8"
    )
    for name, text in pages.items():
        (source / name).write_text(text, encoding="utf-8")

    return subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", builder, "-W", "-q", str(source), str(tmp_path / "out")],
        capture_output=True,
        text=True,
    )


INDEX = """Home
====

.. toctree::

   plain

.. grades-reviews:: abc123

.. grades-reviews::
   :type: grid
   :key: gk_pub_x
   :theme: dark
   :show-rating-word:

.. grades-reviews::
"""

PLAIN = "Plain\n=====\n\nNo widget here.\n"


def test_real_sphinx_build(tmp_path):
    result = build(tmp_path, 'grades_reviews_widget = "site_default"\n', {"index.rst": INDEX, "plain.rst": PLAIN})
    assert result.returncode == 0, result.stderr

    home = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
    assert '<div class="grades-widget" data-grades-widget="saved" data-widget-id="abc123"></div>' in home
    assert (
        '<div class="grades-widget" data-grades-widget="grid" data-key="gk_pub_x" data-theme="dark" '
        'data-show-rating-word="true"></div>'
    ) in home
    assert 'data-widget-id="site_default"' in home
    assert home.count(LOADER_URL) == 1
    assert "defer" in home[home.index(LOADER_URL) - 40 : home.index(LOADER_URL) + len(LOADER_URL) + 40]

    plain = (tmp_path / "out" / "plain.html").read_text(encoding="utf-8")
    assert LOADER_URL not in plain


def test_no_loader_when_turned_off(tmp_path):
    result = build(tmp_path, "grades_reviews_loader = False\n", {"index.rst": "Home\n====\n\n.. grades-reviews:: abc123\n"})
    assert result.returncode == 0, result.stderr

    home = (tmp_path / "out" / "index.html").read_text(encoding="utf-8")
    assert 'data-widget-id="abc123"' in home
    assert LOADER_URL not in home


def test_a_widget_without_an_id_is_a_build_error(tmp_path):
    result = build(tmp_path, "", {"index.rst": "Home\n====\n\n.. grades-reviews::\n"})
    assert result.returncode != 0
    assert "give a widget id" in result.stderr


def test_other_builders_skip_the_widget(tmp_path):
    result = build(tmp_path, "", {"index.rst": "Home\n====\n\n.. grades-reviews:: abc123\n"}, builder="text")
    assert result.returncode == 0, result.stderr
    assert "grades" not in (tmp_path / "out" / "index.txt").read_text(encoding="utf-8")
