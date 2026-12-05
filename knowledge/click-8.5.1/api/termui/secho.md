---
type: "Python Function"
title: "click.secho"
description: "This function combines :func:`echo` and :func:`style` into one call.  As such the following two calls are the same::"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L780"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.secho

Function in `src/click/termui.py` (line 780).

```python
def secho(message: t.Any | None=None, file: t.IO[t.AnyStr] | None=None, nl: bool=True, err: bool=False, color: bool | None=None, **styles: t.Any) -> None
```

## Docstring

This function combines :func:`echo` and :func:`style` into one
call.  As such the following two calls are the same::

    click.secho('Hello World!', fg='green')
    click.echo(click.style('Hello World!', fg='green'))

All keyword arguments are forwarded to the underlying functions
depending on which one they go with.

Non-string types will be converted to :class:`str`. However,
:class:`bytes` are passed directly to :meth:`echo` without applying
style. If you want to style bytes that represent text, call
:meth:`bytes.decode` first.

.. versionchanged:: 8.0
    A non-string ``message`` is converted to a string. Bytes are
    passed through without style applied.

.. versionadded:: 2.0
