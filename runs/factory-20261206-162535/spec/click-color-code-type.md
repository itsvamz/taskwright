# ColorCodeType: Validates and converts color codes to hexadecimal strings

## Background

Implement a `ColorCodeType` class that extends `click.ParamType` to validate and convert color codes to hexadecimal strings. This class should support both color names and hexadecimal strings, and handle invalid inputs appropriately.

## Public API

class ColorCodeType(click.ParamType): __init__(self, allow_hex=True)
    convert(self, value, param, ctx)
    shell_complete(self, ctx)
    get_metavar(self, ctx)
    to_info_dict(self, ctx)

## Required behaviour

1. A valid color code (e.g., '#FF0000') converts to a hexadecimal string ('#FF0000').
2. A color name (e.g., 'red') converts to a hexadecimal string ('#FF0000').
3. A hexadecimal string (e.g., '#00FF00') converts to a valid hexadecimal string ('#00FF00').

## Examples

- >>> ColorCodeType().convert('#FF0000', None, None)
'#FF0000'
- >>> ColorCodeType().convert('red', None, None)
'#FF0000'
- >>> ColorCodeType().convert('#00FF00', None, None)
'#00FF00'

## Edge cases and errors

- >>> ColorCodeType().convert('#FFFFFF00', None, None)
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
  File "click/core.py", line 1704, in invoke
    return ctx.invoke(self.callback, **ctx.params)
  File "click/core.py", line 1063, in invoke
    return self.make_context(self.info_name, args, **

## Out of scope

Handling color codes in a web application or GUI, or integrating with other libraries that handle color codes.
