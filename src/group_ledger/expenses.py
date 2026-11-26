import csv
import logging
from dataclasses import dataclass
from pathlib import Path

from group_ledger.errors import InvalidExpenseError
from group_ledger.money import parse_cents

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"payer", "amount", "description"}


@dataclass(frozen=True)
class Expense:
    payer: str
    amount_cents: int
    description: str


def load_expenses(path: Path) -> list[Expense]:
    """Read expenses from a CSV file with columns payer, amount, description."""
    logger.debug("Reading expenses from %s", path)
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise InvalidExpenseError(1, f"missing columns: {sorted(missing)}")

        expenses: list[Expense] = []
        for line_number, row in enumerate(reader, start=2):
            payer = (row["payer"] or "").strip()
            if not payer:
                raise InvalidExpenseError(line_number, "payer is empty")
            try:
                amount = parse_cents(row["amount"] or "")
            except ValueError as err:
                raise InvalidExpenseError(line_number, str(err)) from err
            if amount <= 0:
                raise InvalidExpenseError(line_number, "amount must be positive")
            description = (row["description"] or "").strip()
            expenses.append(Expense(payer, amount, description))

    logger.info("Loaded %d expenses from %s", len(expenses), path)
    return expenses
