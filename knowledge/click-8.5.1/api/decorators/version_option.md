---
type: "Python Function"
title: "click.version_option"
description: "Add a ``--version`` option which immediately prints the version number and exits the program."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/decorators.py#L421"
tags: ["api", "decorators"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.version_option

Function in `src/click/decorators.py` (line 421).

```python
def version_option(version: str | None=None, *param_decls: str, package_name: str | None=None, prog_name: str | None=None, message: str | None=None, **kwargs: t.Any) -> t.Callable[[FC], FC]
```

## Docstring

Add a ``--version`` option which immediately prints the version
number and exits the program.

If ``version`` is not provided, Click will try to detect it using
:func:`importlib.metadata.version` to get the version for the
``package_name``.

If ``package_name`` is not provided, Click will try to detect it by
inspecting the stack frames. If the detected (or given) name does
not match an installed distribution, Click resolves it as an import
(top-level module) name via
:func:`importlib.metadata.packages_distributions`, so e.g. ``PIL``
resolves to the ``Pillow`` distribution.

.. note::
    The parameters and message variables accepted by this option are frozen: no new
    slots will be added, to keep the common case simple and predictable. Extra
    values have no single right format: a path can point to the entry point or to
    the module, and a Python version can be the full string or only ``X.Y``. If you
    need values it does not expose, such as a file path, the Python version, or git
    metadata, use :func:`custom_version_option` to render the output yourself.

:param version: The version number to show. If not provided, Click
    will try to detect it.
:param param_decls: One or more option names. Defaults to the single
    value ``"--version"``.
:param package_name: The package name to detect the version from. If
    not provided, Click will try to detect it.
:param prog_name: The name of the CLI to show in the message. If not
    provided, it will be detected from the command.
:param message: The message to show. The values ``%(prog)s``,
    ``%(package)s``, and ``%(version)s`` are available. Defaults to
    ``"%(prog)s, version %(version)s"``.
:param kwargs: Extra arguments are passed to :func:`option`.
:raise RuntimeError: ``version`` could not be detected.

.. versionchanged:: 8.0
    Add the ``package_name`` parameter, and the ``%(package)s``
    value for messages.

.. versionchanged:: 8.0
    Use :mod:`importlib.metadata` instead of ``pkg_resources``. The
    version is detected based on the package name, not the entry
    point name. The Python package name must match the installed
    package name, or be passed with ``package_name=``.

.. versionchanged:: 8.4.2
    When ``package_name`` does not match an installed distribution,
    Click now resolves it as an import (top-level module).
