"""Builds the Grades.com widget element.

Same embed contract as the Grades.com embed code: one empty element with data- attributes and the loader script
https://app.grades.com/embed/widget.js, which fills every element it finds.
"""

from __future__ import annotations

import html
import re
from typing import Mapping, Optional, Union

LOADER_URL = "https://app.grades.com/embed/widget.js"

_NAME = re.compile(r"^[a-z][a-z0-9-]{0,40}$")
_TYPE = re.compile(r"^[a-z]{1,30}$")
_REF = re.compile(r"^[A-Za-z0-9_-]{1,120}$")
_SETTING = re.compile(r"""([A-Za-z][\w-]*)(?:=(?:"([^"]*)"|'([^']*)'|(\S+)))?""")

Setting = Union[str, int, float, bool, None]


class WidgetError(ValueError):
    """A widget with no id or key, or with characters an id, key or type never has."""


def _attribute_name(name: str) -> str:
    """camelCase or snake_case to a data attribute name: showRatingWord -> show-rating-word."""
    return re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name).replace("_", "-").lower()


def parse_settings(text: str) -> dict[str, Setting]:
    """'widget=abc theme="dark" show-rating-word' to widget options."""
    options: dict[str, Setting] = {}

    for match in _SETTING.finditer(text or ""):
        name = match.group(1)
        value = next((group for group in match.groups()[1:] if group is not None), None)

        if value is None or value == "true":
            options[name] = True
        elif value == "false":
            options[name] = False
        else:
            options[name] = value

    return options


def widget_attributes(options: Optional[Mapping[str, Setting]] = None) -> tuple[str, list[tuple[str, str]]]:
    """The widget element as a tag name and its data- attributes, in order."""
    extra = dict(options or {})

    widget = extra.pop("widget", None)
    key = extra.pop("key", None) or extra.pop("publishableKey", None) or extra.pop("publishable-key", None)
    for name in ("publishableKey", "publishable-key", "publishable_key"):
        extra.pop(name, None)
    layout = extra.pop("type", None)

    widget = str(widget) if widget not in (None, "", True, False) else None
    key = str(key) if key not in (None, "", True, False) else None

    # A value starting with gk_ is a publishable key rather than a saved widget id.
    if widget and widget.startswith("gk_") and not key:
        key, widget = widget, None

    if not widget and not key:
        raise WidgetError(
            "Grades.com reviews: give a widget id (widget=...) or a publishable key (key=gk_pub_...)."
        )

    layout = str(layout) if layout not in (None, "", True, False) else ("saved" if widget else "carousel")

    if not _TYPE.match(layout):
        raise WidgetError(f'Grades.com reviews: "{layout}" is not a widget type such as "carousel".')

    for name, value in (("widget", widget), ("key", key)):
        if value is not None and not _REF.match(value):
            raise WidgetError(f'Grades.com reviews: the {name} "{value}" has characters a widget id or key never has.')

    attributes: list[tuple[str, str]] = [("grades-widget", layout)]

    if key:
        attributes.append(("key", key))
    if widget:
        attributes.append(("widget-id", widget))

    for raw_name, value in extra.items():
        if value is None or value is False or isinstance(value, (dict, list, tuple, set)):
            continue

        name = _attribute_name(str(raw_name))
        text = "true" if value is True else str(value)

        if not _NAME.match(name) or len(text) > 500:
            continue
        if any(existing == name for existing, _ in attributes):
            continue

        attributes.append((name, text))

    # The rating pill sits inside a line of text.
    tag = "span" if layout == "pill" else "div"

    return tag, [(f"data-{name}", value) for name, value in attributes]


def render_widget(options: Optional[Mapping[str, Setting]] = None) -> str:
    """The widget element as HTML: a single empty element."""
    tag, attributes = widget_attributes(options)
    data = "".join(f' {name}="{html.escape(value, quote=True)}"' for name, value in attributes)

    return f'<{tag} class="grades-widget"{data}></{tag}>'


def render_loader() -> str:
    """The loader script tag as HTML."""
    return f'<script src="{LOADER_URL}" defer></script>'
