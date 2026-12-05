---
type: "Python Function"
title: "click.confirm"
description: "Prompts for confirmation (yes/no question)."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L289"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.confirm

Function in `src/click/termui.py` (line 289).

```python
def confirm(text: str, default: bool | None=False, abort: bool=False, prompt_suffix: str=': ', show_default: bool=True, err: bool=False) -> bool
```

## Docstring

Prompts for confirmation (yes/no question).

If the user aborts the input by sending a interrupt signal this
function will catch it and raise a :exc:`Abort` exception.

:param text: the question to ask.
:param default: The default value to use when no input is given. If
    ``None``, repeat until input is given.
:param abort: if this is set to `True` a negative answer aborts the
              exception by raising :exc:`Abort`.
:param prompt_suffix: a suffix that should be added to the prompt.
:param show_default: shows or hides the default value in the prompt.
:param err: if set to true the file defaults to ``stderr`` instead of
            ``stdout``, the same as with echo.

.. versionchanged:: 8.3.1
    A space is no longer appended to the prompt.

.. versionchanged:: 8.0
    Repeat until input is given if ``default`` is ``None``.

.. versionadded:: 4.0
    Added the ``err`` parameter.
