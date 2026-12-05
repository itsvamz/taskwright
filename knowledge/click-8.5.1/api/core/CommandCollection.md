---
type: "Python Class"
title: "click.CommandCollection"
description: "A :class:`Group` that looks up subcommands on other groups. If a command is not found on this group, each registered source is checked in order. Parameters on a source are not added to this group, and a source's callback is not invoked when"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L2141"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.CommandCollection

Class in `src/click/core.py` (line 2141).

Bases: [`Group`](/api/core/Group.md)

## Docstring

A :class:`Group` that looks up subcommands on other groups. If a command
is not found on this group, each registered source is checked in order.
Parameters on a source are not added to this group, and a source's callback
is not invoked when invoking its commands. In other words, this "flattens"
commands in many groups into this one group.

:param name: The name of the group command.
:param sources: A list of :class:`Group` objects to look up commands from.
:param kwargs: Other arguments passed to :class:`Group`.

.. versionchanged:: 8.2
    This is a subclass of ``Group``. Commands are looked up first on this
    group, then each of its sources.

## Methods

- `__init__(self, name: str | None=None, sources: list[Group] | None=None, **kwargs: t.Any) -> None` (line 2159)
- `add_source(self, group: Group) -> None` (line 2169)
- `get_command(self, ctx: Context, cmd_name: str) -> Command | None` (line 2173)
- `list_commands(self, ctx: Context) -> list[str]` (line 2190)
