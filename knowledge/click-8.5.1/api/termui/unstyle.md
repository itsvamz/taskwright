---
type: "Python Function"
title: "click.unstyle"
description: "Removes ANSI styling information from a string.  Usually it's not necessary to use this function as Click's echo function will automatically remove styling if necessary."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L768"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.unstyle

Function in `src/click/termui.py` (line 768).

```python
def unstyle(text: str) -> str
```

## Docstring

Removes ANSI styling information from a string.  Usually it's not
necessary to use this function as Click's echo function will
automatically remove styling if necessary.

.. versionadded:: 2.0

:param text: the text to remove style information from.
