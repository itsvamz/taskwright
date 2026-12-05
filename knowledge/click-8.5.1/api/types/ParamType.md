---
type: "Python Class"
title: "click.ParamType"
description: "Represents the type of a parameter. Validates and converts values from the command line or Python into the correct type."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/types.py#L65"
tags: ["api", "types"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.ParamType

Class in `src/click/types.py` (line 65).

Bases: `t.Generic[_ValueT_co, _InputT_contra]`, `abc.ABC`

## Docstring

Represents the type of a parameter. Validates and converts values
from the command line or Python into the correct type.

To implement a custom type, subclass and implement at least the
following:

-   The :attr:`name` class attribute must be set.
-   Calling an instance of the type with ``None`` must return
    ``None``. This is already implemented by default.
-   :meth:`convert` must convert string values to the correct type.
-   :meth:`convert` must accept values that are already the correct
    type.
-   It must be able to convert a value if the ``ctx`` and ``param``
    arguments are ``None``. This can occur when converting prompt
    input.

.. versionchanged:: 8.4.0
    Now a generic abstract base class. Parameterize with the
    converted value type (``ParamType[int]`` for an integer-returning
    type) so that :meth:`convert` and downstream consumers carry the
    narrowed return type.

.. versionchanged:: 8.5.0
    Accepts a second optional type parameter for the input value type
    that :meth:`convert` accepts (``ParamType[int, str]`` for a type
    converting strings to integers), defaulting to ``Any``.

## Methods

- `to_info_dict(self) -> ParamTypeInfoDict` (line 122)
- `get_metavar(self, param: Parameter, ctx: Context) -> str | None` (line 169)
- `get_missing_message(self, param: Parameter, ctx: Context | None) -> str | None` (line 172)
- `convert(self, value: _InputT_contra, param: Parameter | None, ctx: Context | None) -> _ValueT_co` (line 179)
- `split_envvar_value(self, rv: str) -> cabc.Sequence[str]` (line 205)
- `fail(self, message: str, param: Parameter | None=None, ctx: Context | None=None) -> t.NoReturn` (line 215)
- `shell_complete(self, ctx: Context, param: Parameter, incomplete: str) -> list[CompletionItem]` (line 224)
