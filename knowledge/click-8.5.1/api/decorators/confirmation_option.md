---
type: "Python Function"
title: "click.confirmation_option"
description: "Add a ``--yes`` option which shows a prompt before continuing if not passed. If the prompt is declined, the program will exit."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L380"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.confirmation_option

Function in `src/click/decorators.py` (line 380).

```python
def confirmation_option(*param_decls: str, **kwargs: t.Any) -> t.Callable[[FC], FC]
```

## Docstring

Add a ``--yes`` option which shows a prompt before continuing if
not passed. If the prompt is declined, the program will exit.

:param param_decls: One or more option names. Defaults to the single
    value ``"--yes"``.
:param kwargs: Extra arguments are passed to :func:`option`.
