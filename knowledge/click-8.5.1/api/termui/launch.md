---
type: "Python Function"
title: "click.launch"
description: "This function launches the given URL (or filename) in the default viewer application for this file type.  If this is an executable, it might launch the executable in a new session.  The return value is the exit code of the launched applicat"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/termui.py#L923"
tags: ["api", "termui"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.launch

Function in `src/click/termui.py` (line 923).

```python
def launch(url: str, wait: bool=False, locate: bool=False) -> int
```

## Docstring

This function launches the given URL (or filename) in the default
viewer application for this file type.  If this is an executable, it
might launch the executable in a new session.  The return value is
the exit code of the launched application.  Usually, ``0`` indicates
success.

Examples::

    click.launch('https://click.palletsprojects.com/')
    click.launch('/my/downloaded/file', locate=True)

.. versionadded:: 2.0

:param url: URL or filename of the thing to launch.
:param wait: Wait for the program to exit before returning. This
    only works if the launched program blocks. In particular,
    ``xdg-open`` on Linux does not block.
:param locate: if this is set to `True` then instead of launching the
               application associated with the URL it will attempt to
               launch a file manager with the file located.  This
               might have weird effects if the URL does not point to
               the filesystem.
