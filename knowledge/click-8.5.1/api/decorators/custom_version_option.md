---
type: "Python Function"
title: "click.custom_version_option"
description: "Add a ``--version`` option whose output is produced by ``callback``."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L559"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.custom_version_option

Function in `src/click/decorators.py` (line 559).

```python
def custom_version_option(callback: t.Callable[[Context], str], *param_decls: str, **kwargs: t.Any) -> t.Callable[[FC], FC]
```

## Docstring

Add a ``--version`` option whose output is produced by ``callback``.

This is the customizable companion to :func:`version_option`. Where
:func:`version_option` is intentionally limited to a fixed message and
a small set of values, this option calls ``callback`` to build the
whole string to print. Use it when you need values that
:func:`version_option` does not expose, such as a file path, the
Python version, or git metadata.

:param callback: Called with the current :class:`Context` when the
    option is invoked. Its return value is printed, then the program
    exits.
:param param_decls: One or more option names. Defaults to the single
    value ``--version``.
:param kwargs: Extra arguments are passed to :func:`option`.

.. versionadded:: 8.5.0
