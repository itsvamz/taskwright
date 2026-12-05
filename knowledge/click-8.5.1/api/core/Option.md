---
type: "Python Class"
title: "click.Option"
description: "Options are usually optional values on the command line and have some extra features that arguments don't have."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py#L2891"
tags: ["api", "core"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Option

Class in `src/click/core.py` (line 2891).

Bases: [`Parameter`](/api/core/Parameter.md)

## Docstring

Options are usually optional values on the command line and
have some extra features that arguments don't have.

All other parameters are passed onwards to the parameter constructor.

:param show_default: Show the default value for this option in its
    help text. Values are not shown by default, unless
    :attr:`Context.show_default` is ``True``. If this value is a
    string, it shows that string in parentheses instead of the
    actual value. This is particularly useful for dynamic options.
    For single option boolean flags, the default remains hidden if
    its value is ``False``.
:param show_envvar: Controls if an environment variable should be
    shown on the help page and error messages.
    Normally, environment variables are not shown.
:param prompt: If set to ``True`` or a non empty string then the
    user will be prompted for input. If set to ``True`` the prompt
    will be the option name capitalized. A deprecated option cannot be
    prompted.
:param confirmation_prompt: Prompt a second time to confirm the
    value if it was prompted for. Can be set to a string instead of
    ``True`` to customize the message.
:param prompt_required: If set to ``False``, the user will be
    prompted for input only when the option was specified as a flag
    without a value.
:param hide_input: If this is ``True`` then the input on the prompt
    will be hidden from the user. This is useful for password input.
:param is_flag: forces this option to act as a flag.  The default is
                auto detection.
:param flag_value: which value should be used for this flag if it's
                   enabled.  This is set to a boolean automatically if
                   the option string contains a slash to mark two options.
:param multiple: if this is set to `True` then the argument is accepted
                 multiple times and recorded.  This is similar to ``nargs``
                 in how it works but supports arbitrary number of
                 arguments.
:param count: this flag makes an option increment an integer.
:param allow_from_autoenv: if this is enabled then the value of this
                           parameter will be pulled from an environment
                           variable in case a prefix is defined on the
                           context.
:param help: the help string.
:param hidden: hide this option from help outputs.
:param attrs: Other command arguments described in :class:`Parameter`.

.. versionchanged:: 8.4.0
    Non-basic ``flag_value`` types (not ``str``, ``int``, ``float``, or
    ``bool``) are passed through unchanged instead of being stringified.
    Previously, ``type=click.UNPROCESSED`` was required to preserve them.

.. versionchanged:: 8.2
    ``envvar`` used with ``flag_value`` will always use the ``flag_value``,
    previously it would use the value of the environment variable.

.. versionchanged:: 8.1
    Help text indentation is cleaned here instead of only in the
    ``@option`` decorator.

.. versionchanged:: 8.1
    The ``show_default`` parameter overrides
    ``Context.show_default``.

.. versionchanged:: 8.1
    The default of a single option boolean flag is not shown if the
    default value is ``False``.

.. versionchanged:: 8.0.1
    ``type`` is detected from ``flag_value`` if given, for basic Python
    types (``str``, ``int``, ``float``, ``bool``).

## Methods

- `__init__(self, param_decls: cabc.Sequence[str] | None=None, show_default: bool | str | None=None, prompt: bool | str=False, confirmation_prompt: bool | str=False, prompt_required: bool=True, hide_input: bool=False, is_flag: bool | None=None, flag_value: t.Any=UNSET, multiple: bool=False, count: bool=False, allow_from_autoenv: bool=True, type: types.ParamType[t.Any] | t.Any | None=None, help: str | None=None, hidden: bool=False, show_choices: bool=True, show_envvar: bool=False, deprecated: bool | str=False, **attrs: t.Any) -> None` (line 2983)
- `is_bool_flag(self) -> bool` (line 3061)
- `flag_activation_value(self) -> t.Any` (line 3070)
- `to_info_dict(self) -> dict[str, t.Any]` (line 3200)
- `get_default(self, ctx: Context, call: bool=True) -> t.Any | t.Callable[[], t.Any] | None` (line 3222)
- `get_error_hint(self, ctx: Context | None) -> str` (line 3254)
- `add_to_parser(self, parser: _OptionParser, ctx: Context) -> None` (line 3325)
- `get_help_spec(self, ctx: Context) -> str` (line 3367)
- `get_help_record(self, ctx: Context) -> tuple[str, str] | None` (line 3398)
- `get_help_extra(self, ctx: Context) -> types.OptionHelpExtra` (line 3423)
- `prompt_for_value(self, ctx: Context) -> t.Any` (line 3506)
- `resolve_envvar_value(self, ctx: Context) -> str | None` (line 3555)
- `value_from_envvar(self, ctx: Context) -> t.Any` (line 3579)
- `consume_value(self, ctx: Context, opts: cabc.Mapping[str, Parameter]) -> tuple[t.Any, ParameterSource]` (line 3627)
- `process_value(self, ctx: Context, value: t.Any) -> t.Any` (line 3683)
