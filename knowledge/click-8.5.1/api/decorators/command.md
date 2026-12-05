---
type: "Python Function"
title: "click.command"
description: "Creates a new :class:`Command` and uses the decorated function as callback.  This will also automatically attach all decorated :func:`option`\\s and :func:`argument`\\s as parameters to the command."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L168"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.command

Function in `src/click/decorators.py` (line 168).

```python
def command(name: str | _AnyCallable | None=None, cls: type[CmdType] | None=None, **attrs: t.Any) -> Command | t.Callable[[_AnyCallable], Command | CmdType]
```

## Docstring

Creates a new :class:`Command` and uses the decorated function as
callback.  This will also automatically attach all decorated
:func:`option`\s and :func:`argument`\s as parameters to the command.

The name of the command defaults to the name of the function, converted to
lowercase, with underscores ``_`` replaced by dashes ``-``, and the suffixes
``_command``, ``_cmd``, ``_group``, and ``_grp`` are removed. For example,
``init_data_command`` becomes ``init-data``.

All keyword arguments are forwarded to the underlying command class.
For the ``params`` argument, any decorated params are appended to
the end of the list.

Once decorated the function turns into a :class:`Command` instance
that can be invoked as a command line utility or be attached to a
command :class:`Group`.

:param name: The name of the command. Defaults to modifying the function's
    name as described above.
:param cls: The command class to create. Defaults to :class:`Command`.

.. versionchanged:: 8.2
    The suffixes ``_command``, ``_cmd``, ``_group``, and ``_grp`` are
    removed when generating the name.

.. versionchanged:: 8.1
    This decorator can be applied without parentheses.

.. versionchanged:: 8.1
    The ``params`` argument can be used. Decorated params are
    appended to the end of the list.
