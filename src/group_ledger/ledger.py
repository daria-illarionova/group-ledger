from dataclasses import dataclass

from group_ledger.expenses import Expense


def split_evenly(total_cents: int, people: list[str]) -> dict[str, int]:
    """Split an amount evenly, giving leftover cents to people in name order.

    The shares always add up to exactly total_cents.

    >>> split_evenly(1000, ["Sam", "Alex", "Daria"])
    {'Sam': 333, 'Alex': 334, 'Daria': 333}
    """
    # Case: Empty group
    # Raise ValueError - Prevent Division by Zero Error
    if not people:
        raise ValueError("Invalid group: people is empty")

    # Case: Duplicate names
    if len(set(people)) != len(people):
        raise ValueError("Invalid group: duplicate names")

    base, remainder = divmod(total_cents, len(people))

    # Dictionary mapping people to their base share (even split)
    split_expenses = dict.fromkeys(people, base)

    # The first remainder people (those with index < remainder) in sorted order get base + 1
    for index, person in enumerate(sorted(people)):
        if index < remainder:  # Don't need to decrement remainder as index increments instead.
            split_expenses[person] += 1

    if sum(split_expenses.values()) != total_cents:
        raise ValueError("Shares must sum up to the total")

    return split_expenses


def compute_balances(expenses: list[Expense], people: list[str]) -> dict[str, int]:
    """Compute the balance of each person.

    The balances always add up exactly to 0.
    """

    balances = dict.fromkeys(people, 0)

    for expense in expenses:
        # Case: A payer who isn't in people will cause a KeyError
        if expense.payer not in balances:
            raise ValueError(f"Payer {expense.payer!r} is not in the group")

        balances[expense.payer] += expense.amount_cents
        shares = split_evenly(expense.amount_cents, people)

        for person, share in shares.items():
            balances[person] -= share

    if sum(balances.values()) != 0:
        raise ValueError("Balances must sum to zero")

    return balances


@dataclass(frozen=True)
class Transfer:
    debtor: str
    creditor: str
    amount_cents: int


def settle_up(balances: dict[str, int]) -> list[Transfer]:
    """Returns payments that bring every balance to zero."""
    if sum(balances.values()) != 0:
        raise ValueError("Balances must sum to zero")

    debtors = sorted((name, -amount) for name, amount in balances.items() if amount < 0)
    creditors = sorted((name, amount) for name, amount in balances.items() if amount > 0)

    transfers: list[Transfer] = []
    d = c = 0
    while d < len(debtors) and c < len(creditors):
        debtor, owes = debtors[d]
        creditor, owed = creditors[c]
        amount = min(owes, owed)
        transfers.append(Transfer(debtor, creditor, amount))
        debtors[d] = (debtor, owes - amount)
        creditors[c] = (creditor, owed - amount)
        if debtors[d][1] == 0:
            d += 1
        if creditors[c][1] == 0:
            c += 1
    return transfers


""" NOTES:
split_evenly
Step 1 of Calculating who owes whom: Split each expense evenly among everyone in the group
Rules for splitting money without losing cents:
    1. Everyone gets the rounded-down share:
        base, remainder = divmod(total_cents, len(people))
        - Gives the rounded-down share and the number of leftover cents
        - Everyone gets <base>

        Example: 1000, 3
        base = 333, (1000 // 3 = 333)
        remainder = 1, (1000 % 3 = 1)
    2. The leftover cents are distributed one-each to the first people in a fixed order (sorted by name)
        Ensures the result is always the same.
        - The first remainder people (those with index < remainder) in sorted order get base + 1
    
    Note for distributing money:
    To arrange people in a fixed order - sorted(people)
    To get the position of each person - for index, person in enumerate(sorted(people)):
    
    3. The result a dictionary mapping {"<person>": <amount: int>}
    The sum of all <amount>s must add up exactly to the total_cents.
Rule Invariants (True for any input)
    - Shares always sum up to the total
    - All balances sum to zero.
    - After applying settle-up transfers, every balance is zero; transfers ≤ people - 1.

     
compute_balances
Step 2 of Calculating who owes whom: Work out the balance for each person
The balance of each person is what they paid, minus their share of everything.
- Positive means they're owed money; negative means they owe money.

Recall Expense(payer: str, amount_cents: int, description:str)

Logic:
1. Start everyone in people at 0.
2. For each expense, add the amount to the payer's balance, because they paid it.
3. Then subtract each person's share, using split_evenly(expense.amount_cents, people).


settle_up
Step 3 of Calculating who owes whom: Settle up. Converting the balances into a list of payments;"Who pays who"

How settle_up works:
- It splits people into debtors (negative balance) and creditors (positive balance). 
Debtors' amounts are flipped to positive, which makes the arithmetic easier.
- It walks through both lists at once, using one index per list.
- Each step makes the current debtor pay the current creditor the smaller of the two amounts. 
That completely settles at least one of them.
- Whoever reaches zero is done, so that list moves on to its next person.
- The result never needs more than (number of people - 1) payments.
"""
