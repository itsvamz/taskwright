---
type: "Python Class"
title: "click.ParameterSource"
description: "This is an :class:`~enum.IntEnum` that indicates the source of a parameter's value."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L174"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.ParameterSource

Class in `src/click/core.py` (line 174).

Bases: `enum.IntEnum`

## Docstring

This is an :class:`~enum.IntEnum` that indicates the source of a
parameter's value.

Use :meth:`click.Context.get_parameter_source` to get the
source for a parameter by name.

Members are ordered from most explicit to least explicit source.
This allows comparison to check if a value was explicitly provided:

.. code-block:: python

    source = ctx.get_parameter_source("port")
    if source < click.ParameterSource.DEFAULT_MAP:
        ...  # value was explicitly set

.. versionchanged:: 8.3.3
    Use :class:`~enum.IntEnum` and reorder members from most to
    least explicit. Supports comparison operators.

.. versionchanged:: 8.0
    Use :class:`~enum.Enum` and drop the ``validate`` method.

.. versionchanged:: 8.0
    Added the ``PROMPT`` value.

## Methods

_(none)_
