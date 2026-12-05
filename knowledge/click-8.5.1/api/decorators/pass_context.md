---
type: "Python Function"
title: "click.pass_context"
description: "Marks a callback as wanting to receive the current context object as first argument."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L28"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.pass_context

Function in `src/click/decorators.py` (line 28).

```python
def pass_context(f: t.Callable[te.Concatenate[Context, P], R]) -> t.Callable[P, R]
```

## Docstring

Marks a callback as wanting to receive the current context
object as first argument.
