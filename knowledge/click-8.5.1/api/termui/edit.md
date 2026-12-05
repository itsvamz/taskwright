---
type: "Python Function"
title: "click.edit"
description: "Edits the given text in the defined editor.  If an editor is given (should be the full path to the executable but the regular operating system search path is used for finding the executable) it overrides the detected editor.  Optionally, so"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L848"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.edit

Function in `src/click/termui.py` (line 848).

```python
def edit(text: str | bytes | bytearray | None=None, editor: str | None=None, env: cabc.Mapping[str, str] | None=None, require_save: bool=True, extension: str='.txt', filename: str | os.PathLike[str] | cabc.Iterable[str | os.PathLike[str]] | None=None) -> str | bytes | bytearray | None
```

## Docstring

Edits the given text in the defined editor.  If an editor is given
(should be the full path to the executable but the regular operating
system search path is used for finding the executable) it overrides
the detected editor.  Optionally, some environment variables can be
used.  If the editor is closed without changes, `None` is returned.  In
case a file is edited directly the return value is always `None` and
`require_save` and `extension` are ignored.

If the editor cannot be opened a :exc:`UsageError` is raised.

Note for Windows: to simplify cross-platform usage, the newlines are
automatically converted from POSIX to Windows and vice versa.  As such,
the message here will have ``\n`` as newline markers.

.. warning::

    The contract of this utility is that the editor command blocks until
    the editing session is over: Click waits for it to exit before
    reading the file back and cleaning it up. Editors whose command
    launches the real editor in the background and exits immediately
    break that contract. Click then returns before editing begins and
    removes the temporary file while the editor still has it open. See
    :ref:`edit-wait` to make such editors wait.

:param text: the text to edit.
:param editor: optionally the editor to use.  Defaults to automatic
               detection.
:param env: environment variables to forward to the editor.
:param require_save: if this is true, then not saving in the editor
                     will make the return value become `None`.
:param extension: the extension to tell the editor about.  This defaults
                  to `.txt` but changing this might change syntax
                  highlighting.
:param filename: if provided it will edit this file instead of the
                 provided text contents.  It will not use a temporary
                 file as an indirection in that case. It accepts a path
                 or any iterable of paths. If the editor supports
                 editing multiple files at once, a sequence of files may
                 be passed as well. Invoke `click.file` once per file
                 instead if multiple files cannot be managed at once or
                 editing the files serially is desired.

.. versionchanged:: 8.2.0
    ``filename`` now accepts any ``Iterable[str]`` in addition to a ``str``
    if the ``editor`` supports editing multiple files at once.

.. versionchanged:: 8.5.0
    ``filename`` accepts ``os.PathLike`` values in addition to strings.
