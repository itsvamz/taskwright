---
type: "Python Class"
title: "click.Context"
description: "The context is a special internal object that holds state relevant for the script execution at every single level.  It's normally invisible to commands unless they opt-in to getting access to it."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L213"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Context

Class in `src/click/core.py` (line 213).

## Docstring

The context is a special internal object that holds state relevant
for the script execution at every single level.  It's normally invisible
to commands unless they opt-in to getting access to it.

The context is useful as it can pass internal objects around and can
control special execution features such as reading data from
environment variables.

A context can be used as context manager in which case it will call
:meth:`close` on teardown.

:param command: the command class for this context.
:param parent: the parent context.
:param info_name: the info name for this invocation.  Generally this
                  is the most descriptive name for the script or
                  command.  For the toplevel script it is usually
                  the name of the script, for commands below that it's
                  the name of the script.
:param obj: an arbitrary object of user data.
:param auto_envvar_prefix: the prefix to use for automatic environment
                           variables.  If this is `None` then reading
                           from environment variables is disabled.  This
                           does not affect manually set environment
                           variables which are always read.
:param default_map: a dictionary (like object) with default values
                    for parameters.
:param terminal_width: the width of the terminal.  The default is
                       inherit from parent context.  If no context
                       defines the terminal width then auto
                       detection will be applied.
:param max_content_width: the maximum width for content rendered by
                          Click (this currently only affects help
                          pages).  This defaults to 80 characters if
                          not overridden.  In other words: even if the
                          terminal is larger than that, Click will not
                          format things wider than 80 characters by
                          default.  In addition to that, formatters might
                          add some safety mapping on the right.
:param resilient_parsing: if this flag is enabled then Click will
                          parse without any interactivity or callback
                          invocation.  Default values will also be
                          ignored.  This is useful for implementing
                          things such as completion support.
:param allow_extra_args: if this is set to `True` then extra arguments
                         at the end will not raise an error and will be
                         kept on the context.  The default is to inherit
                         from the command.
:param allow_interspersed_args: if this is set to `False` then options
                                and arguments cannot be mixed.  The
                                default is to inherit from the command.
:param ignore_unknown_options: instructs click to ignore options it does
                               not know and keeps them for later
                               processing.
:param help_option_names: optionally a list of strings that define how
                          the default help parameter is named.  The
                          default is ``['--help']``.
:param token_normalize_func: an optional function that is used to
                             normalize tokens (options, choices,
                             etc.).  This for instance can be used to
                             implement case insensitive behavior.
:param color: controls if the terminal supports ANSI colors or not.  The
              default is autodetection.  This is only needed if ANSI
              codes are used in texts that Click prints which is by
              default not the case.  This for instance would affect
              help output.
:param show_default: Show the default value for commands. If this
    value is not set, it defaults to the value from the parent
    context. ``Command.show_default`` overrides this default for the
    specific command.

.. versionchanged:: 8.2
    The ``protected_args`` attribute is deprecated and will be removed in
    Click 9.0. ``args`` will contain remaining unparsed tokens.

.. versionchanged:: 8.1
    The ``show_default`` parameter is overridden by
    ``Command.show_default``, instead of the other way around.

.. versionchanged:: 8.0
    The ``show_default`` parameter defaults to the value from the
    parent context.

.. versionchanged:: 7.1
   Added the ``show_default`` parameter.

.. versionchanged:: 4.0
    Added the ``color``, ``ignore_unknown_options``, and
    ``max_content_width`` parameters.

.. versionchanged:: 3.0
    Added the ``allow_extra_args`` and ``allow_interspersed_args``
    parameters.

.. versionchanged:: 2.0
    Added the ``resilient_parsing``, ``help_option_names``, and
    ``token_normalize_func`` parameters.

## Methods

- `__init__(self, command: Command, parent: Context | None=None, info_name: str | None=None, obj: t.Any | None=None, auto_envvar_prefix: str | None=None, default_map: cabc.MutableMapping[str, t.Any] | None=None, terminal_width: int | None=None, max_content_width: int | None=None, resilient_parsing: bool=False, allow_extra_args: bool | None=None, allow_interspersed_args: bool | None=None, ignore_unknown_options: bool | None=None, help_option_names: list[str] | None=None, token_normalize_func: t.Callable[[str], str] | None=None, color: bool | None=None, show_default: bool | None=None) -> None` (line 345)
- `protected_args(self) -> list[str]` (line 521)
- `to_info_dict(self) -> dict[str, t.Any]` (line 532)
- `scope(self, cleanup: bool=True) -> cabc.Generator[Context]` (line 573)
- `meta(self) -> dict[str, t.Any]` (line 611)
- `make_formatter(self) -> HelpFormatter` (line 638)
- `with_resource(self, context_manager: AbstractContextManager[V]) -> V` (line 652)
- `call_on_close(self, f: t.Callable[..., t.Any]) -> t.Callable[..., t.Any]` (line 681)
- `close(self) -> None` (line 693)
- `command_path(self) -> str` (line 719)
- `find_root(self) -> Context` (line 737)
- `find_object(self, object_type: type[V]) -> V | None` (line 744)
- `ensure_object(self, object_type: type[V]) -> V` (line 756)
- `lookup_default(self, name: str, call: t.Literal[True]=True) -> t.Any | None` (line 780)
- `lookup_default(self, name: str, call: t.Literal[False]=...) -> t.Any | t.Callable[[], t.Any] | None` (line 785)
- `lookup_default(self, name: str, call: bool=True) -> t.Any | None` (line 789)
- `fail(self, message: str) -> t.NoReturn` (line 811)
- `abort(self) -> t.NoReturn` (line 819)
- `exit(self, code: int=0) -> t.NoReturn` (line 823)
- `get_usage(self) -> str` (line 833)
- `get_help(self) -> str` (line 839)
- `invoke(self, callback: t.Callable[..., V], /, *args: t.Any, **kwargs: t.Any) -> V` (line 854)
- `invoke(self, callback: Command, /, *args: t.Any, **kwargs: t.Any) -> t.Any` (line 859)
- `invoke(self, callback: Command | t.Callable[..., V], /, *args: t.Any, **kwargs: t.Any) -> t.Any | V` (line 861)
- `forward(self, cmd: Command, /, *args: t.Any, **kwargs: t.Any) -> t.Any` (line 913)
- `set_parameter_source(self, name: str, source: ParameterSource) -> None` (line 932)
- `get_parameter_source(self, name: str) -> ParameterSource | None` (line 941)
