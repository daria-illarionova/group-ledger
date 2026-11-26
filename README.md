# group-ledger

A command-line tool that reads a CSV of shared group expenses and works out who owes whom — down to the exact cent.

## Why

When a group of friends splits court bookings, snacks and taxis, someone always ends up fronting the money, and working out a fair settle-up by hand is error-prone. 

Splitting $10.00 three ways is also a small trap: each share is 333.33… cents, and naive rounding quietly loses a cent. 

group-ledger makes the split fair, repeatable and exact: every cent paid is accounted for, and the result is a short list of payments that brings everyone back to even.

## Usage

Requires uv and Python 3.14.

bash
git clone git@github.com:daria-illarionova/group-ledger.git
cd group-ledger
uv sync
uv run group-ledger examples/trip.csv

Input:
A CSV file with a header row and the columns payer, amount, description

Example CSV

csv
payer,amount,description
Daria,120.00,Court booking
Sam,45.50,Snacks
Alex,30,Taxi

Every expense is split evenly between everyone who appears as a payer.

Example Output

Daria         $120.00  Court booking
Sam            $45.50  Snacks
Alex           $30.00  Taxi

Balances
  Alex          -$35.17
  Daria          $54.83
  Sam           -$19.66

Settle up
  Alex pays Daria $35.17
  Sam pays Daria $19.66

A positive balance means the person is owed money; a negative balance means they owe money. Results go to stdout and log messages go to stderr, so uv run group-ledger examples/trip.csv 2>/dev/null prints the results only.

Configuration
Set with environment variables, or locally in a .env file (see .env.example). Real environment variables take precedence over .env.

Variable	Default	Description
GROUP_LEDGER_CURRENCY_SYMBOL	$	Symbol used when displaying amounts
GROUP_LEDGER_LOG_LEVEL	INFO	One of DEBUG, INFO, WARNING, ERROR

Invalid configuration stops the tool at startup with a clear message (exit code 2).

Errors
Invalid input is reported with its line number instead of a traceback, and the tool exits with code 1:

ERROR group_ledger: Invalid expenses file: Line 2: Invalid amount: '12.345'

## Design decisions

1. Money stored as integer cents
Money is stored as integer cents, never floats. Floats can't represent most decimal fractions exactly (0.1 + 0.2 != 0.3). Amounts are parsed from text straight into cents and only formatted back into dollars for display.

2. Leftover cents assigned in name order
Leftover cents go to people in name order. Each person gets the rounded-down share, and the remaining cents are handed out one each in alphabetical order. The shares always add up to the exact total, and the same input always gives the same result, regardless of the order names appear in.

3. Payment algorithm: at most n−1 transfers
Settle-up needs at most n − 1 payments. Debtors and creditors are matched in order, and each step pays the smaller of the two amounts, fully settling at least one person.

Invariants are tested, not just examples. 

Tests check rules that must hold for any input: shares sum to the total, balances sum to zero, and applying the settle-up payments brings every balance to zero.

Configuration is read and validated once, at startup. 

All settings live in one immutable Settings object, so a bad value fails fast instead of causing a confusing error later.


Development

bash
uv sync                          # install the project and dev tools
uv run pre-commit install        # run ruff and mypy before every commit

Run every check (lint, formatting, types, tests with coverage):

bash
uv run ruff check . && uv run ruff format --check . && uv run mypy src && uv run pytest --cov=group_ledger --cov-report=term-missing
Project structure
src/group_ledger/
├── __init__.py   # CLI entry point: arguments, config, logging, output
├── config.py     # Settings read and validated from the environment
├── errors.py     # GroupLedgerError and InvalidExpenseError
├── expenses.py   # CSV loading and row validation
├── ledger.py     # Splitting, balances and settle-up
└── money.py      # Parsing and formatting amounts in cents
tests/            # pytest tests, including invariant tests


## What I Learned

- **Financial Precision & Arithmetic:** Why monetary values should never be stored as floating-point numbers, and how to split amounts accurately without losing a cent.
- **Test-Driven Development (TDD):** Applying the Red-Green-Refactor cycle by writing tests first and verifying system invariants rather than relying solely on example-based tests.
- **Modern Python Tooling & Structure:** Organizing a Python package using `uv` and a `src/` layout, enforced with static type checking, linting, and automated pre-commit hooks.
- **Boundary Error Handling:** Catching failures at the system boundary to surface specific exceptions, actionable error messages, and meaningful CLI exit codes.
