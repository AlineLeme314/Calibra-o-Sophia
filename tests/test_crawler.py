from src.crawler import NewsCrawler
from unittest.mock import MagicMock
import feedparser

def test_clean_html():
    crawler = NewsCrawler()
    html = "<p>Hello <b>World</b></p>"
    assert crawler.clean_html(html) == "Hello World"

def test_fetch_feed(monkeypatch):
    crawler = NewsCrawler()

    # Mocking feedparser.parse
    mock_feed = MagicMock()
    mock_entry = MagicMock()
    mock_entry.link = "http://test.com/1"
    mock_entry.title = "Test Article"
    mock_entry.published = "2023-01-01"
    mock_entry.summary = "<p>Summary</p>"
    mock_entry.get.side_effect = lambda k, default=None: getattr(mock_entry, k, default)

    mock_feed.entries = [mock_entry]

    monkeypatch.setattr(feedparser, "parse", lambda url: mock_feed)

    articles = crawler.fetch_feed("http://fake.url")
    assert len(articles) == 1
    assert articles[0]['title'] == "Test Article"
    assert articles[0]['summary'] == "Summary"
