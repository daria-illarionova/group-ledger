import pytest

from group_ledger.config import Settings

"""
How monkeypatch works: 
pytest provides it when you add a parameter with that name. 

monkeypatch.setenv("NAME", "value") and monkeypatch.delenv("NAME", raising=False) 
change environment variables for this test only. 

pytest undoes the change automatically afterwards, so tests can't affect each other. 

raising=False means "don't complain if the variable wasn't set in the first place".
"""


def test_defaults_when_env_not_set(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GROUP_LEDGER_CURRENCY_SYMBOL", raising=False)
    monkeypatch.delenv("GROUP_LEDGER_LOG_LEVEL", raising=False)

    settings = Settings.from_env()

    assert settings == Settings()


"""
Write four more tests:

A custom symbol is read: set the symbol variable to "€", then check settings.currency_symbol.
A lowercase log level works: set "debug", and expect "DEBUG".
An invalid log level raises ValueError. (Use pytest.raises, as in Part 3.)
An empty symbol raises ValueError. Set the variable to "".

Arrange: monkeypatch.setenv("GROUP_LEDGER_<...>", "<>")

Act: settings = Settings.from_env()

Assert: Check the resulting value, or (for the error cases) that the right error is raised
"""


def test_custom_currency_symbol_is_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROUP_LEDGER_CURRENCY_SYMBOL", "€")

    settings = Settings.from_env()

    assert settings.currency_symbol == "€"


def test_lowercase_log_level_is_normalized(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROUP_LEDGER_LOG_LEVEL", "debug")

    settings = Settings.from_env()

    assert settings.log_level == "DEBUG"


def test_invalid_log_level_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROUP_LEDGER_LOG_LEVEL", "loud")

    with pytest.raises(ValueError, match="GROUP_LEDGER_LOG_LEVEL"):
        Settings.from_env()


def test_empty_currency_symbol_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GROUP_LEDGER_CURRENCY_SYMBOL", "")

    with pytest.raises(ValueError, match="GROUP_LEDGER_CURRENCY_SYMBOL"):
        Settings.from_env()
