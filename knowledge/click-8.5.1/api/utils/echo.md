---
type: "Python Function"
title: "click.echo"
description: "Print a message and newline to stdout or a file. This should be used instead of :func:`print` because it provides better support for different data, files, and environments."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/utils.py#L240"
tags: ["api", "utils"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.echo

Function in `src/click/utils.py` (line 240).

```python
def echo(message: object=None, file: t.IO[t.Any] | None=None, nl: bool=True, err: bool=False, color: bool | None=None) -> None
```

## Docstring

Print a message and newline to stdout or a file. This should be
used instead of :func:`print` because it provides better support
for different data, files, and environments.

Compared to :func:`print`, this does the following:

-   Ensures that the output encoding is not misconfigured on Linux.
-   Supports Unicode in the Windows console.
-   Supports writing to binary outputs, and supports writing bytes
    to text outputs.
-   Removes ANSI color and style codes if the output does not look
    like an interactive terminal.
-   Always flushes the output.

:param message: The string or bytes to output. Other objects are
    converted to strings.
:param file: The file to write to. Defaults to ``stdout``.
:param err: Write to ``stderr`` instead of ``stdout``.
:param nl: Print a newline after the message. Enabled by default.
:param color: Force showing or hiding colors and other styles. By
    default Click will remove color if the output does not look like
    an interactive terminal.

.. versionchanged:: 8.5.0
    Colorama is no longer used for color on Windows.

.. versionchanged:: 6.0
    Support Unicode output on the Windows console. Click does not
    modify ``sys.stdout``, so ``sys.stdout.write()`` and ``print()``
    will still not support Unicode.

.. versionchanged:: 4.0
    Added the ``color`` parameter.

.. versionadded:: 3.0
    Added the ``err`` parameter.

.. versionchanged:: 2.0
    Support colors on Windows if colorama is installed.
