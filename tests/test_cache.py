from src.cache import Database
import os

def test_save_and_get_article():
    db_path = "tests/test_intelligence.db"
    if os.path.exists(db_path):
        os.remove(db_path)

    db = Database(db_path)
    article = {
        'id': 'abc',
        'title': 'Test Article',
        'link': 'http://test.com',
        'published': '2023-01-01',
        'summary': 'Summary',
        'content': 'Content',
        'sentiment_score': 0.5,
        'sentiment_label': 'positive'
    }
    entities = [{'type': 'NAME', 'value': 'John Doe'}]

    db.save_article(article, entities)
    articles = db.get_articles()

    assert len(articles) == 1
    assert articles[0]['title'] == 'Test Article'

    saved_entities = db.get_entities_for_article('abc')
    assert len(saved_entities) == 1
    assert saved_entities[0]['value'] == 'John Doe'

    db.close()
    if os.path.exists(db_path):
        os.remove(db_path)
