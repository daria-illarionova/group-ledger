from dotenv import load_dotenv

from group_ledger.config import Settings
from group_ledger.money import format_cents

# Updated main() function following the introduction of config file.
"""
def main() -> None:
    for cents in (1234, 5, -250):
        print(format_cents(cents))
"""


def main() -> None:
    load_dotenv()
    settings = Settings.from_env()
    for cents in (1234, 5, -250):
        print(format_cents(cents, settings.currency_symbol))
