# Add a `Duration` parameter type to Click

## Background

Command-line tools often take time spans: timeouts, retry intervals, cache lifetimes. Today Click users have to accept a plain number and decide on a unit themselves, or write their own `ParamType`. Add a built-in `Duration` type that turns human-friendly strings such as `90s`, `1h30m` or `2d` into `datetime.timedelta` objects.

## Public API

- A new class `click.types.Duration`, also exported as `click.Duration`.
- Constructor: `Duration(min: datetime.timedelta | None = None, max: datetime.timedelta | None = None)`.
- It is a `click.ParamType` whose `name` is `"duration"`, so options using it show the metavar `DURATION` in `--help` (for example `--timeout DURATION`).

## Accepted values

1. Any `datetime.timedelta` instance, including a negative or zero one, is returned unchanged (the same object), after the bounds check in rule 7.
2. A string is one or more `<number><unit>` segments with **no separators** between them. The units are, in this order:
   `w` (weeks), `d` (days), `h` (hours), `m` (minutes), `s` (seconds), `ms` (milliseconds).
3. Each unit may appear **at most once** and units must appear **in the order listed above**. For example `1w2d3h4m5s6ms` is valid, `30m1h` and `1h1h` are not.
4. A number is a non-negative integer or decimal, such as `5` or `1.5`. Negative numbers, signs and malformed numbers such as `1.5.2` are invalid.
5. A string that is only a number (no unit), such as `45` or `2.5`, means that many **seconds**.
6. Units are lower case only (`1H` is invalid). Leading and trailing whitespace is ignored, but whitespace inside the value is not allowed (`1h 30m` is invalid). An empty or whitespace-only string is invalid. `0s` is valid and means a zero duration.

Examples: `90s` → 90 seconds, `1h30m` → 5400 seconds, `250ms` → 0.25 seconds, `1.5h` → 90 minutes.

## Bounds

7. `min` and `max` are inclusive limits and apply to every converted value, including `timedelta` inputs. A value equal to a bound is accepted.

## Errors

Use the normal `ParamType.fail` mechanism (raising `click.BadParameter`), with these exact messages. `{value!r}` is the Python `repr` of the original input; durations and bounds are formatted with `str()` of the `timedelta` (for example `0:00:30`):

- Invalid value: `{value!r} is not a valid duration.`
  On the command line this shows as, for example:
  `Error: Invalid value for '--timeout': 'soon' is not a valid duration.`
- Below `min`: `{duration} is shorter than the minimum of {min}.` (for example `0:00:29 is shorter than the minimum of 0:00:30.`)
- Above `max`: `{duration} is longer than the maximum of {max}.` (for example `1:00:01 is longer than the maximum of 1:00:00.`)

## Introspection

- `Duration(...).to_info_dict()` returns the standard keys plus `min` and `max`, for example:
  `{"param_type": "Duration", "name": "duration", "min": timedelta(seconds=1), "max": None}`.
- `repr(Duration())` is `"Duration"`.

## Out of scope

Shell completion for durations, negative duration strings (see rule 4), and units other than those listed above.
