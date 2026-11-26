class GroupLedgerError(Exception):
    """Base class for every error raised by group-ledger."""


class InvalidExpenseError(GroupLedgerError):
    """A row in the expenses file is invalid."""

    def __init__(self, line_number: int, reason: str) -> None:
        super().__init__(f"Line {line_number}: {reason}")
        self.line_number = line_number
        self.reason = reason
