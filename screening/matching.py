from rapidfuzz import fuzz, process
import pandas as pd

def match_name(query_name, target_df, threshold=85, limit=5):
    """
    Search for a name in a dataframe using fuzzy matching.
    Returns a list of matches that exceed the threshold.
    """
    if query_name is None or target_df.empty:
        return []

    query_name = str(query_name).strip().upper()

    # We use token_set_ratio as it handles name reordering well (e.g. "Doe, John" vs "John Doe")
    results = process.extract(
        query_name,
        target_df['name'].astype(str),
        scorer=fuzz.token_set_ratio,
        limit=limit,
        score_cutoff=threshold
    )

    matches = []
    for result in results:
        # result is (match_string, score, index)
        match_info = target_df.iloc[result[2]].to_dict()
        match_info['match_score'] = result[1]
        matches.append(match_info)

    return matches
