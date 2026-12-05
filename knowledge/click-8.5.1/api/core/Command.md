---
type: "Python Class"
title: "click.Command"
description: "Commands are the basic building block of command line interfaces in Click.  A basic command handles command line parsing and might dispatch more parsing to commands nested below it."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L960"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Command

Class in `src/click/core.py` (line 960).

## Docstring

Commands are the basic building block of command line interfaces in
Click.  A basic command handles command line parsing and might dispatch
more parsing to commands nested below it.

:param name: the name of the command to use unless a group overrides it.
:param context_settings: an optional dictionary with defaults that are
                         passed to the context object.
:param callback: the callback to invoke.  This is optional.
:param params: the parameters to register with this command.  This can
               be either :class:`Option` or :class:`Argument` objects.
:param help: the help string to use for this command.
:param epilog: like the help string but it's printed at the end of the
               help page after everything else.
:param short_help: the short help to use for this command.  This is
                   shown on the command listing of the parent command.
:param add_help_option: by default each command registers a ``--help``
                        option.  This can be disabled by this parameter.
:param no_args_is_help: this controls what happens if no arguments are
                        provided.  This option is disabled by default.
                        If enabled this will add ``--help`` as argument
                        if no arguments are passed
:param hidden: hide this command from help outputs.
:param deprecated: If ``True`` or non-empty string, issues a message
                    indicating that the command is deprecated and highlights
                    its deprecation in --help. The message can be customized
                    by using a string as the value.

.. versionchanged:: 8.2
    This is the base class for all commands, not ``BaseCommand``.
    ``deprecated`` can be set to a string as well to customize the
    deprecation message.

.. versionchanged:: 8.1
    ``help``, ``epilog``, and ``short_help`` are stored unprocessed,
    all formatting is done when outputting help text, not at init,
    and is done even if not using the ``@command`` decorator.

.. versionchanged:: 8.0
    Added a ``repr`` showing the command name.

.. versionchanged:: 7.1
    Added the ``no_args_is_help`` parameter.

.. versionchanged:: 2.0
    Added the ``context_settings`` parameter.

## Methods

- `__init__(self, name: str | None, context_settings: cabc.MutableMapping[str, t.Any] | None=None, callback: t.Callable[..., t.Any] | None=None, params: list[Parameter] | None=None, help: str | None=None, epilog: str | None=None, short_help: str | None=None, options_metavar: str | None='[OPTIONS]', add_help_option: bool=True, no_args_is_help: bool=False, hidden: bool=False, deprecated: bool | str=False) -> None` (line 1036)
- `to_info_dict(self, ctx: Context) -> dict[str, t.Any]` (line 1080)
- `get_usage(self, ctx: Context) -> str` (line 1094)
- `get_params(self, ctx: Context) -> list[Parameter]` (line 1103)
- `format_usage(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1159)
- `collect_usage_pieces(self, ctx: Context) -> list[str]` (line 1167)
- `get_help_option_names(self, ctx: Context) -> list[str]` (line 1178)
- `get_help_option(self, ctx: Context) -> Option | None` (line 1193)
- `make_parser(self, ctx: Context) -> _OptionParser` (line 1227)
- `get_help(self, ctx: Context) -> str` (line 1234)
- `get_short_help_str(self, limit: int=45) -> str` (line 1243)
- `format_help(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1259)
- `format_help_text(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1278)
- `format_options(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1296)
- `format_arguments(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1308)
- `format_epilog(self, ctx: Context, formatter: HelpFormatter) -> None` (line 1321)
- `make_context(self, info_name: str | None, args: list[str], parent: Context | None=None, **extra: t.Any) -> Context` (line 1330)
- `parse_args(self, ctx: Context, args: list[str]) -> list[str]` (line 1367)
- `invoke(self, ctx: Context) -> t.Any` (line 1400)
- `shell_complete(self, ctx: Context, incomplete: str) -> list[CompletionItem]` (line 1416)
- `main(self, args: cabc.Sequence[str] | None=None, prog_name: str | None=None, complete_var: str | None=None, standalone_mode: t.Literal[True]=True, **extra: t.Any) -> t.NoReturn` (line 1464)
- `main(self, args: cabc.Sequence[str] | None=None, prog_name: str | None=None, complete_var: str | None=None, standalone_mode: bool=..., **extra: t.Any) -> t.Any` (line 1474)
- `main(self, args: cabc.Sequence[str] | None=None, prog_name: str | None=None, complete_var: str | None=None, standalone_mode: bool=True, windows_expand_args: bool=True, **extra: t.Any) -> t.Any` (line 1483)
