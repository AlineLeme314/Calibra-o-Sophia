import pytest
import pandas as pd
import os
from screening.watchlists import (
    get_pep_data,
    check_cadin,
    load_local_watchlist,
    add_to_watchlist,
    remove_from_watchlist,
    WATCHLIST_FILE
)
from screening.matching import match_name

def test_pep_data():
    df = get_pep_data()
    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert "name" in df.columns

def test_cadin_check():
    res = check_cadin("123.456.789-00")
    assert res["status"] == "RESTRICTED"
    res = check_cadin("000.000.000-00")
    assert res["status"] == "CLEAR"

def test_local_watchlist_lifecycle():
    # Setup: ensure clean state
    if WATCHLIST_FILE.exists():
        os.remove(WATCHLIST_FILE)

    # Add
    assert add_to_watchlist("TEST USER", "ID123", "Other", "Notes") is True
    df = load_local_watchlist()
    assert len(df) == 1
    assert df.iloc[0]['name'] == "TEST USER"

    # Duplicate
    assert add_to_watchlist("TEST USER", "ID123", "Other", "Notes") is False
    assert len(load_local_watchlist()) == 1

    # Remove
    assert remove_from_watchlist(0) is True
    assert len(load_local_watchlist()) == 0

def test_fuzzy_matching():
    data = pd.DataFrame([
        {"name": "LUIZ INACIO LULA DA SILVA", "id": 1},
        {"name": "JOE BIDEN", "id": 2}
    ])

    # Exact
    matches = match_name("LUIZ INACIO LULA DA SILVA", data)
    assert len(matches) > 0
    assert matches[0]['id'] == 1

    # Fuzzy
    matches = match_name("LULA SILVA", data, threshold=80)
    assert len(matches) > 0
    assert matches[0]['id'] == 1

    # No match
    matches = match_name("CLEAN", data, threshold=90)
    assert len(matches) == 0

@pytest.mark.skip(reason="Depends on external network and might be slow")
def test_ofac_download():
    from screening.watchlists import download_ofac_sdn
    df = download_ofac_sdn()
    assert not df.empty
    assert "name" in df.columns
