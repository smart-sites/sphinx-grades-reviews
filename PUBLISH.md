# Publishing sphinx-grades-reviews

Releases go to PyPI through trusted publishing (`.github/workflows/publish.yml`, GitHub environment `pypi`). No API
token is stored anywhere.

## 1. First release only: add the PyPI pending publisher

Signed in at https://pypi.org/manage/account/publishing/ > "Add a new pending publisher" > GitHub:

| Field | Value |
|---|---|
| PyPI Project Name | `sphinx-grades-reviews` |
| Owner | `smart-sites` |
| Repository name | `sphinx-grades-reviews` |
| Workflow name | `publish.yml` |
| Environment name | `pypi` |

## 2. Tag the release

The tag must match `__version__` in `src/sphinx_grades_reviews/__init__.py` (the workflow checks it).

```bash
git tag v1.0.0 && git push origin v1.0.0
```

Then check https://github.com/smart-sites/sphinx-grades-reviews/actions and
https://pypi.org/project/sphinx-grades-reviews/.

## Where it is listed

Nothing to submit. PyPI lists the package under the classifiers `Framework :: Sphinx :: Extension` and
`Topic :: Documentation :: Sphinx` (https://pypi.org/search/?c=Framework+%3A%3A+Sphinx+%3A%3A+Extension), which is
where Sphinx's own documentation sends people who look for third-party extensions.
