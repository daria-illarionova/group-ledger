from group_ledger.money import format_cents


def main() -> None:
    for cents in (1234, 5, -250):
        print(format_cents(cents))
