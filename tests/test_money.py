import pytest

from group_ledger.money import format_cents, parse_cents


@pytest.mark.parametrize(
    ("cents", "expected"),
    [
        (1234, "$12.34"),
        (5, "$0.05"),
        (-250, "-$2.50"),
        (0, "$0.00"),
        (100, "$1.00"),
        # test case that fails (1, "$1.00"), format_cents(1) => "$0.01"
    ],
)
def test_format_cents(cents: int, expected: str) -> None:
    assert format_cents(cents) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("12.34", 1234),
        ("12", 1200),
        ("12.3", 1230),
        ("0.05", 5),
        ("-2.50", -250),
        (" 7.00 ", 700),
    ],
)
def test_parse_cents_valid(text: str, expected: int) -> None:
    assert parse_cents(text) == expected


@pytest.mark.parametrize("text", ["", "abc", "1.234", "1.2.3", "12.", "-", "--5"])
def test_parse_cents_invalid(text: str) -> None:
    with pytest.raises(ValueError):
        parse_cents(text)
