---
type: "Python Function"
title: "click.pause"
description: "This command stops execution and waits for the user to press any key to continue.  This is similar to the Windows batch \"pause\" command.  If the program is not run through a terminal, this command will instead do nothing."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L993"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.pause

Function in `src/click/termui.py` (line 993).

```python
def pause(info: str | None=None, err: bool=False) -> None
```

## Docstring

This command stops execution and waits for the user to press any
key to continue.  This is similar to the Windows batch "pause"
command.  If the program is not run through a terminal, this command
will instead do nothing.

.. versionadded:: 2.0

.. versionadded:: 4.0
   Added the `err` parameter.

:param info: The message to print before pausing. Defaults to
    ``"Press any key to continue..."``.
:param err: if set to message goes to ``stderr`` instead of
            ``stdout``, the same as with echo.
