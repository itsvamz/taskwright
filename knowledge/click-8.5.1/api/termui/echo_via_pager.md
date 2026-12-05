---
type: "Python Function"
title: "click.echo_via_pager"
description: "This function takes a text and shows it via an environment specific pager on stdout."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L367"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.echo_via_pager

Function in `src/click/termui.py` (line 367).

```python
def echo_via_pager(text_or_generator: cabc.Iterable[str] | t.Callable[[], cabc.Iterable[str]] | str, color: bool | None=None) -> None
```

## Docstring

This function takes a text and shows it via an environment specific
pager on stdout.

.. versionchanged:: 3.0
   Added the `color` flag.

:param text_or_generator: the text to page, or alternatively, a
                          generator emitting the text to page.
:param color: controls if the pager supports ANSI colors or not.  The
              default is autodetection.
