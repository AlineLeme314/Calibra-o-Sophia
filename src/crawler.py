import feedparser
from bs4 import BeautifulSoup
import hashlib
import re

class NewsCrawler:
    def __init__(self):
        pass

    def clean_html(self, html_content):
        if not html_content:
            return ""
        soup = BeautifulSoup(html_content, "html.parser")

        # Remove script and style elements
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()

        text = soup.get_text(separator=' ', strip=True)

        # Remove common RSS noise/emojis that often get picked up by NER
        # e.g. "📱 Participe", "💬 Comente"
        text = re.sub('[\U00010000-\U0010ffff]', '', text)

        return text

    def fetch_feed(self, rss_url):
        feed = feedparser.parse(rss_url)
        articles = []
        for entry in feed.entries:
            # Create a unique ID for the article
            id_source = entry.link or (entry.title + entry.published)
            article_id = hashlib.md5(id_source.encode('utf-8')).hexdigest()

            summary_cleaned = self.clean_html(entry.get('summary', ''))
            content_cleaned = ""
            if 'content' in entry:
                content_cleaned = self.clean_html(entry.content[0].value)

            articles.append({
                'id': article_id,
                'title': entry.get('title', 'No Title'),
                'link': entry.get('link', ''),
                'published': entry.get('published', ''),
                'summary': summary_cleaned,
                'content': content_cleaned or summary_cleaned
            })
        return articles
