from datetime import timedelta

import pytest

import click
from click.testing import CliRunner


def _cli(param_type, **option_kwargs):
    @click.command()
    @click.option("--timeout", type=param_type, **option_kwargs)
    def cli(timeout):
        click.echo(repr(timeout))

    return cli


def _invoke(cli, *args):
    return CliRunner().invoke(cli, list(args))


def test_exported_from_package():
    assert click.Duration is click.types.Duration


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("90s", timedelta(seconds=90)),
        ("1h30m", timedelta(hours=1, minutes=30)),
        ("2d", timedelta(days=2)),
        ("1w", timedelta(weeks=1)),
        ("250ms", timedelta(milliseconds=250)),
        ("1w2d3h4m5s6ms", timedelta(weeks=1, days=2, hours=3, minutes=4, seconds=5, milliseconds=6)),
        ("1.5h", timedelta(hours=1.5)),
        ("0s", timedelta(0)),
        ("45", timedelta(seconds=45)),
        ("2.5", timedelta(seconds=2.5)),
        ("  10m  ", timedelta(minutes=10)),
        ("5m", timedelta(minutes=5)),
        ("5ms", timedelta(milliseconds=5)),
    ],
)
def test_convert_valid(text, expected):
    assert click.Duration().convert(text, None, None) == expected


@pytest.mark.parametrize(
    "text",
    ["", "   ", "abc", "10x", "1H", "30m1h", "1h1h", "1h 30m", "-5s", "h", "1.5.2s", "1d-2h"],
)
def test_convert_invalid(text):
    with pytest.raises(click.BadParameter) as exc_info:
        click.Duration().convert(text, None, None)
    assert f"{text!r} is not a valid duration." in exc_info.value.message


@pytest.mark.parametrize(
    "value", [timedelta(minutes=3), timedelta(0), timedelta(seconds=-5)], ids=str
)
def test_timedelta_passthrough(value):
    # Rule 1: any timedelta, including zero and negative ones, comes back as the same object.
    assert click.Duration().convert(value, None, None) is value


def test_option_end_to_end():
    result = _invoke(_cli(click.Duration()), "--timeout", "1h30m")
    assert result.exit_code == 0
    assert result.output == "datetime.timedelta(seconds=5400)\n"


def test_string_default_is_converted():
    result = _invoke(_cli(click.Duration(), default="2m"))
    assert result.exit_code == 0
    assert result.output == "datetime.timedelta(seconds=120)\n"


def test_invalid_value_usage_error():
    result = _invoke(_cli(click.Duration()), "--timeout", "soon")
    assert result.exit_code == 2
    assert "Invalid value for '--timeout': 'soon' is not a valid duration." in result.output


def test_min_bound_inclusive_and_enforced():
    cli = _cli(click.Duration(min=timedelta(seconds=30)))
    ok = _invoke(cli, "--timeout", "30s")
    assert ok.exit_code == 0
    bad = _invoke(cli, "--timeout", "29s")
    assert bad.exit_code == 2
    assert "0:00:29 is shorter than the minimum of 0:00:30." in bad.output


def test_max_bound_inclusive_and_enforced():
    cli = _cli(click.Duration(max=timedelta(hours=1)))
    ok = _invoke(cli, "--timeout", "60m")
    assert ok.exit_code == 0
    bad = _invoke(cli, "--timeout", "1h1s")
    assert bad.exit_code == 2
    assert "1:00:01 is longer than the maximum of 1:00:00." in bad.output


def test_bounds_apply_to_timedelta_values():
    with pytest.raises(click.BadParameter):
        click.Duration(max=timedelta(seconds=1)).convert(timedelta(seconds=2), None, None)


def test_help_metavar():
    result = _invoke(_cli(click.Duration()), "--help")
    assert result.exit_code == 0
    assert "--timeout DURATION" in result.output


def test_info_dict():
    info = click.Duration(min=timedelta(seconds=1)).to_info_dict()
    assert info == {
        "param_type": "Duration",
        "name": "duration",
        "min": timedelta(seconds=1),
        "max": None,
    }


def test_repr():
    assert repr(click.Duration()) == "Duration"
