import sqlite3
import json
from pathlib import Path

class Database:
    def __init__(self, db_path="data/intelligence.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        # Table for news articles
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id TEXT PRIMARY KEY,
                title TEXT,
                link TEXT UNIQUE,
                published TEXT,
                summary TEXT,
                content TEXT,
                sentiment_score REAL,
                sentiment_label TEXT
            )
        """)

        # Table for entities
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id TEXT,
                entity_type TEXT,
                entity_value TEXT,
                FOREIGN KEY (article_id) REFERENCES articles (id)
            )
        """)

        self.conn.commit()

    def save_article(self, article_data, entities):
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO articles (id, title, link, published, summary, content, sentiment_score, sentiment_label)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                article_data['id'],
                article_data['title'],
                article_data['link'],
                article_data['published'],
                article_data['summary'],
                article_data.get('content', ''),
                article_data.get('sentiment_score', 0.0),
                article_data.get('sentiment_label', 'neutral')
            ))

            # If the article was inserted (or already existed), we might want to update/add entities
            # For simplicity, we'll only add entities if the article was newly inserted or just always try to insert unique ones
            for entity in entities:
                cursor.execute("""
                    INSERT INTO entities (article_id, entity_type, entity_value)
                    SELECT ?, ?, ?
                    WHERE NOT EXISTS (
                        SELECT 1 FROM entities WHERE article_id = ? AND entity_type = ? AND entity_value = ?
                    )
                """, (article_data['id'], entity['type'], entity['value'], article_data['id'], entity['type'], entity['value']))

            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error saving article: {e}")
            self.conn.rollback()
            return False

    def get_articles(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM articles")
        columns = [column[0] for column in cursor.description]
        articles = []
        for row in cursor.fetchall():
            articles.append(dict(zip(columns, row)))
        return articles

    def get_entities_for_article(self, article_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT entity_type, entity_value FROM entities WHERE article_id = ?", (article_id,))
        return [{"type": row[0], "value": row[1]} for row in cursor.fetchall()]

    def get_all_entities(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM entities")
        columns = [column[0] for column in cursor.description]
        entities = []
        for row in cursor.fetchall():
            entities.append(dict(zip(columns, row)))
        return entities

    def close(self):
        self.conn.close()
