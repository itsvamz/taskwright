---
type: "Python Class"
title: "click.DateTime"
description: "The DateTime type converts date strings into `datetime` objects."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/types.py#L522"
tags: ["api", "types"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.DateTime

Class in `src/click/types.py` (line 522).

Bases: [`ParamType[datetime]`](/api/types/ParamType.md)

## Docstring

The DateTime type converts date strings into `datetime` objects.

The format strings which are checked are configurable, but default to some
common (non-timezone aware) ISO 8601 formats.

When specifying *DateTime* formats, you should only pass a list or a tuple.
Other iterables, like generators, may lead to surprising results.

The format strings are processed using ``datetime.strptime``, and this
consequently defines the format strings which are allowed.

Parsing is tried using each format, in order, and the first format which
parses successfully is used.

:param formats: A list or tuple of date format strings, in the order in
                which they should be tried. Defaults to
                ``'%Y-%m-%d'``, ``'%Y-%m-%dT%H:%M:%S'``,
                ``'%Y-%m-%d %H:%M:%S'``.

## Methods

- `__init__(self, formats: cabc.Sequence[str] | None=None)` (line 547)
- `to_info_dict(self) -> DateTimeInfoDict` (line 554)
- `get_metavar(self, param: Parameter, ctx: Context) -> str` (line 557)
- `convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> datetime` (line 566)
