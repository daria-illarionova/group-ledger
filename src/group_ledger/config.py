import os
from dataclasses import dataclass
from typing import Self

VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}


@dataclass(frozen=True)
class Settings:
    currency_symbol: str = "$"
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> Self:
        symbol = os.environ.get("GROUP_LEDGER_CURRENCY_SYMBOL", "$")
        log_level = os.environ.get("GROUP_LEDGER_LOG_LEVEL", "INFO").upper()

        if not symbol:
            raise ValueError("GROUP_LEDGER_CURRENCY_SYMBOL must not be empty")
        if log_level not in VALID_LOG_LEVELS:
            raise ValueError(
                f"GROUP_LEDGER_LOG_LEVEL must be one of "
                f"{sorted(VALID_LOG_LEVELS)}, got {log_level!r}"
            )
        return cls(currency_symbol=symbol, log_level=log_level)
