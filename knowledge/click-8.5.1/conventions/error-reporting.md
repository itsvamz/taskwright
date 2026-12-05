---
type: "Convention"
title: "User errors go through Click exceptions"
description: "Invalid user input raises BadParameter / UsageError (ParamType.fail for types); messages are wrapped in gettext `_()`."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/pyproject.toml"
tags: ["convention"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "pyproject+curated"
---

# User errors go through Click exceptions

Invalid user input raises BadParameter / UsageError (ParamType.fail for types); messages are wrapped in gettext `_()`.
