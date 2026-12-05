---
type: "Python Class"
title: "click.Tuple"
description: "The default behavior of Click is to apply a type on a value directly. This works well in most cases, except for when `nargs` is set to a fixed count and different types should be used for different items.  In this case the :class:`Tuple` ty"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/types.py#L1258"
tags: ["api", "types"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Tuple

Class in `src/click/types.py` (line 1258).

Bases: `CompositeParamType[tuple[t.Any, ...]]`

## Docstring

The default behavior of Click is to apply a type on a value directly.
This works well in most cases, except for when `nargs` is set to a fixed
count and different types should be used for different items.  In this
case the :class:`Tuple` type can be used.  This type can only be used
if `nargs` is set to a fixed number.

For more information see :ref:`tuple-type`.

This can be selected by using a Python tuple literal as a type.

:param types: a list of types that should be used for the tuple items.

## Methods

- `__init__(self, types: cabc.Sequence[type[t.Any] | ParamType[t.Any]]) -> None` (line 1272)
- `to_info_dict(self) -> TupleInfoDict` (line 1275)
- `name(self) -> str` (line 1282)
- `arity(self) -> int` (line 1286)
- `convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> tuple[t.Any, ...]` (line 1289)
