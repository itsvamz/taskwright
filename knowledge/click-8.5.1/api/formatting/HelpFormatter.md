---
type: "Python Class"
title: "click.HelpFormatter"
description: "This class helps with formatting text-based help pages.  It's usually just needed for very special internal cases, but it's also exposed so that developers can write their own fancy outputs."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/formatting.py#L110"
tags: ["api", "formatting"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.HelpFormatter

Class in `src/click/formatting.py` (line 110).

## Docstring

This class helps with formatting text-based help pages.  It's
usually just needed for very special internal cases, but it's also
exposed so that developers can write their own fancy outputs.

At present, it always writes into memory.

:param indent_increment: the additional increment for each level.
:param width: the width for the text.  This defaults to the terminal
              width clamped to a maximum of 78.

## Methods

- `__init__(self, indent_increment: int=2, width: int | None=None, max_width: int | None=None) -> None` (line 127)
- `write(self, string: str) -> None` (line 146)
- `indent(self) -> None` (line 150)
- `dedent(self) -> None` (line 154)
- `write_usage(self, prog: str, args: str='', prefix: str | None=None) -> None` (line 158)
- `write_heading(self, heading: str) -> None` (line 204)
- `write_paragraph(self) -> None` (line 208)
- `write_text(self, text: str) -> None` (line 213)
- `write_dl(self, rows: cabc.Iterable[tuple[str, str]], col_max: int=30, col_spacing: int=2) -> None` (line 229)
- `section(self, name: str) -> cabc.Generator[None]` (line 274)
- `indentation(self) -> cabc.Generator[None]` (line 289)
- `getvalue(self) -> str` (line 297)
