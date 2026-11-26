from pathlib import Path

import pytest

from group_ledger.errors import InvalidExpenseError
from group_ledger.expenses import Expense, load_expenses


def write_csv(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "expenses.csv"
    path.write_text(content, encoding="utf-8")
    return path


def test_loads_valid_rows(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "payer,amount,description\nDaria,12.50,Snacks\n")

    expenses = load_expenses(path)

    assert expenses == [Expense("Daria", 1250, "Snacks")]


def test_invalid_amount_reports_line_number(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "payer,amount,description\nDaria,1.00,Ok\nSam,abc,Bad\n")

    with pytest.raises(InvalidExpenseError) as exc_info:
        load_expenses(path)

    assert exc_info.value.line_number == 3


"""
tmp_path 
- is a pytest fixture: a fresh, empty folder for each test, deleted automatically. 

write_csv 
- helper that creates a test CSV file
Note: In the CSV text, \n ends a line. The header is line 1, so the first data row is line 2.

exc_info 
- keeps the raised error, so the test can check its attributes, such as line_number.

Write three more tests, following the second one:

A file missing the amount column raises InvalidExpenseError (its line_number is 1).
A row with an empty payer raises it, with the correct line number.
A row with amount 0 raises it, and exc_info.value.reason is "amount must be positive".
"""


def test_missing_amount_column_raises(tmp_path: Path) -> None:
    """
    The error is about the header itself, so line_number is 1.
    "payer,description\nDaria,Snacks\n"

    payer,description     ← line 1: the header, with no "amount" column
    Daria,Snacks          ← line 2

    The reason will be "missing columns: ['amount']".
    Checking "amount" in ...reason confirms the error names the right column,
    without depending on the exact list formatting.
    """
    path = write_csv(tmp_path, "payer,description\nDaria,Snacks\n")

    with pytest.raises(InvalidExpenseError) as exc_info:
        load_expenses(path)

    assert exc_info.value.line_number == 1
    assert "amount" in exc_info.value.reason


def test_empty_payer_raises_with_line_number(tmp_path: Path) -> None:
    """
    "payer,amount,description\nDaria,10.00,Ok\n,5.00,No payer\n"

    payer,amount,description   ← line 1
    Daria,10.00,Ok             ← line 2: a valid row
    ,5.00,No payer             ← line 3: the first field (payer) is empty

    Putting a valid row first is deliberate.
    If the bad row were line 2, a buggy function that always reported line 2 would still pass.
    With the bad row on line 3, the test proves the line number is actually counted.
    """
    path = write_csv(
        tmp_path,
        "payer,amount,description\nDaria,10.00,Ok\n,5.00,No payer\n",
    )

    with pytest.raises(InvalidExpenseError) as exc_info:
        load_expenses(path)

    assert exc_info.value.line_number == 3
    assert exc_info.value.reason == "payer is empty"


def test_zero_amount_raises(tmp_path: Path) -> None:
    """
    This test checks two things: the line number, and the exact reason.
    Checking only that some InvalidExpenseError was raised could pass for the wrong reason.

    "payer,amount,description\nDaria,0,Free\n"

    payer,amount,description   ← line 1
    Daria,0,Free               ← line 2: "0" parses fine (0 cents), then fails the "must be positive" check
    """
    path = write_csv(tmp_path, "payer,amount,description\nDaria,0,Free\n")

    with pytest.raises(InvalidExpenseError) as exc_info:
        load_expenses(path)

    assert exc_info.value.line_number == 2
    assert exc_info.value.reason == "amount must be positive"
