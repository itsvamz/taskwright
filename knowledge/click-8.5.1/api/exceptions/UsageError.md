---
type: "Python Class"
title: "click.UsageError"
description: "An internal exception that signals a usage error.  This typically aborts any further handling."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/exceptions.py#L68"
tags: ["api", "exceptions"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.UsageError

Class in `src/click/exceptions.py` (line 68).

Bases: [`ClickException`](/api/exceptions/ClickException.md)

## Docstring

An internal exception that signals a usage error.  This typically
aborts any further handling.

:param message: the error message to display.
:param ctx: optionally the context that caused this error.  Click will
            fill in the context automatically in some situations.

## Methods

- `__init__(self, message: str, ctx: Context | None=None) -> None` (line 82)
- `show(self, file: t.IO[t.Any] | None=None) -> None` (line 87)
