"""Grades.com reviews for Sphinx: a ``grades-reviews`` directive that shows a Grades.com review widget.

.. code-block:: rst

    .. grades-reviews:: WIDGET_ID

    .. grades-reviews::
       :type: carousel
       :key: gk_pub_...
       :theme: dark
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective

from .widget import LOADER_URL, WidgetError, render_loader, render_widget

__version__ = "1.0.0"

__all__ = ["LOADER_URL", "GradesReviewsDirective", "render_loader", "render_widget", "setup", "__version__"]

_MARK = "data-grades-widget="


def _any_option() -> Any:
    return directives.unchanged


class GradesReviewsDirective(SphinxDirective):
    """One empty element for the widget, in HTML output; other builders skip it."""

    has_content = False
    required_arguments = 0
    optional_arguments = 1
    final_argument_whitespace = False
    # Every option is a widget setting, so any option name is allowed.
    option_spec = defaultdict(_any_option, {"type": directives.unchanged, "key": directives.unchanged})

    def run(self) -> list[nodes.Node]:
        options: dict[str, Any] = {}

        for name, value in self.options.items():
            text = (value or "").strip()
            options[name] = True if text in ("", "true") else False if text == "false" else text

        if self.arguments:
            options.setdefault("widget", self.arguments[0])

        default = getattr(self.config, "grades_reviews_widget", "")

        if default and not any(options.get(name) for name in ("widget", "key", "publishableKey", "publishable-key")):
            options["widget"] = default

        try:
            html = render_widget(options)
        except WidgetError as error:
            raise self.error(str(error))

        return [nodes.raw("", html, format="html")]


def _add_loader(app: Sphinx, pagename: str, templatename: str, context: dict, doctree: Any) -> None:
    """Adds the loader script to the pages that have a widget."""
    if doctree is None or not app.config.grades_reviews_loader:
        return

    if any(_MARK in node.astext() for node in doctree.findall(nodes.raw)):
        app.add_js_file(LOADER_URL, defer="defer")


def setup(app: Sphinx) -> dict[str, Any]:
    # The widget a bare ".. grades-reviews::" shows: a saved widget id or a publishable key.
    app.add_config_value("grades_reviews_widget", "", "html")
    # Set to False when the theme already loads https://app.grades.com/embed/widget.js.
    app.add_config_value("grades_reviews_loader", True, "html")
    app.add_directive("grades-reviews", GradesReviewsDirective)
    app.connect("html-page-context", _add_loader)

    return {"version": __version__, "parallel_read_safe": True, "parallel_write_safe": True}
