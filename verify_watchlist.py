from screening.watchlists import load_local_watchlist, add_to_watchlist, remove_from_watchlist, WATCHLIST_FILE
import os
import pandas as pd

def test_watchlist_manager():
    print("Testing Watchlist Manager...")

    # Cleanup if exists
    if WATCHLIST_FILE.exists():
        os.remove(WATCHLIST_FILE)

    # Test initial load
    df = load_local_watchlist()
    assert len(df) == 0

    # Test adding
    res = add_to_watchlist("BAD ACTOR", "CPF123", "Sanctions", "Suspicious behavior")
    assert res is True
    df = load_local_watchlist()
    assert len(df) == 1
    assert df.iloc[0]['name'] == "BAD ACTOR"

    # Test duplicate prevention
    res = add_to_watchlist("BAD ACTOR", "CPF123", "Sanctions", "Suspicious behavior")
    assert res is False
    df = load_local_watchlist()
    assert len(df) == 1

    # Test removing
    res = remove_from_watchlist(0)
    assert res is True
    df = load_local_watchlist()
    assert len(df) == 0

    print("Watchlist Manager tests passed!")

if __name__ == "__main__":
    test_watchlist_manager()
