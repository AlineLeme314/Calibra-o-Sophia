from screening.matching import match_name
import pandas as pd

def test_matching():
    print("Testing Fuzzy Matching...")

    data = pd.DataFrame([
        {"name": "LUIZ INACIO LULA DA SILVA", "role": "President"},
        {"name": "GERALDO JOSE RODRIGUES ALCKMIN FILHO", "role": "VP"},
        {"name": "BAD ACTOR", "role": "Sanctions"},
        {"name": "VLADIMIR PUTIN", "role": "Foreign Leader"},
    ])

    # Exact match
    res = match_name("LUIZ INACIO LULA DA SILVA", data)
    assert len(res) >= 1
    assert res[0]['name'] == "LUIZ INACIO LULA DA SILVA"
    assert res[0]['match_score'] == 100.0

    # Partial/Reordered match
    res = match_name("LULA SILVA", data)
    assert len(res) >= 1
    assert res[0]['name'] == "LUIZ INACIO LULA DA SILVA"
    assert res[0]['match_score'] >= 85

    # Typos
    res = match_name("VLADIMIR PUTIM", data)
    assert len(res) >= 1
    assert res[0]['name'] == "VLADIMIR PUTIN"
    assert res[0]['match_score'] >= 85

    # Negative match
    res = match_name("CLEAN INDIVIDUAL", data)
    assert len(res) == 0

    print("Fuzzy Matching tests passed!")

if __name__ == "__main__":
    test_matching()
