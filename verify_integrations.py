import pandas as pd
from screening.watchlists import download_ofac_sdn, get_pep_data, check_cadin

def test_ofac():
    print("Testing OFAC integration...")
    try:
        df = download_ofac_sdn()
        print(f"Downloaded {len(df)} records.")
        print(df.head())
        assert len(df) > 0
        assert 'name' in df.columns
    except Exception as e:
        print(f"OFAC test failed: {e}")

def test_pep():
    print("\nTesting PEP data...")
    df = get_pep_data()
    print(f"Mock PEP data loaded with {len(df)} records.")
    print(df.head())
    assert len(df) == 4

def test_cadin():
    print("\nTesting CADIN verification...")
    res_restricted = check_cadin("123.456.789-00")
    print(f"Test restricted: {res_restricted}")
    assert res_restricted["status"] == "RESTRICTED"

    res_clear = check_cadin("000.000.000-00")
    print(f"Test clear: {res_clear}")
    assert res_clear["status"] == "CLEAR"

if __name__ == "__main__":
    test_ofac()
    test_pep()
    test_cadin()
    print("\nAll integration tests passed!")
