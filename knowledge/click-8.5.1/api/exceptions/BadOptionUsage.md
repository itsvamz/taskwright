---
type: "Python Class"
title: "click.BadOptionUsage"
description: "Raised if an option is generally supplied but the use of the option was incorrect.  This is for instance raised if the number of arguments for an option is not correct."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/exceptions.py#L304"
tags: ["api", "exceptions"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.BadOptionUsage

Class in `src/click/exceptions.py` (line 304).

Bases: [`UsageError`](/api/exceptions/UsageError.md)

## Docstring

Raised if an option is generally supplied but the use of the option
was incorrect.  This is for instance raised if the number of arguments
for an option is not correct.

.. versionadded:: 4.0

:param option_name: the name of the option being used incorrectly.

## Methods

- `__init__(self, option_name: str, message: str, ctx: Context | None=None) -> None` (line 316)
