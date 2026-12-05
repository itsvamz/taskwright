---
type: "Design Guidance"
title: "CLI Design Opinions"
description: "Click documentation page docs/design-opinions.md, verbatim at the base commit."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/docs/design-opinions.md"
tags: ["docs"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "verbatim"
---

# CLI Design Opinions

```{currentmodule} click
```
A penny for your thoughts...

```{contents}
:depth: 1
:local: true
```

## Options over arguments
{ref}`Positional arguments <arguments>` should be used sparingly, and if used should be required:
- The more positional arguments there are, the more confusing the CLI invocation becomes to read. (This is true of Python too.)
- Making some arguments optional, or arbitrary length, can make it harder to reason about. The parser handles this consistently by filling left to right, with an error if there is a non-optional unfilled after that. But that's not obvious to a user just looking at a command line.
- A command should be doing one thing, and the arguments should be related directly to that.
    - A group, where the argument is the sub-command name.
    - A command acts on some files.
    - A command looks at a source and acts on a destination.
