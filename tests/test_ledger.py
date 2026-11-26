import pytest

from group_ledger.expenses import Expense
from group_ledger.ledger import Transfer, compute_balances, settle_up, split_evenly


@pytest.mark.parametrize(
    ("total", "people", "expected"),
    [
        (900, ["A", "B", "C"], {"A": 300, "B": 300, "C": 300}),
        (1000, ["A", "B", "C"], {"A": 334, "B": 333, "C": 333}),
        (1001, ["C", "A", "B"], {"A": 334, "B": 334, "C": 333}),
        (5, ["A", "B", "C", "D", "E", "F"], {"A": 1, "B": 1, "C": 1, "D": 1, "E": 1, "F": 0}),
    ],
)
def test_split_evenly(total: int, people: list[str], expected: dict[str, int]) -> None:
    assert split_evenly(total, people) == expected


# Test checking the invariant across many totals.
@pytest.mark.parametrize("total", [0, 1, 999, 1000, 12345])
def test_split_evenly_never_loses_cents(total: int) -> None:
    assert sum(split_evenly(total, ["A", "B", "C"]).values()) == total


# Passes people in the order C, A, B, yet A and B get the extra cents.
# The order the names arrive in must not change the result.
def test_split_evenly_needs_people() -> None:
    with pytest.raises(ValueError):
        split_evenly(1000, [])


def test_duplicate_names() -> None:
    with pytest.raises(ValueError):
        split_evenly(1000, ["A", "B", "C", "A"])


TRIP = [
    Expense("Daria", 12000, "Court booking"),
    Expense("Sam", 4550, "Snacks"),
    Expense("Alex", 3000, "Taxi"),
]
PEOPLE = ["Alex", "Daria", "Sam"]


def test_compute_balances_example_trip() -> None:
    assert compute_balances(TRIP, PEOPLE) == {"Alex": -3517, "Daria": 5483, "Sam": -1966}


def test_balances_sum_to_zero() -> None:
    assert sum(compute_balances(TRIP, PEOPLE).values()) == 0


# Test settle_up


# Test debtor to creditor transfers
def test_settle_up_example_trip() -> None:
    balances = compute_balances(TRIP, PEOPLE)

    transfers = settle_up(balances)

    assert transfers == [
        Transfer("Alex", "Daria", 3517),
        Transfer("Sam", "Daria", 1966),
    ]


def apply_transfers(balances: dict[str, int], transfers: list[Transfer]) -> dict[str, int]:
    result = dict(balances)
    for transfer in transfers:
        result[transfer.debtor] += transfer.amount_cents
        result[transfer.creditor] -= transfer.amount_cents
    return result


@pytest.mark.parametrize(
    "balances",
    [
        {"Alex": -3517, "Daria": 5483, "Sam": -1966},
        {"A": -500, "B": 300, "C": 200},
        {"A": -100, "B": -200, "C": 150, "D": 150},
        {"A": 0, "B": 0},
    ],
)
# Test: apply every transfer to a copy of the balances
# (the debtor's balance goes up by the amount, the creditor's goes down)
# Then assert every balance is 0.
def test_settle_up_clears_every_balance(balances: dict[str, int]) -> None:
    transfers = settle_up(balances)

    assert all(amount == 0 for amount in apply_transfers(balances, transfers).values())
    assert all(t.amount_cents > 0 for t in transfers)
    assert len(transfers) <= len(balances) - 1


# Balances that don't add up to zero raise ValueError
def test_settle_up_rejects_unbalanced_input() -> None:
    with pytest.raises(ValueError, match="sum to zero"):
        settle_up({"A": 100, "B": -50})
