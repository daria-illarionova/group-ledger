def format_cents(cents: int, symbol: str = "$") -> str:
    """
    Function takes a whole number of cents and returns a dollar string

    Using f-string to format output
    f"{<variable>:02d}"
    :02d
    - means "show this as an integer (d), at least 2 chars wide (2), padded with zeros (0)"
    - handles both cases of double and single digit

    >>> format_cents(1234)
    '$12.34'
    >>> format_cents(5)
    '$0.05'
    >>> format_cents(-250)
    '-$2.50'
    """
    sign = "-" if cents < 0 else ""

    dollars, remaining_cents = divmod(abs(cents), 100)

    # equivalent to building a string
    # (IF cents < 0: "-") + "$" + str(dollars) + "." + f"{remaining_cents:02d}"
    return f"{sign}{symbol}{dollars}.{remaining_cents:02d}"


def parse_cents(text: str) -> int:
    """
    Function takes a dollar string amount and returns the number of cents.
    """
    cleaned = text.strip()
    sign = 1
    if cleaned.startswith("-"):
        sign = -1
        cleaned = cleaned[1:]

    dollars, dot, cents = cleaned.partition(".")

    if not dollars.isdigit():
        raise ValueError(f"Invalid amount: {text!r}")

    if dot and not (cents.isdigit() and len(cents) <= 2):
        raise ValueError(f"Invalid amount: {text!r}")

    return sign * (int(dollars) * 100 + int(cents.ljust(2, "0")))
