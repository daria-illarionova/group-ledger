import argparse
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

from group_ledger.config import Settings
from group_ledger.errors import InvalidExpenseError
from group_ledger.expenses import load_expenses
from group_ledger.money import format_cents

logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(prog="group-ledger", description="Split shared group expenses.")
    parser.add_argument("expenses_file", type=Path, help="CSV with columns payer,amount,description")
    args = parser.parse_args()

    load_dotenv()
    try:
        settings = Settings.from_env()
    except ValueError as err:
        print(f"Configuration error: {err}", file=sys.stderr)
        sys.exit(2)

    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    try:
        expenses = load_expenses(args.expenses_file)
    except FileNotFoundError:
        logger.error("File not found: %s", args.expenses_file)
        sys.exit(1)
    except InvalidExpenseError as err:
        logger.error("Invalid expenses file: %s", err)
        sys.exit(1)

    for expense in expenses:
        amount = format_cents(expense.amount_cents, settings.currency_symbol)
        print(f"{expense.payer:<10} {amount:>10}  {expense.description}")
