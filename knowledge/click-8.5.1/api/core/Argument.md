---
type: "Python Class"
title: "click.Argument"
description: "Arguments are positional parameters to a command.  They generally provide fewer features than options but can have infinite ``nargs`` and are required by default."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L3698"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Argument

Class in `src/click/core.py` (line 3698).

Bases: [`Parameter`](/api/core/Parameter.md)

## Docstring

Arguments are positional parameters to a command.  They generally
provide fewer features than options but can have infinite ``nargs``
and are required by default.

All parameters are passed onwards to the constructor of :class:`Parameter`.

:param help: the help string.

.. versionchanged:: 8.5.0
    Added the ``help`` parameter.

## Methods

- `__init__(self, param_decls: cabc.Sequence[str], required: bool | None=None, help: str | None=None, **attrs: t.Any) -> None` (line 3713)
- `human_readable_name(self) -> str` (line 3736)
- `make_metavar(self, ctx: Context) -> str` (line 3741)
- `get_usage_pieces(self, ctx: Context) -> list[str]` (line 3779)
- `get_help_record(self, ctx: Context) -> tuple[str, str]` (line 3782)
- `get_error_hint(self, ctx: Context | None) -> str` (line 3795)
- `add_to_parser(self, parser: _OptionParser, ctx: Context) -> None` (line 3800)
