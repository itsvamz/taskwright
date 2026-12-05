---
type: "Python Function"
title: "click.open_file"
description: "Open a file, with extra behavior to handle ``'-'`` to indicate a standard stream, lazy open on write, and atomic write. Similar to the behavior of the :class:`~click.File` param type."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/utils.py#L381"
tags: ["api", "utils"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.open_file

Function in `src/click/utils.py` (line 381).

```python
def open_file(filename: str | os.PathLike[str], mode: str='r', encoding: str | None=None, errors: str | None='strict', lazy: bool=False, atomic: bool=False) -> t.IO[t.Any]
```

## Docstring

Open a file, with extra behavior to handle ``'-'`` to indicate
a standard stream, lazy open on write, and atomic write. Similar to
the behavior of the :class:`~click.File` param type.

If ``'-'`` is given to open ``stdout`` or ``stdin``, the stream is
wrapped so that using it in a context manager will not close it.
This makes it possible to use the function without accidentally
closing a standard stream:

.. code-block:: python

    with open_file(filename) as f:
        ...

:param filename: The name or Path of the file to open, or ``'-'`` for
    ``stdin``/``stdout``.
:param mode: The mode in which to open the file.
:param encoding: The encoding to decode or encode a file opened in
    text mode.
:param errors: The error handling mode.
:param lazy: Wait to open the file until it is accessed. For read
    mode, the file is temporarily opened to raise access errors
    early, then closed until it is read again.
:param atomic: Write to a temporary file and replace the given file
    on close.

.. versionadded:: 3.0
