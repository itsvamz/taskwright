---
type: "Python Function"
title: "click.wrap_text"
description: "A helper function that intelligently wraps text.  By default, it assumes that it operates on a single paragraph of text but if the `preserve_paragraphs` parameter is provided it will intelligently handle paragraphs (defined by two empty lin"
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/formatting.py#L31"
tags: ["api", "formatting"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "ast"
x-taskwright-commit: "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
---

# click.wrap_text

Function in `src/click/formatting.py` (line 31).

```python
def wrap_text(text: str, width: int=78, initial_indent: str='', subsequent_indent: str='', preserve_paragraphs: bool=False) -> str
```

## Docstring

A helper function that intelligently wraps text.  By default, it
assumes that it operates on a single paragraph of text but if the
`preserve_paragraphs` parameter is provided it will intelligently
handle paragraphs (defined by two empty lines).

If paragraphs are handled, a paragraph can be prefixed with an empty
line containing the ``\b`` character (``\x08``) to indicate that
no rewrapping should happen in that block.

:param text: the text that should be rewrapped.
:param width: the maximum width for the text.
:param initial_indent: the initial indent that should be placed on the
                       first line as a string.
:param subsequent_indent: the indent string that should be placed on
                          each consecutive line.
:param preserve_paragraphs: if this flag is set then the wrapping will
                            intelligently handle paragraphs.

.. versionchanged:: 8.4.0
    Width is measured in visible characters. ANSI escape sequences in
    ``text``, ``initial_indent``, or ``subsequent_indent`` no longer
    count toward the width budget, so styled input wraps based on what
    the user sees instead of raw byte length.
