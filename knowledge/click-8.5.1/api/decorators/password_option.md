---
type: "Python Function"
title: "click.password_option"
description: "Add a ``--password`` option which prompts for a password, hiding input and asking to enter the value again for confirmation."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L404"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.password_option

Function in `src/click/decorators.py` (line 404).

```python
def password_option(*param_decls: str, **kwargs: t.Any) -> t.Callable[[FC], FC]
```

## Docstring

Add a ``--password`` option which prompts for a password, hiding
input and asking to enter the value again for confirmation.

:param param_decls: One or more option names. Defaults to the single
    value ``"--password"``.
:param kwargs: Extra arguments are passed to :func:`option`.
