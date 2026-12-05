---
type: "Python Class"
title: "click.MissingParameter"
description: "Raised if click required an option or argument but it was not provided when invoking the script."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/exceptions.py#L159"
tags: ["api", "exceptions"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.MissingParameter

Class in `src/click/exceptions.py` (line 159).

Bases: [`BadParameter`](/api/exceptions/BadParameter.md)

## Docstring

Raised if click required an option or argument but it was not
provided when invoking the script.

.. versionadded:: 4.0

:param param_type: a string that indicates the type of the parameter.
                   The default is to inherit the parameter type from
                   the given `param`.  Valid values are ``'parameter'``,
                   ``'option'`` or ``'argument'``.

## Methods

- `__init__(self, message: str | None=None, ctx: Context | None=None, param: Parameter | None=None, param_hint: cabc.Sequence[str] | str | None=None, param_type: str | None=None) -> None` (line 173)
- `format_message(self) -> str` (line 184)
