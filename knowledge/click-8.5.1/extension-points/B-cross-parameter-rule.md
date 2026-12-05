---
type: "Extension Point"
title: "Cross-parameter validation rule"
description: "Command.parse_args() and Parameter.handle_parse_result() see every parameter's value and source; rules that relate several parameters hook in here."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/src/click/core.py"
tags: ["extension-point", "B-cross-parameter-rule"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "curated"
---

# Cross-parameter validation rule (B-cross-parameter-rule)

Command.parse_args() and Parameter.handle_parse_result() see every parameter's value and source; rules that relate several parameters hook in here.

## Related API

- [click.Command](/api/core/Command.md)
- [click.Parameter](/api/core/Parameter.md)
- [click.Option](/api/core/Option.md)
