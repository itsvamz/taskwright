---
type: "Python Function"
title: "click.pass_obj"
description: "Similar to :func:`pass_context`, but only pass the object on the context onwards (:attr:`Context.obj`).  This is useful if that object represents the state of a nested system."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L39"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.pass_obj

Function in `src/click/decorators.py` (line 39).

```python
def pass_obj(f: t.Callable[te.Concatenate[T, P], R]) -> t.Callable[P, R]
```

## Docstring

Similar to :func:`pass_context`, but only pass the object on the
context onwards (:attr:`Context.obj`).  This is useful if that object
represents the state of a nested system.
