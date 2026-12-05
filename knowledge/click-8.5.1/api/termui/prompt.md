---
type: "Python Function"
title: "click.prompt"
description: "Prompts a user for input.  This is a convenience function that can be used to prompt a user for input later."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L168"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.prompt

Function in `src/click/termui.py` (line 168).

```python
def prompt(text: str, default: V | str | None=None, hide_input: bool=False, confirmation_prompt: bool | str=False, type: ParamType[V, str] | type[V] | None=None, value_proc: t.Callable[[str], V] | None=None, prompt_suffix: str=': ', show_default: bool | str=True, err: bool=False, show_choices: bool=True) -> V
```

## Docstring

Prompts a user for input.  This is a convenience function that can
be used to prompt a user for input later.

If the user aborts the input by sending an interrupt signal, this
function will catch it and raise a :exc:`Abort` exception.

:param text: the text to show for the prompt.
:param default: the default value to use if no input happens.  If this
                is not given it will prompt until it's aborted.
:param hide_input: if this is set to true then the input value will
                   be hidden.
:param confirmation_prompt: Prompt a second time to confirm the
    value. Can be set to a string instead of ``True`` to customize
    the message.
:param type: the type to use to check the value against.
:param value_proc: if this parameter is provided it's a function that
                   is invoked instead of the type conversion to
                   convert a value.
:param prompt_suffix: a suffix that should be added to the prompt.
:param show_default: shows or hides the default value in the prompt.
                     If this value is a string, it shows that string
                     in parentheses instead of the actual value.
:param err: if set to true the file defaults to ``stderr`` instead of
            ``stdout``, the same as with echo.
:param show_choices: Show or hide choices if the passed type is a Choice.
                     For example if type is a Choice of either day or week,
                     show_choices is true and text is "Group by" then the
                     prompt will be "Group by (day, week): ".

.. versionchanged:: 8.5.0
    Generically typed: the return type is narrowed by ``type``,
    ``value_proc``, or ``default`` instead of being ``Any``. Runtime
    behavior is unchanged.

.. versionchanged:: 8.3.3
    ``show_default`` can be a string to show a custom value instead
    of the actual default, matching the help text behavior.

.. versionchanged:: 8.3.1
    A space is no longer appended to the prompt.

.. versionadded:: 8.0
    ``confirmation_prompt`` can be a custom string.

.. versionadded:: 7.0
    Added the ``show_choices`` parameter.

.. versionadded:: 6.0
    Added unicode support for cmd.exe on Windows.

.. versionadded:: 4.0
    Added the `err` parameter.
