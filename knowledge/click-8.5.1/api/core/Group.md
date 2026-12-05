---
type: "Python Class"
title: "click.Group"
description: "A group is a command that nests other commands (or more groups)."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L1671"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Group

Class in `src/click/core.py` (line 1671).

Bases: [`Command`](/api/core/Command.md)

## Docstring

A group is a command that nests other commands (or more groups).

:param name: The name of the group command.
:param commands: Map names to :class:`Command` objects. Can be a list, which
    will use :attr:`Command.name` as the keys.
:param invoke_without_command: Invoke the group's callback even if a
    subcommand is not given.
:param no_args_is_help: If no arguments are given, show the group's help and
    exit. Defaults to the opposite of ``invoke_without_command``.
:param subcommand_metavar: How to represent the subcommand argument in help.
    The default will represent whether ``chain`` is set or not.
:param chain: Allow passing more than one subcommand argument. After parsing
    a command's arguments, if any arguments remain another command will be
    matched, and so on.
:param result_callback: A function to call after the group's and
    subcommand's callbacks. The value returned by the subcommand is passed.
    If ``chain`` is enabled, the value will be a list of values returned by
    all the commands. If ``invoke_without_command`` is enabled, the value
    will be the value returned by the group's callback, or an empty list if
    ``chain`` is enabled.
:param kwargs: Other arguments passed to :class:`Command`.

.. versionchanged:: 8.0
    The ``commands`` argument can be a list of command objects.

.. versionchanged:: 8.2
    Merged with and replaces the ``MultiCommand`` base class.

## Methods

- `__init__(self, name: str | None=None, commands: cabc.MutableMapping[str, Command] | cabc.Sequence[Command] | None=None, invoke_without_command: bool=False, no_args_is_help: bool | None=None, subcommand_metavar: str | None=None, chain: bool=False, result_callback: t.Callable[..., t.Any] | None=None, **kwargs: t.Any) -> None` (line 1730)
- `to_info_dict(self, ctx: Context) -> dict[str, t.Any]` (line 1785)
- `add_command(self, cmd: Command, name: str | None=None) -> None` (line 1803)
- `command(self, __func: t.Callable[..., t.Any]) -> Command` (line 1814)
- `command(self, *args: t.Any, **kwargs: t.Any) -> t.Callable[[t.Callable[..., t.Any]], Command]` (line 1817)
- `command(self, *args: t.Any, **kwargs: t.Any) -> t.Callable[[t.Callable[..., t.Any]], Command] | Command` (line 1821)
- `group(self, __func: t.Callable[..., t.Any]) -> Group` (line 1863)
- `group(self, *args: t.Any, **kwargs: t.Any) -> t.Callable[[t.Callable[..., t.Any]], Group]` (line 1866)
- `group(self, *args: t.Any, **kwargs: t.Any) -> t.Callable[[t.Callable[..., t.Any]], Group] | Group` (line 1870)
- `result_callback(self, replace: bool=False) -> t.Callable[[F], F]` (line 1914)
- `get_command(self, ctx: Context, cmd_name: str) -> Command | None` (line 1959)
- `list_commands(self, ctx: Context) -> list[str]` (line 1965)
- `collect_usage_pieces(self, ctx: Context) -> list[str]` (line 1969)
- `format_options(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1974)
- `format_commands(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1978)
- `parse_args(self, ctx: Context, args: list[str]) -> list[str]` (line 2006)
- `invoke(self, ctx: Context) -> t.Any` (line 2020)
- `resolve_command(self, ctx: Context, args: list[str]) -> tuple[str | None, Command | None, list[str]]` (line 2088)
- `shell_complete(self, ctx: Context, incomplete: str) -> list[CompletionItem]` (line 2114)
