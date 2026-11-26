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


'''
def parse_cents(text: str) -> int:
    """
    Function takes a dollar string amount and returns the whole number of cents

    Useful built-in functions:
    - fstring f"{cents:02s}" => '##'
    - text.strip() removes spaces from both ends
    - text.partition(".")
        "12.34".partition(".") -> ("12", ".", "34")
        "12".partition(".") -> ("12", "", "")
        "1.2.3".partition(".") -> ('1', '.', '2.3')
        "-2.50".partition(".") -> ('-2', '.', '50')
    - text.isdigit() checks whether a string contains only digits
    Note: "".isdigit() is False

    Raising errors: raise ValueError(f"Invalid amount: {text!r}")
    - !r shows the text in quotes

    >>> parse_cents("12.34")
    1234
    >>> parse_cents("12.3")
    1230
    >>> parse_cents("12")
    1200
    """
    sign = "-" if "-" in text else ""
    text = text.strip().strip("-")  # remove the whitespace, remove the negative

    # Case: empty case
    if text == "":
        raise ValueError(f"Invalid amount: {text!r}")

    dollars, dot, cents = text.partition(".")  # ('dollars', '.', 'cents')

    # Case: invalid text
    # a) dollars,cents are: non-int values (Need to exclude case where cents = '')
    # b) cents: multiple decimal dots "1.2".isdigit() => False Covered in (a)
    # c) cents: cents 3+ decimal places


    if (not dollars.isdigit()) or (not cents.isdigit()):
        raise ValueError(f"Invalid amount: {text!r}")
    if cents != "" and len(cents) > 2:
        raise ValueError(f"Invalid amount: {text!r}")

    if cents != "" and len(cents) > 2 and ((not dollars.isdigit()) or (not cents.isdigit())):
        raise ValueError(f"Invalid amount: {text!r}")

    # Case: dollars, cents are both valid
    # Combine the dollar + (possibly padded) cents as one string
    # Reasoning: cant convert them to int separately in case where
    # cents = "" => f"{cents:02s}" = '00' BUT int(f"{cents:02s}") = 0
    total = int(dollars + f"{cents:02s}")
    return total if sign == "" else -total
'''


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
