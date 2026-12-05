---
type: "Python Class"
title: "click.NoSuchOption"
description: "Raised if Click attempted to handle an option that does not exist."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/exceptions.py#L232"
tags: ["api", "exceptions"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.NoSuchOption

Class in `src/click/exceptions.py` (line 232).

Bases: [`UsageError`](/api/exceptions/UsageError.md)

## Docstring

Raised if Click attempted to handle an option that does not exist.

.. versionadded:: 4.0

## Methods

- `__init__(self, option_name: str, message: str | None=None, possibilities: cabc.Iterable[str] | None=None, ctx: Context | None=None) -> None` (line 241)
- `format_message(self) -> str` (line 262)
