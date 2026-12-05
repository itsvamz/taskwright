---
type: "Python Class"
title: "click.Path"
description: "The ``Path`` type is similar to the :class:`File` type, but returns the filename instead of an open file. Various checks can be enabled to validate the type of file and permissions."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/types.py#L1059"
tags: ["api", "types"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.Path

Class in `src/click/types.py` (line 1059).

Bases: [`ParamType[_PathT_co, str | os.PathLike[str]]`](/api/types/ParamType.md), `t.Generic[_PathT_co]`

## Docstring

The ``Path`` type is similar to the :class:`File` type, but
returns the filename instead of an open file. Various checks can be
enabled to validate the type of file and permissions.

:param exists: The file or directory needs to exist for the value to
    be valid. If this is not set to ``True``, and the file does not
    exist, then all further checks are silently skipped.
:param file_okay: Allow a file as a value.
:param dir_okay: Allow a directory as a value.
:param readable: if true, a readable check is performed.
:param writable: if true, a writable check is performed.
:param executable: if true, an executable check is performed.
:param resolve_path: Make the value absolute and resolve any
    symlinks. A ``~`` is not expanded, as this is supposed to be
    done by the shell only.
:param allow_dash: Allow a single dash as a value, which indicates
    a standard stream (but does not open it). Use
    :func:`~click.open_file` to handle opening this value.
:param path_type: Convert the incoming path value to this type. If
    ``None``, keep Python's default, which is ``str``. Useful to
    convert to :class:`pathlib.Path`.

.. versionchanged:: 8.5.1
    Reveal the actual type of the value as converted from raw input.

.. versionchanged:: 8.1
    Added the ``executable`` parameter.

.. versionchanged:: 8.0
    Allow passing ``path_type=pathlib.Path``.

.. versionchanged:: 6.0
    Added the ``allow_dash`` parameter.

## Methods

- `__init__(self, exists: bool=False, file_okay: bool=True, dir_okay: bool=True, writable: bool=False, readable: bool=True, resolve_path: bool=False, allow_dash: bool=False, path_type: type[_PathT_co] | None=None, executable: bool=False) -> None` (line 1107)
- `to_info_dict(self) -> PathInfoDict` (line 1136)
- `coerce_path_result(self, value: str | os.PathLike[str]) -> _PathT_co` (line 1147)
- `convert(self, value: str | os.PathLike[str], param: Parameter | None, ctx: Context | None) -> _PathT_co` (line 1161)
- `shell_complete(self, ctx: Context, param: Parameter, incomplete: str) -> list[CompletionItem]` (line 1235)
