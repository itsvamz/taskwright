---
type: "Python Class"
title: "click.Choice"
description: "The choice type allows a value to be checked against a fixed set of supported values."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/types.py#L342"
tags: ["api", "types"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Choice

Class in `src/click/types.py` (line 342).

Bases: [`ParamType[_ValueT_co]`](/api/types/ParamType.md), `t.Generic[_ValueT_co]`

## Docstring

The choice type allows a value to be checked against a fixed set
of supported values.

You may pass any iterable value which will be converted to a tuple
and thus will only be iterated once.

The resulting value will always be one of the originally passed choices.
See :meth:`normalize_choice` for more info on the mapping of strings
to choices. See :ref:`choice-opts` for an example.

:param case_sensitive: Set to false to make choices case
    insensitive. Defaults to true.

.. versionchanged:: 8.4.0
    Now generic in the choice value type. Parameterize with the type of
    the choice values (``Choice[HashType]`` for an enum, ``Choice[str]``
    for plain strings) to enable type-checked consumers.

.. versionchanged:: 8.2.0
    Non-``str`` ``choices`` are now supported. It can additionally be any
    iterable. Before you were not recommended to pass anything but a list or
    tuple.

.. versionadded:: 8.2.0
    Choice normalization can be overridden via :meth:`normalize_choice`.

## Methods

- `__init__(self, choices: cabc.Iterable[_ValueT_co], case_sensitive: bool=True) -> None` (line 375)
- `to_info_dict(self) -> ChoiceInfoDict[_ValueT_co]` (line 381)
- `normalize_choice(self, choice: object, ctx: Context | None) -> str` (line 406)
- `get_metavar(self, param: Parameter, ctx: Context) -> str | None` (line 426)
- `get_missing_message(self, param: Parameter, ctx: Context | None) -> str` (line 444)
- `convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> _ValueT_co` (line 454)
- `get_invalid_choice_message(self, value: t.Any, ctx: Context | None) -> str` (line 478)
- `shell_complete(self, ctx: Context, param: Parameter, incomplete: str) -> list[CompletionItem]` (line 495)
