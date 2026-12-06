# Click Help Renderer: Support for Markdown Output

## Background

Click is a popular Python library for creating command-line interfaces. It provides a flexible and powerful framework for building command-line applications. The `HelpFormatter` class in Click is responsible for formatting the help pages, including the options and arguments of a command. The `format_help()` and `format_options()` methods of `HelpFormatter` are used to generate the help text.

## Public API

class MarkdownHelpRenderer(click.HelpFormatter): __init__(self, help_option: str = '--help', pager: bool = True)

## Required behaviour

1. Usage: mycommand --help
outputs the help in Markdown format.
2. The MarkdownHelpRenderer can be used as a custom help renderer.
3. If help_option is set to '--markdown-help', the help will be rendered as Markdown.

## Examples

- ```bash
mycommand --help
```
- ```bash
mycommand --markdown-help
```

## Edge cases and errors

- If the help_option is set to '--help', the help will still be rendered in the default format.
- If an invalid option is provided, it will raise a click.BadParameter exception.

## Out of scope

The implementation of MarkdownHelpRenderer should not modify the default behavior of Click. It should only provide a new way to render help in Markdown format.
