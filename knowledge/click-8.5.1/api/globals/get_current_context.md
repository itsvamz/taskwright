---
type: "Python Function"
title: "click.get_current_context"
description: "Returns the current click context.  This can be used as a way to access the current context object from anywhere.  This is a more implicit alternative to the :func:`pass_context` decorator.  This function is primarily useful for helpers suc"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/globals.py#L20"
tags: ["api", "globals"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.get_current_context

Function in `src/click/globals.py` (line 20).

```python
def get_current_context(silent: bool=False) -> Context | None
```

## Docstring

Returns the current click context.  This can be used as a way to
access the current context object from anywhere.  This is a more implicit
alternative to the :func:`pass_context` decorator.  This function is
primarily useful for helpers such as :func:`echo` which might be
interested in changing its behavior based on the current context.

To push the current context, :meth:`Context.scope` can be used.

.. versionadded:: 5.0

:param silent: if set to `True` the return value is `None` if no context
               is available.  The default behavior is to raise a
               :exc:`RuntimeError`.
