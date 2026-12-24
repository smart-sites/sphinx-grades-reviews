# Grades.com reviews for Sphinx

Show your Google reviews and reviews from other sites on a Sphinx site with a [Grades.com](https://www.grades.com)
review widget. Add the extension, write one directive in a page, and new reviews appear on their own, with no
rebuild.

The directive writes one empty element, and the extension adds the Grades.com script to the pages that have a
widget; the script fills the element. It applies to HTML builders; other builders (LaTeX, text and so on) skip it.
It works with any theme and with MyST Markdown.

## Layouts

Choose the design in Grades.com; the directive shows whichever one you pick:

- Rating badge
- Review button
- Carousel
- Grid
- List with replies
- Spotlight quote
- Floating badge

See them all at [grades.com/widgets](https://www.grades.com/widgets).

## Requirements

- Sphinx 6 or later, Python 3.9 or later
- A Grades.com plan with Review Widgets (Starter and up; new accounts get a 14-day free trial)

## Install

```sh
pip install sphinx-grades-reviews
```

Add it to `conf.py`:

```python
extensions = ["sphinx_grades_reviews"]
```

## Get your widget code

1. In Grades.com, open [my.grades.com > Review Widgets](https://my.grades.com/review-widgets).
2. Choose a design, adjust it and save it.
3. Copy the widget id from the embed code (`data-widget-id="..."`).

## Use it

In reStructuredText:

```rst
What our customers say
----------------------

.. grades-reviews:: YOUR_WIDGET_ID
```

In MyST Markdown:

````md
```{grades-reviews} YOUR_WIDGET_ID
```
````

If your embed code has a publishable key (`data-key="gk_pub_..."`) instead of a widget id, give the layout and the
key. Any other setting in the embed code can be given as an option, without the `data-` prefix:

```rst
.. grades-reviews::
   :type: carousel
   :key: gk_pub_...
   :theme: dark
   :show-rating-word:
```

| Option | What it does |
| --- | --- |
| the argument, or `:widget:` | The saved widget id from Grades.com. Shows the widget with all its saved settings. |
| `:key:` | A publishable website key, for a widget described by `:type:` and settings. |
| `:type:` | The layout, such as `carousel`, `grid`, `list` or `badge`. Defaults to `saved` with a widget id and `carousel` with a key. |
| anything else | Becomes a `data-` setting of the widget, such as `:theme: dark`. An option without a value means `true`. |

A directive with neither a widget id nor a key is a build error that names the file and line (a failed build with
`-W`), instead of an empty space on the page.

## Configuration

```python
# conf.py
# The widget a bare ".. grades-reviews::" shows.
grades_reviews_widget = "YOUR_WIDGET_ID"
# Set to False when your theme already loads https://app.grades.com/embed/widget.js.
grades_reviews_loader = True
```

## Privacy and security

The extension needs no API key. A widget id or a publishable key only reads public reviews. Only `data-` attributes
are written, and their values are escaped. The visitor's browser loads the widget from app.grades.com; if your site
uses a Content-Security-Policy, allow `script-src https://app.grades.com` and `frame-src https://app.grades.com`.

## Tests

```sh
pip install -e . pytest
pytest
```

The tests check the markup and build small Sphinx projects with `sphinx -W` (HTML and text builders).

## Support

- Widgets: [grades.com/widgets](https://www.grades.com/widgets)
- Help: support@grades.com
- Bugs: [GitHub issues](https://github.com/smart-sites/sphinx-grades-reviews/issues)

## License

MIT; see `LICENSE`. The widget loaded from app.grades.com is part of the Grades.com service and is covered by the
[Grades.com Terms](https://www.grades.com/terms), not by this license.
