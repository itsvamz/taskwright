---
type: "Python Class"
title: "click.Parameter"
description: "A parameter to a command comes in two versions: they are either :class:`Option`\\s or :class:`Argument`\\s.  Other subclasses are currently not supported by design as some of the internals for parsing are intentionally not finalized."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L2209"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Parameter

Class in `src/click/core.py` (line 2209).

Bases: `ABC`

## Docstring

A parameter to a command comes in two versions: they are either
:class:`Option`\s or :class:`Argument`\s.  Other subclasses are currently
not supported by design as some of the internals for parsing are
intentionally not finalized.

Some settings are supported by both options and arguments.

:param param_decls: the parameter declarations for this option or
                    argument.  This is a list of flags or argument
                    names.
:param type: the type that should be used.  Either a :class:`ParamType`
             or a Python type.  The latter is converted into the former
             automatically if supported.
:param required: controls if this is optional or not.
:param default: the default value if omitted.  This can also be a callable,
                in which case it's invoked when the default is needed
                without any arguments.
:param callback: A function to further process or validate the value
    after type conversion. It is called as ``f(ctx, param, value)``
    and must return the value. It is called for all sources,
    including prompts.
:param nargs: the number of arguments to match.  If not ``1`` the return
              value is a tuple instead of single value.  The default for
              nargs is ``1`` (except if the type is a tuple, then it's
              the arity of the tuple). If ``nargs=-1``, all remaining
              parameters are collected.
:param metavar: how the value is represented in the help page.
:param expose_value: if this is `True` then the value is passed onwards
                     to the command callback and stored on the context,
                     otherwise it's skipped.
:param is_eager: eager values are processed before non eager ones.  This
                 should not be set for arguments or it will inverse the
                 order of processing.
:param envvar: environment variable(s) that are used to provide a default value for
    this parameter. This can be a string or a sequence of strings. If a sequence is
    given, only the first non-empty environment variable is used for the parameter.
:param shell_complete: A function that returns custom shell
    completions. Used instead of the param's type completion if
    given. Takes ``ctx, param, incomplete`` and must return a list
    of :class:`~click.shell_completion.CompletionItem` or a list of
    strings.
:param deprecated: If ``True`` or non-empty string, issues a message
                    indicating that the argument is deprecated and highlights
                    its deprecation in --help. The message can be customized
                    by using a string as the value. A deprecated parameter
                    cannot be required, a ValueError will be raised otherwise.
:param help: the help string. It is dedented and get a deprecated label if
    appropriate.

.. versionchanged:: 8.5.1
    New ``help`` parameter to replace the one from :class:`Option` and
    :class:`Argument`.

.. versionchanged:: 8.2.0
    Introduction of ``deprecated``.

.. versionchanged:: 8.2
    Adding duplicate parameter names to a :class:`~click.core.Command` will
    result in a ``UserWarning`` being shown.

.. versionchanged:: 8.2
    Adding duplicate parameter names to a :class:`~click.core.Command` will
    result in a ``UserWarning`` being shown.

.. versionchanged:: 8.0
    ``process_value`` validates required parameters and bounded
    ``nargs``, and invokes the parameter callback before returning
    the value. This allows the callback to validate prompts.
    ``full_process_value`` is removed.

.. versionchanged:: 8.0
    ``autocompletion`` is renamed to ``shell_complete`` and has new
    semantics described above. The old name is deprecated and will
    be removed in 8.1, until then it will be wrapped to match the
    new requirements.

.. versionchanged:: 8.0
    For ``multiple=True, nargs>1``, the default must be a list of
    tuples.

.. versionchanged:: 8.0
    Setting a default is no longer required for ``nargs>1``, it will
    default to ``None``. ``multiple=True`` or ``nargs=-1`` will
    default to ``()``.

.. versionchanged:: 7.1
    Empty environment variables are ignored rather than taking the
    empty string value. This makes it possible for scripts to clear
    variables if they can't unset them.

.. versionchanged:: 2.0
    Changed signature for parameter callback to also be passed the
    parameter. The old callback format will still work, but it will
    raise a warning to give you a chance to migrate the code easier.

## Methods

- `__init__(self, param_decls: cabc.Sequence[str] | None=None, type: types.ParamType[t.Any] | t.Any | None=None, required: bool=False, default: t.Any | t.Callable[[], t.Any] | None=UNSET, callback: t.Callable[[Context, Parameter, t.Any], t.Any] | None=None, nargs: int | None=None, multiple: bool=False, metavar: str | None=None, expose_value: bool=True, is_eager: bool=False, envvar: str | cabc.Sequence[str] | None=None, shell_complete: t.Callable[[Context, Parameter, str], list[CompletionItem] | list[str]] | None=None, deprecated: bool | str=False, help: str | None=None) -> None` (line 2328)
- `to_info_dict(self) -> dict[str, t.Any]` (line 2417)
- `human_readable_name(self) -> str` (line 2452)
- `make_metavar(self, ctx: Context) -> str` (line 2458)
- `get_default(self, ctx: Context, call: t.Literal[True]=True) -> t.Any | None` (line 2473)
- `get_default(self, ctx: Context, call: bool=...) -> t.Any | t.Callable[[], t.Any] | None` (line 2478)
- `get_default(self, ctx: Context, call: bool=True) -> t.Any | t.Callable[[], t.Any] | None` (line 2482)
- `add_to_parser(self, parser: _OptionParser, ctx: Context) -> None` (line 2516)
- `consume_value(self, ctx: Context, opts: cabc.Mapping[str, t.Any]) -> tuple[t.Any, ParameterSource]` (line 2518)
- `type_cast_value(self, ctx: Context, value: t.Any) -> t.Any` (line 2566)
- `value_is_missing(self, value: t.Any) -> bool` (line 2622)
- `process_value(self, ctx: Context, value: t.Any) -> t.Any` (line 2640)
- `resolve_envvar_value(self, ctx: Context) -> str | None` (line 2702)
- `value_from_envvar(self, ctx: Context) -> str | cabc.Sequence[str] | None` (line 2747)
- `handle_parse_result(self, ctx: Context, opts: cabc.Mapping[str, t.Any], args: list[str]) -> tuple[t.Any, list[str]]` (line 2763)
- `get_help_record(self, ctx: Context) -> tuple[str, str] | None` (line 2851)
- `get_usage_pieces(self, ctx: Context) -> list[str]` (line 2854)
- `get_error_hint(self, ctx: Context | None) -> str` (line 2857)
- `shell_complete(self, ctx: Context, incomplete: str) -> list[CompletionItem]` (line 2867)
