---
type: "Python Class"
title: "click.BadParameter"
description: "An exception that formats out a standardized error message for a bad parameter.  This is useful when thrown from a callback or type as Click will attach contextual information to it (for instance, which parameter it is)."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/exceptions.py#L114"
tags: ["api", "exceptions"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.BadParameter

Class in `src/click/exceptions.py` (line 114).

Bases: [`UsageError`](/api/exceptions/UsageError.md)

## Docstring

An exception that formats out a standardized error message for a
bad parameter.  This is useful when thrown from a callback or type as
Click will attach contextual information to it (for instance, which
parameter it is).

.. versionadded:: 2.0

:param param: the parameter object that caused this error.  This can
              be left out, and Click will attach this info itself
              if possible.
:param param_hint: a string that shows up as parameter name.  This
                   can be used as alternative to `param` in cases
                   where custom validation should happen.  If it is
                   a string it's used as such, if it's a list then
                   each item is quoted and separated.

## Methods

- `__init__(self, message: str, ctx: Context | None=None, param: Parameter | None=None, param_hint: cabc.Sequence[str] | str | None=None) -> None` (line 135)
- `format_message(self) -> str` (line 146)
