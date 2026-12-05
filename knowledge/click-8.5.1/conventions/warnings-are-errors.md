---
type: "Convention"
title: "Warnings fail the test suite"
description: "pytest filterwarnings = ['error']. New code must not emit warnings (including DeprecationWarning) unless a test expects them."
resource: "https://github.com/pallets/click/blob/cf19179e8e2fd54c601378cec9e0d21bb12b6fb1/pyproject.toml"
tags: ["convention"]
generated: {"by": "taskwright/0.1.0", "at": "2026-12-05T08:24:11Z"}
x-taskwright-provenance: "pyproject+curated"
---

# Warnings fail the test suite

pytest filterwarnings = ['error']. New code must not emit warnings (including DeprecationWarning) unless a test expects them.
