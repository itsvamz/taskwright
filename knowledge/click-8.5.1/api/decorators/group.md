---
type: "Python Function"
title: "click.group"
description: "Creates a new :class:`Group` with a function as callback.  This works otherwise the same as :func:`command` just that the `cls` parameter is set to :class:`Group`."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L293"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.group

Function in `src/click/decorators.py` (line 293).

```python
def group(name: str | _AnyCallable | None=None, cls: type[GrpType] | None=None, **attrs: t.Any) -> Group | t.Callable[[_AnyCallable], Group | GrpType]
```

## Docstring

Creates a new :class:`Group` with a function as callback.  This
works otherwise the same as :func:`command` just that the `cls`
parameter is set to :class:`Group`.

.. versionchanged:: 8.1
    This decorator can be applied without parentheses.
