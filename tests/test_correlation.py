from src.correlation import CorrelationEngine
from src.cache import Database
import os

def test_get_correlations():
    db_path = "tests/test_correlation.db"
    if os.path.exists(db_path):
        os.remove(db_path)

    db = Database(db_path)

    # Article 1 mentions "John Doe"
    article1 = {
        'id': 'art1', 'title': 'Article 1', 'link': 'http://test1.com',
        'published': '2023-01-01', 'summary': 'Sum', 'content': 'John Doe was here',
        'sentiment_score': 0, 'sentiment_label': 'neutral'
    }
    # Article 2 mentions "John Doe"
    article2 = {
        'id': 'art2', 'title': 'Article 2', 'link': 'http://test2.com',
        'published': '2023-01-02', 'summary': 'Sum', 'content': 'John Doe was also here',
        'sentiment_score': 0, 'sentiment_label': 'neutral'
    }

    entities = [{'type': 'NAME', 'value': 'John Doe'}]

    db.save_article(article1, entities)
    db.save_article(article2, entities)

    correlation_engine = CorrelationEngine(db)
    correlations = correlation_engine.get_correlations()

    # "John Doe" should be a correlation
    assert "John Doe" in correlations
    assert len(correlations["John Doe"]) == 2

    correlated_articles = correlation_engine.get_correlated_articles()
    assert len(correlated_articles) == 1
    assert correlated_articles[0]['entity'] == "John Doe"
    assert len(correlated_articles[0]['articles']) == 2

    db.close()
    if os.path.exists(db_path):
        os.remove(db_path)
